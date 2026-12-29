using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Audit
{
    /// Add the rounding error back into long sequences of measured intervals as in the original audit.
    public static double Duration(IEnumerable<double> intervals)
    {
        double high=0,low=0;
        foreach (double value in intervals)
        {
            double sum=high+value;
            low+=Math.Abs(high)>=Math.Abs(value) ? (high-sum)+value : (value-sum)+high;
            high=sum;
        }
        return low!=0 && double.IsFinite(low) ? high+low : high;
    }

    static string[] Ids(JsonObject named,string backend) => named.O(backend)["prod"] switch
    {
        null=>[], JsonArray a=>a.Strings(),var value=>[value.Str()]
    };

    static (List<AuditTrace> Traces,List<(double A,double B)> Sleep) Threads(Context ctx,JsonObject registry,
        Dictionary<int,JsonObject> links,AuditFilm f)
    {
        var entry=registry.O("episodes").O($"P{f.N}");
        var named=entry["sessions"] is JsonObject {Count:>0} known ? known : links.GetValueOrDefault(f.N) ?? [];
        f.Goose=Ids(named,"goose");
        List<AuditTrace> traces=[];
        List<string> missing=[];
        HashSet<string> seen=[];
        foreach (var (backend,label) in new[]{("codex","Codex"),("claude","Claude")})
            foreach (string sid in Ids(named,backend))
            {
                var (path,trace)=SessionSources.Trace(ctx,backend,sid,seen);
                if (path==null || trace==null || trace.A("rounds").Count==0) { missing.Add(sid); continue; }
                if (trace.A("rounds").Any(r=>r is not JsonObject turn || !turn["a"].IsNumber() || !turn["b"].IsNumber() || !turn["secs"].IsNumber()))
                    throw Failure.Missing($"incomplete production turn for Part {f.N}, see gia metrics --discover {f.N}");
                f.Threads.Add((sid,label,path));
                traces.Add(AuditTrace.Read(trace));
            }
        if (traces.Count==0 || missing.Count>0)
            throw Failure.Missing($"no readable production thread ({(missing.Count>0 ? string.Join(", ",missing) : "none found")}). gia metrics --discover {f.N} lists candidates");
        List<(double,double)> sleep=[];
        foreach (var times in entry.A("sleep"))
        {
            if (times is not JsonArray {Count:2} pair || SessionSources.Time(pair[0]) is not double a || SessionSources.Time(pair[1]) is not double b)
                throw Failure.Missing($"Check sleep times in the registry for Part {f.N}");
            sleep.Add((a,b));
        }
        return (traces,sleep);
    }

    /// Match production records to released bytes and keep only rounds through the successful delivery.
    public static AuditFilm Film(Context ctx,AuditCode code,JsonObject registry,Dictionary<int,JsonObject> links,int n)
    {
        string master=Contracts.Master(ctx,n);
        if (!Files.Regular(master)) throw Failure.Refuse("not released yet");
        bool current=Contracts.Released(ctx,n)==Contracts.Current;
        string folder=current ? ctx.PathTo("films",n.ToString()) : Files.Inside(ctx.Settings.Text("paths.archive"),$"part{n}");
        string work=current ? Files.Inside(folder,"out") : folder;
        var f=new AuditFilm(n,folder) { Jobs=Logged(work) };
        var (traces,sleep)=Threads(ctx,registry,links,f);
        foreach (var trace in traces.OrderBy(t=>t.Rounds[0].A))
        {
            Label(trace,f.Jobs);
            Weigh(trace);
            f.Append(trace);
        }
        int sequence=0;
        foreach (var r in f.Rounds)
        {
            r.N=++sequence;
            r.Secs-=Duration(sleep.Select(s=>Math.Max(0,Math.Min(r.B,s.B)-Math.Max(r.A,s.A))));
        }
        var ids=f.Jobs.Select(j=>j.Run).OfType<string>().ToHashSet();
        f.Extra=[..f.Shells.SelectMany(s=>Nested(s,ids)).OrderBy(x=>x.A)];
        var last=f.Extra.LastOrDefault(x=>x.Kind=="release" && x.Ok);
        f.Released=last!=null;
        int keep=last?.Round ?? f.Rounds.Count;
        if (keep<1 || keep>f.Rounds.Count) throw new Failure("release outside the measured rounds");
        f.Later=f.Rounds.Count-keep;
        f.Trim(keep);
        f.Extra.RemoveAll(x=>x.Round<1 || x.Round>keep);
        sequence=0;
        foreach (var c in f.Calls) c.N=++sequence;
        int Round(double a) => f.Rounds.FirstOrDefault(r=>r.A-1<=a && a<=r.B+1)?.N ?? 0;
        foreach (var j in f.Jobs) j.Round=Round(j.A);
        f.Outside=[..f.Jobs.Where(j=>j.Round==0)];
        f.Jobs.RemoveAll(j=>j.Round==0);
        f.Verified=[..Verified(work).Where(v=>Round(v.A)!=0)];
        var unlogged=f.Extra.Where(x=>x.Group is "release" or "gate" or "listen" or "trial");
        foreach (var jobs in new IEnumerable<AuditJob>[] { f.Jobs,unlogged })
            foreach (var j in jobs.OrderBy(j=>Array.IndexOf(Order,j.Group)))
                f.Timed.Add((j.Group,j.Start,j.B));
        foreach (var j in f.Jobs.Where(j=>j.Queued!=0)) f.Timed.Add(("queue",j.Start-j.Queued,j.Start));
        f.A=f.Rounds[0].A;
        f.B=f.Rounds[^1].B;
        f.Active=Duration(f.Rounds.Select(r=>r.Secs));
        foreach (var r in f.Rounds) r.Time=Spell(f,r.A,r.B+.001);
        f.Time=Total(f.Rounds.Select(r=>r.Time));
        f.Phases=Phases(f);
        string path=Path.ChangeExtension(master,".md");
        string card=Files.Regular(path) ? File.ReadAllText(path) : "";
        f.Title=card.Split('\n',2)[0].Split('•')[^1].Trim();
        if (f.Title.Length==0) f.Title=$"Part {n}";
        var duration=Regex.Match(card,@"(?m)^Duration • (\d+):([\d.]+)");
        if (duration.Success) f.Seconds=Number(duration.Groups[1].Value)*60+Number(duration.Groups[2].Value);
        f.Sha=Regex.Match(card,@"(?m)^SHA-256 • (\w{64})").Groups[1].Value;
        f.Copies=[..f.Jobs.Where(j=>j.Kind=="candidate")];
        f.Code=code.Code(folder,n);
        f.Cast=code.Directing(folder);
        Programming(f);
        return f;
    }

    static void Add(Dictionary<string,double> counts,string name,double value) => counts[name]=counts.GetValueOrDefault(name)+value;

    /// Charge each wait to one job, with builds first and queued time last.
    public static AuditSpell Spell(AuditFilm f,double a,double b)
    {
        var busy=f.Timed.Where(x=>x.Start<b && x.End>a).ToArray();
        var held=f.Calls.Where(x=>x.A<b && x.B>a).ToArray();
        SortedSet<double> cuts=[a,b];
        void Cut(double t) { if (a<t && t<b) cuts.Add(t); }
        foreach (var j in busy) { Cut(j.Start); Cut(j.End); }
        foreach (var c in held) { Cut(c.A); Cut(c.B); }
        AuditSpell time=new() { A=a,B=b,Secs=b-a };
        double x=a;
        foreach (var y in cuts.Skip(1))
        {
            string group=busy.FirstOrDefault(j=>j.Start<=x && x<j.End).Group ?? "other";
            Add(time.Ran,group,y-x);
            if (held.Any(c=>c.A<=x && x<c.B)) Add(time.Wait,group,y-x);
            x=y;
        }
        time.Thinking=b-a-Duration(time.Wait.Values);
        time.Steps=[..f.Steps.Where(s=>a<=s.T && s.T<b)];
        time.Calls=[..f.Calls.Where(c=>a<=c.A && c.A<b)];
        time.Jobs=[..f.Jobs.Where(j=>a<=j.A && j.A<b)];
        var builds=busy.Where(j=>Builds.Contains(j.Group)).ToArray();
        time.During=[..time.Steps.Where(s=>builds.Any(j=>j.Start<=s.T && s.T<j.End))];
        return time;
    }

    static AuditSpell Total(IEnumerable<AuditSpell> spells)
    {
        var result=new AuditSpell();
        foreach (var s in spells)
        {
            result.Secs+=s.Secs;
            result.Thinking+=s.Thinking;
            foreach (var (key,value) in s.Wait) Add(result.Wait,key,value);
            foreach (var (key,value) in s.Ran) Add(result.Ran,key,value);
            result.Steps.AddRange(s.Steps);
            result.Calls.AddRange(s.Calls);
            result.Jobs.AddRange(s.Jobs);
            result.During.AddRange(s.During);
        }
        return result;
    }

    static Dictionary<string,AuditSpell> Phases(AuditFilm f)
    {
        var first=f.Rounds[0];
        var mine=f.Jobs.Where(j=>j.Round==1).ToArray();
        List<(string Name,double Start)> cuts=[("setup and reading",first.A)];
        void Phase(string name,params string[] kinds)
        {
            var start=mine.FirstOrDefault(j=>kinds.Contains(j.Kind) && j.A>=cuts[^1].Start);
            if (start!=null) cuts.Add((name,start.A));
        }
        Phase("voices and take lock","voices");
        Phase("directing and previews","prep","compile","rehearse");
        Phase("drafts and more directing","prepare","workprint");
        Phase("full copies and review","candidate");
        if (mine.Any(j=>j.Kind=="candidate")) cuts.Add(("notes, gate and report",mine.Where(j=>j.Kind=="candidate").Max(j=>j.B)));
        var phases=new Dictionary<string,AuditSpell>();
        for (int i=0;i<cuts.Count;i++)
        {
            double start=cuts[i].Start,end=i+1<cuts.Count ? cuts[i+1].Start : first.B+.001;
            if (end>start) phases["R1 "+cuts[i].Name]=Spell(f,start,end);
        }
        foreach (var r in f.Rounds.Skip(1)) phases[$"R{r.N}"]=r.Time;
        return phases;
    }

    static Dictionary<int,List<AuditJob>> Neighbours(Context ctx,List<AuditFilm> films)
    {
        Dictionary<int,List<AuditJob>> found=[];
        if (films.Count==0) return found;
        var inside=films.Select(f=>f.N).ToHashSet();
        double a=films.Min(f=>f.A),b=films.Max(f=>f.B);
        void Scan(string root,bool local)
        {
            if (!Directory.Exists(root)) return;
            foreach (string path in Directory.EnumerateDirectories(root))
            {
                string name=Path.GetFileName(path);
                if (!local && !name.StartsWith("part",StringComparison.Ordinal)) continue;
                if (!int.TryParse(local ? name : name[4..],out int number) || inside.Contains(number) || number<=0 || !local && number>56) continue;
                if (new DirectoryInfo(path).LinkTarget!=null) continue;
                string folder=local ? Files.Inside(path,"out") : path;
                string log=Files.Inside(folder,"checks","cli","events.jsonl");
                if (!Files.Regular(log) || (File.GetLastWriteTimeUtc(log)-DateTime.UnixEpoch).TotalSeconds<a) continue;
                var jobs=Logged(folder).Where(j=>j.B>a && j.A<b).ToList();
                if (jobs.Count>0) found[number]=jobs;
            }
        }
        Scan(ctx.Settings.Text("paths.archive"),false);
        string history=ctx.Settings.Text("paths.corner");
        if (history.Length>0) Scan(Files.Inside(history,"episodes"),false);
        Scan(ctx.PathTo("films"),true);
        return found;
    }

    /// Measure all available films together and account for competing builds outside the batch.
    public static AuditBatch Batch(Context ctx,AuditCode code,int[] parts)
    {
        var registry=Metrics.Registry(ctx);
        var links=Metrics.Productions(ctx,[..parts.Where(n=>!registry.O("episodes").ContainsKey($"P{n}"))]);
        List<AuditFilm> films=[];
        Dictionary<int,string> lost=[];
        foreach (int n in parts)
        {
            try { films.Add(Film(ctx,code,registry,links,n)); }
            catch (Exception e) when (e is Failure or IOException or JsonException or UnauthorizedAccessException) { lost[n]=e.Message; }
        }
        var near=Neighbours(ctx,films);
        var heavy=new Dictionary<int,List<AuditJob>>(near);
        foreach (var f in films) heavy[f.N]=[..f.Jobs,..f.Outside];
        foreach (var n in heavy.Keys) heavy[n]=[..heavy[n].Where(j=>Builds.Contains(j.Group))];
        foreach (var f in films)
        {
            (f.Said,f.Cost,f.Models)=SessionSources.Spending(ctx,f.Goose,f.A-60,f.B+60);
            foreach (var j in heavy[f.N])
            {
                j.Others=[..from pair in heavy where pair.Key!=f.N from o in pair.Value
                    where o.Start<j.B && o.B>j.Start select (pair.Key,o)];
                var spans=j.Others.Select(o=>(Math.Max(j.Start,o.Job.Start),Math.Min(j.B,o.Job.B))).ToArray();
                j.Shared=[Clock(spans),Clock(spans,1)];
            }
            f.Facts=AuditReport.Facts(f);
        }
        return new(parts,films,lost,near);
    }
}
