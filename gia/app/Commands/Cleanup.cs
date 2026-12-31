using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;

namespace Gia;

/// Review only artifacts moved aside by a completed delivery. Each transition is one same-volume rename or unlink.
public static class Cleanup
{
    public sealed record Item(int episode,string id,string path,string category,string sha256,long allocated,string state,string reason);

    static IEnumerable<Item> Read(Context ctx,int n,string? selected=null)
    {
        var folder=Work(ctx,n,"discard");
        if (!Directory.Exists(folder) || !Directory.EnumerateFileSystemEntries(folder).Any()) yield break;
        if (!Files.Singular(Finished(ctx,n)) || !Files.Singular(Master(ctx,n,".checks.json")))
            throw Failure.Refuse("No completed release");
        Durable.Complete(ctx,n);
        var record=Ratchet.Read(Master(ctx,n,".checks.json"));
        var manifest=Durable.Verify(ctx,n,record);
        var kept=manifest.A("files").Select(Data.Obj).ToArray();
        var paths=kept.Select(k=>k.S("path")).ToHashSet(StringComparer.Ordinal);
        var inputs=Ratchet.Read(Work(ctx,n,"direction.json")).O("inputs");
        foreach (var entry in manifest.A("discarded").Select(Data.Obj))
        {
            string name=entry.S("path"),sha=entry.S("sha256");
            string id=Files.Digest($"{n}\n{record.S("manifest_sha256")}\n{name}\n{sha}")[..24];
            if (selected!=null && id!=selected) continue;
            if (entry.S("storage")!="discarded" || paths.Contains(name) || inputs.ContainsKey(name) ||
                inputs.ContainsKey($"films/{n}/{name}")) continue;
            string original=Local(folder,name),staged=Local(folder,".review/"+id);
            bool moved=Path.Exists(staged);
            string file=moved ? staged : original;
            if (!Path.Exists(file)) continue;
            string category="protected",reason="";
            bool work=name.StartsWith("out/work/",StringComparison.Ordinal) &&
                !name.Split('/').Any(s=>s.Contains("workprint",StringComparison.OrdinalIgnoreCase) || s is "media" or "audio" or "engine") &&
                Path.GetExtension(name) is ".png" or ".jpg" or ".txt";
            bool version=name.StartsWith("out/versions/",StringComparison.Ordinal) && sha==manifest.S("master");
            if (work || version) category="historical";
            if (name.StartsWith("out/cache/",StringComparison.Ordinal) && Path.GetExtension(name) is ".json" or ".hashes" ||
                name.StartsWith("out/checks/poses/",StringComparison.Ordinal) && name.EndsWith(".glb",StringComparison.Ordinal))
                category="regenerable";
            if (category=="protected") reason="outside managed formats";
            else if (moved && Path.Exists(original)) reason="restore conflict";
            else if (!Files.Singular(file) || !Files.SameDevice(folder,file) || !Files.SameDevice(ctx.Root,file)) reason="linked or separate volume";
            else if (new FileInfo(file).Length!=entry.N("size") || Files.Sha(file)!=sha) reason="content changed";
            else
            {
                if (sha==manifest.S("master") && Files.Sha(Master(ctx,n))==sha) category="redundant";
                else if (version) reason="no matching master";
                int days=new Storage(ctx).Policy("retain_days",30);
                if (reason=="" && !moved && (DateTime.UtcNow-File.GetLastWriteTimeUtc(file)).TotalDays<days)
                    reason="within retention";
                if (reason=="" && Files.OpenElsewhere(file)) reason="open or inaccessible descriptors";
            }
            yield return new(n,id,name,category,sha,Files.Space(file)?.allocated ?? 0,moved ? "staged" : "original",reason);
        }
    }

    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("preview","sha");
        var result=new Result();
        if (args.Count<=1)
        {
            if (args.Has("sha")) throw Failure.Usage("Use --sha only with delete");
            int[] episodes=args.Count==1 ? [ctx.Select(args[0])] : Storage.Episodes(ctx);
            List<Item> rows=[];
            List<string> held=[];
            foreach (int n in episodes)
            {
                ctx.Episode=n;
                try
                {
                    if (Locks.Held(ctx,Locks.FilmKey(n))) { held.Add($"{n} active"); continue; }
                    rows.AddRange(Read(ctx,n));
                }
                catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException or System.Text.Json.JsonException)
                { held.Add($"{n} {e.Message}"); }
            }
            if (args.Count==0) ctx.Episode=null;
            var eligible=rows.Where(x=>x.reason=="").OrderByDescending(x=>x.state=="staged").ThenByDescending(x=>x.allocated).ToArray();
            long potential=eligible.Sum(x=>x.allocated);
            result.Data["items"]=rows;
            result.Data["excluded"]=held;
            result.Data["potential_bytes"]=potential;
            result.Data["reclaimed_bytes"]=0;
            result.Note($"Preview • {eligible.Length} eligible, {potential:N0} allocated bytes • staging frees 0 bytes");
            result.Note("Protected • masters, original takes, assets, evidence, snapshots, unlisted work and unfinished films");
            if (held.Count>0) result.Note("Excluded • "+string.Join(", ",held.Take(3)));
            foreach (var group in rows.Where(x=>x.reason!="").GroupBy(x=>x.reason)) result.Note($"{group.Count()} excluded • {group.Key}");
            foreach (var item in eligible.Take(6))
                result.Note($"{item.episode} {item.id} {item.state} {item.category} {item.allocated:N0} B • {item.path}");
            result.Note("Use --json for every ID and SHA • gia cleanup stage N ID • gia cleanup restore N ID");
            return result;
        }
        args.Require(3);
        if (!string.IsNullOrEmpty(Environment.GetEnvironmentVariable(ReleaseAuthority.Worker)))
            throw Failure.Refuse("Production workers can preview only. Leave cleanup to the owner.");
        string action=args[0],id=args[2];
        int part=ctx.Select(args[1]);
        if (args.Has("preview") || action is not ("stage" or "restore" or "delete") || action!="delete" && args.Has("sha"))
            throw Failure.Usage("Choose stage, restore or delete with the part and ID from a preview.");
        if (Locks.Held(ctx,Locks.FilmKey(part))) throw Failure.Refuse("Film active");
        using var guard=Locks.Film(ctx,part);
        var row=Read(ctx,part,id).SingleOrDefault() ?? throw Failure.Refuse("No such managed file. Run gia cleanup --preview.");
        if (row.reason!="") throw Failure.Refuse(row.reason);
        string root=Work(ctx,part,"discard"),source=Local(root,row.path),target=Local(root,".review/"+row.id);
        result.Data["item"]=row;
        result.Data["reclaimed_bytes"]=0;
        if (action=="delete")
        {
            if (row.state!="staged" || args.Get("sha")!=row.sha256)
                throw Failure.Refuse("Permanent deletion requires a staged item and explicit owner confirmation with --sha FULL_SHA256.");
            long before=new DriveInfo(root).AvailableFreeSpace;
            File.Delete(target);
            result.Data.Remove("reclaimed_bytes");
            result.Data["unlinked_bytes"]=row.allocated;
            result.Data["volume_free_delta"]=new DriveInfo(root).AvailableFreeSpace-before;
            return result.Note($"Removed {row.allocated:N0} allocated bytes • free space change {result.Data["volume_free_delta"]} bytes across this volume");
        }
        if (action=="stage" && row.state!="staged")
        {
            Ensure(ctx,Path.GetDirectoryName(target)!);
            File.Move(source,target);
        }
        if (action=="restore" && row.state=="staged")
        {
            Ensure(ctx,Path.GetDirectoryName(source)!);
            File.Move(target,source);
        }
        if (Files.Sha(action=="stage" ? target : source)!=row.sha256) throw Failure.Refuse("Moved file changed. Inspect both paths.");
        return result.Note($"{action} verified • {row.path} • SHA-256 {row.sha256} • 0 bytes reclaimed");
    }
}
