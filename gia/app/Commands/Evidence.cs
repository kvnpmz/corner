using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static class Evidence
{
    static void Audio(ReviewMovie clip,bool required)
    {
        var data=clip.Metrics;
        if (!data["integrated_LUFS"].IsNumber() || !data["true_peak_dBTP"].IsNumber() ||
            data["sync_windows"] is not JsonArray { Count:3 } windows ||
            !windows.All(w=>w is JsonObject o && o["delay_samples"].IsInt() && o["correlation"].IsNumber()))
        {
            if (required) throw new Failure("Missing or invalid engine audio measurements");
            clip.Lines.Add("Audio measurements incomplete");
            return;
        }
        double lufs=data.N("integrated_LUFS"),peak=data.N("true_peak_dBTP");
        var delays=windows.Select(w=>w.Obj().I("delay_samples")).ToArray();
        double minimum=windows.Min(w=>w.Obj().N("correlation"));
        bool passed=lufs is >= -16.5 and <= -13.8 && peak<=-1 && delays.All(d=>d is >= -1 and <= 1) && minimum>=.90;
        clip.Data["audio"]=Object(new {integrated_LUFS=lufs,true_peak_dBTP=peak,sync_windows=windows,within_limits=passed});
        string line=$"{lufs:G} LUFS  {peak:G} dBTP  lag [{string.Join(", ",delays)}] samples  min correlation {minimum:F5}";
        if (required && !passed) throw new Failure("Recorded audio outside limits • "+line);
        clip.Lines.Add((passed ? "Recorded audio • " : "Outside audio limits • ")+line);
    }

    static void Store(ReviewMovie clip,Arguments args)
    {
        bool archive=args.Has("archive-iteration");
        string label=args.Get(archive ? "archive-iteration" : "snapshot")!;
        if (!Regex.IsMatch(label,@"\A[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}\z")) throw Failure.Usage("Expected a short filename label");
        if (archive && clip.Path!=ReleaseFiles.Candidate(clip.Context,clip.Episode))
            throw Failure.Usage("Archive the candidate, use --snapshot for another edit");
        string destination=archive ? clip.Destination("versions",label+".mp4") : clip.Destination("checks/evidence",label);
        if (Path.Exists(destination)) throw Failure.Refuse("Preserving existing iteration, use a new label");
        clip.Files[archive ? "archive" : "snapshot"]=clip.Rel(destination);
        if (args.Has("dry-run")) { clip.Lines.Add("Planned output "+clip.Rel(destination)); return; }
        string parent=Path.GetDirectoryName(destination)!;
        Directory.CreateDirectory(parent);
        string temp=Directory.CreateDirectory(Files.Inside(parent,"."+Path.GetRandomFileName())).FullName;
        try
        {
            if (archive)
            {
                string file=Path.Combine(temp,Path.GetFileName(destination));
                File.Copy(clip.Path,file);
                clip.Unchanged();
                Require(Files.Sha(file)==clip.Sha,"version","copy differs from candidate");
                Contracts.Guard(clip.Context,clip.Episode);
                if (!ReleaseFiles.Link(file,destination)) throw Failure.Refuse("Version already exists");
            }
            else
            {
                foreach (var (source,name,key) in new[]{(clip.Board,"shots.json","board_sha256"),(clip.Checks!,"checks.json","checks_sha256")})
                {
                    string copy=Path.Combine(temp,name);
                    File.Copy(source,copy);
                    Require(Files.Sha(copy)==clip.Data.S(key),name,"changed while preserving this version");
                }
                clip.Unchanged();
                var report=Object(new {episode=clip.Episode,artifacts=clip.Files}).Merge(clip.Data);
                Files.Save(Path.Combine(temp,"report.json"),report);
                Files.Write(Path.Combine(temp,"report.txt"),string.Join('\n',clip.Lines)+"\n");
                Contracts.Guard(clip.Context,clip.Episode);
                Directory.Move(temp,destination);
            }
            Files.Own(destination,clip.Context.Root);
            clip.Lines.Add("Saved "+clip.Rel(destination));
        }
        catch (IOException) when (Path.Exists(destination)) { throw Failure.Refuse("Version already exists"); }
        finally { if (Directory.Exists(temp)) Directory.Delete(temp,true); }
    }

    static Result MakePacket(Context ctx,int n,Arguments args)
    {
        Contracts.Guard(ctx,n);
        if (new[]{"dry-run","movie","checks","board","compare","check-audio","check-delivery","check-archive"}.Any(args.Has))
            throw Failure.Usage("--packet describes the current candidate and takes no other option");
        var data=Packet.Write(ctx,n,Verification.Proof(ctx));
        var result=new Result();
        result.Summary.AddRange(Packet.Brief(ctx,data));
        result.Data["packet"]=data;
        result.Artifacts["packet"]=Files.Inside(ctx.Out,"checks",Packet.Page);
        result.Artifacts["notes"]=Files.Inside(ctx.Film,"notes.md");
        return result.Suggest(Verification.Next(ctx,true));
    }

    static Result History(Context ctx,int n)
    {
        string path=Files.Inside(ctx.Out,"checks",Attempts.Name);
        if (!Directory.Exists(ctx.Film) && n<=56)
            path=Files.Inside(ctx.Settings.Text("paths.archive"),"part"+n,"checks",Attempts.Name);
        var rows=ReviewFiles.Records(path);
        if (rows.Count==0) throw Failure.Refuse($"No rounds of checks are on record for Part {n}",$"gia status {n}");
        int room=Math.Max(1,ctx.Settings.Number("limits.output_lines",15)-4);
        var result=new Result().Note($"Part {n} • {Attempts.Count(rows.Count)}");
        if (rows.Count>room) result.Note($"The first {rows.Count-room} are in the file");
        foreach (var row in rows.TakeLast(room)) result.Note(Jobs.Clip(Attempts.Describe(row.Obj()),200));
        result.Data["rounds"]=rows;
        result.Artifacts["history"]=path;
        return result;
    }

    static Result Delivered(Context ctx,int n,bool archive)
    {
        var measurements=Ratchet.Baseline(ctx,n);
        var result=new Result().Note($"Part {n} verified {measurements.S("sha256")}");
        foreach (var (key,value) in measurements) result.Data[key]=value;
        result.Artifacts["movie"]=Contracts.Master(ctx,n);
        if (!archive) return result;
        var manifest=Durable.Verify(ctx,n,Ratchet.Read(ReleaseFiles.Master(ctx,n,".checks.json")));
        result.Data["archive_verified"]=true;
        result.Data["source"]=manifest.S("source");
        return result.Note($"Local archive verified, {manifest.A("files").Count} durable entries, sources at commit {manifest.S("source")[..12]}");
    }

    /// Report the measured movie, keep an iteration, record a review packet or verify a delivered master.
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("dry-run report packet history check-audio check-delivery check-archive",
            "snapshot archive-iteration board movie compare checks");
        args.Require(1);
        bool prior=args.Has("history") || args.Has("check-delivery") || args.Has("check-archive");
        if (new[]{"report","packet","history","snapshot","archive-iteration"}.Count(args.Has)>1)
            throw Failure.Usage("Choose one of --report, --packet, --history, --snapshot and --archive-iteration");
        int n=prior ? ctx.Select(args[0]) : ctx.Production(args[0]);
        if (args.Has("packet")) return MakePacket(ctx,n,args);
        if (args.Has("history")) return History(ctx,n);
        if (args.Has("check-delivery") || args.Has("check-archive")) return Delivered(ctx,n,args.Has("check-archive"));
        var clip=new ReviewMovie(ctx,args,true);
        clip.Lines.Add("SHA-256 "+clip.Sha);
        Audio(clip,args.Has("check-audio"));
        if (clip.Path==ReleaseFiles.Candidate(ctx,n) && !args.Has("archive-iteration"))
        {
            var index=Verification.Proof(ctx);
            JsonObject Report(string name) => Ratchet.Read(Files.Inside(ctx.Out,"checks",name+".json"));
            var rows=Dialogue.Flagged(Report("audio-review"),clip.Count);
            int poses=Report("poses/validation").I("poses"),matched=Report("matched").O("frames").Count;
            clip.Files["index"]=clip.Rel(Verification.Receipt(ctx));
            clip.Data["production"]=Object(new {passed=index["passed"],inspect=rows.Select(row=>row.S("id")),poses,matched});
            clip.Lines.Add($"{index.A("passed").Count} checks, {poses} posed imports, {matched} matched frames • {clip.Files["index"]}");
            clip.Lines.Add("Lines to hear • "+(rows.Length==0 ? "none flagged" : Jobs.Clip(string.Join(", ",rows.Select(Dialogue.Because)),170)));
            clip.Lines.Add($"gia review {n} --speech --listen for clips, transcripts and advice");
        }
        clip.Lines.Add("Review evidence only • still inspect motion and listen to the encode");
        if (args.Has("snapshot") || args.Has("archive-iteration")) Store(clip,args);
        return clip.Result();
    }
}
