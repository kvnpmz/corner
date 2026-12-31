namespace Gia;

/// Measure allocated bytes once per inode on this volume, including large untracked film inputs.
public sealed class Storage(Context ctx)
{
    public const long MiB=1024*1024;
    public static string Size(long bytes) => $"{bytes/(1024.0*MiB):F2} GiB";
    public int Policy(string key,int fallback)
    {
        int value=ctx.Settings.Number("storage."+key,fallback);
        return value>=0 ? value : throw Failure.Usage($"storage.{key} cannot be negative");
    }

    public long Reserve => Policy("reserve_mib",8192)*MiB;
    public long Free => new DriveInfo(ctx.Root).AvailableFreeSpace;
    public long Limit => Policy("films_mib",0)*MiB;
    public static int[] Episodes(Context ctx)
    {
        string root=ctx.PathTo("films");
        return Directory.Exists(root) ? Directory.EnumerateDirectories(root).Select(Path.GetFileName)
            .Select(s=>int.TryParse(s,out int n) && n>0 && n.ToString()==s ? n : 0).Where(n=>n>0).Order().ToArray() : [];
    }

    public sealed record Usage(long logical,long allocated,int shared,int excluded);
    public Usage Measure(string path,HashSet<(ulong,ulong)>? seen=null)
    {
        long logical=0,allocated=0;
        int shared=0,excluded=0;
        seen ??= [];
        void Scan(string file)
        {
            var info=Files.Space(file);
            if (info==null || info.Value.device!=device || info.Value.type is not (0x4000 or 0x8000))
            {
                ++excluded;
                return;
            }
            var item=info.Value;
            if (!seen.Add((item.device,item.inode))) { ++shared; return; }
            if (item.type==0x4000)
            {
                foreach (string entry in Directory.EnumerateFileSystemEntries(file))
                    try { Scan(entry); }
                    catch (DirectoryNotFoundException) { ++excluded; }
                return;
            }
            logical+=item.bytes;
            allocated+=item.allocated;
            if (item.links>1) ++shared;
        }
        if (Path.Exists(path)) Scan(path);
        return new(logical,allocated,shared,excluded);
    }
    readonly ulong device=Files.Space(ctx.Root)?.device ?? throw Failure.Refuse("Cannot measure project volume");

    public Dictionary<int,Usage> Films()
    {
        HashSet<(ulong,ulong)> seen=[];
        return Episodes(ctx).ToDictionary(n=>n,n=>Measure(ReleaseFiles.Part(ctx,n),seen));
    }

    public sealed record Estimate(int films,int parallel,int renderers,int tries,int measured_parts,long largest_retained,
        long retained,long versions,long rendering,long verification,long encoding,long temporary,long additional,
        long free,long reserve,long films_used,long films_limit,bool fits)
    {
        public string Describe() => $"Estimated peak for {films} films • +{Size(additional)} including {Size(temporary)} temporary ({renderers} renders, {parallel} films) • {Size(free)} free, reserve {Size(reserve)} • {(fits ? "fits" : "HOLD")}";
    }

    public Estimate Plan(int count,int parallel,int tries,Dictionary<int,Usage>? films=null)
    {
        films ??= Films();
        var history=films.Where(k=>Files.Regular(ReleaseFiles.Master(ctx,k.Key))).TakeLast(10).ToArray();
        long largest=history.Select(k=>k.Value.allocated).DefaultIfEmpty().Max();
        long used=films.Values.Sum(u=>u.allocated);
        int slots=ctx.Settings.Number("limits.render_slots");
        parallel=Math.Min(count,parallel);
        int renders=slots>0 ? Math.Min(slots,parallel) : parallel;
        long retained=Math.Max(largest,Policy("retained_mib",1024)*MiB)*count;
        long versions=Policy("version_mib",128)*MiB*count*tries;
        long rendering=Policy("render_mib",2048)*MiB*renders;
        long verifying=Policy("verify_mib",512)*MiB*parallel;
        long encoding=Policy("encode_mib",256)*MiB*renders;
        long temporary=rendering+verifying+encoding;
        long need=checked(retained+versions+temporary),free=Free;
        return new(count,parallel,renders,tries,history.Length,largest,retained,versions,rendering,verifying,encoding,
            temporary,need,free,Reserve,used,Limit,free>=Reserve+need && (Limit==0 || used+need<=Limit));
    }

    public void RequireBatch(int count,int parallel,int tries,List<string>? lines=null)
    {
        CheckVolume(ctx.PathTo("films"));
        var plan=Plan(count,parallel,tries);
        lines?.Add(plan.Describe());
        if (!plan.fits) throw Failure.Refuse(plan.Describe(),"gia storage");
    }

    void CheckVolume(string path)
    {
        while (!Directory.Exists(path)) path=Path.GetDirectoryName(path)!;
        if (!Files.SameDevice(path,ctx.Root)) throw Failure.Refuse("Film storage crosses volumes. Check capacity separately.");
    }

    public string? Hold(long headroom=0)
    {
        if (Free<Reserve+headroom) return "Low disk space. Preserve the storage reserve and retry with gia storage.";
        if (Limit>0 && Films().Values.Sum(u=>u.allocated)+headroom>=Limit) return "Film storage budget reached. Check gia storage.";
        return null;
    }

    public void Admit(bool render)
    {
        CheckVolume(ctx.Out);
        long headroom=(Policy("verify_mib",512)+(render ? (long)Policy("render_mib",2048)+Policy("encode_mib",256) : 0))*MiB;
        if (Hold(headroom) is string reason) throw Failure.Refuse(reason);
    }
}
