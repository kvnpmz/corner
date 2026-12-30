using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using AuditRow = (string Label,System.Func<Gia.AuditFilm,string> Cell);

namespace Gia;

public static partial class AuditReport
{
    static string TrimZero(string s) => Regex.Replace(s,@"\b0\.0\b","0");
    static string Told(AuditFilm f,string pattern) => TrimZero(Regex.Replace(pattern,@"\{(\w+)(?::([^}]+))?\}",m=>
    {
        string key=m.Groups[1].Value;
        if (!f.Facts.ContainsKey(key)) throw new Failure("Unknown audit measure "+key);
        JsonNode? value=f.Facts[key];
        if (value==null) return "—";
        string format=m.Groups[2].Value;
        if (format=="") return value.ToString();
        double n=value.Num();
        return format switch
        {
            "," or ",.0f"=>$"{n:N0}",".0f"=>$"{n:F0}",".1f"=>$"{n:F1}",".2f"=>$"{n:F2}",
            ".0%"=>$"{n*100:F0}%",".2%"=>$"{n*100:F2}%",_=>throw new Failure("Unknown measure format "+format)
        };
    }));

    static IEnumerable<AuditRow> Each((string,string)[] names,Func<AuditFilm,string,string> render)
    {
        foreach (var (label,kind) in names) yield return (label,f=>render(f,kind));
    }

    static string Side(string head,List<AuditFilm> fs,IEnumerable<AuditRow> rows)
    {
        var filled=rows.Select(r=>new[]{r.Label}.Concat(fs.Select(f=>TrimZero(r.Cell(f)))).ToArray())
            .Where(row=>row.Skip(1).Any(c=>Regex.IsMatch(c,"[1-9a-zA-Z]"))).ToArray();
        return filled.Length==0 ? "" : Table([head,..fs.Select(f=>$"Part {f.N}")],filled);
    }

    static string Called(AuditFilm f,AuditRound r)
    {
        if (r.N==1) return "first review";
        if (f.Extra.Any(x=>x.Kind=="release" && x.Ok && x.Round==r.N)) return "release";
        string text=f.Asks.FirstOrDefault(a=>a.Round==r.N)?.Text ?? "";
        string ask=Cut(Regex.Replace(text,@"\AContinue .* with the notes below\..*\n+",""),60);
        return ask.Length>0 ? ask : "went on by itself";
    }

    static string Rounds(List<AuditFilm> fs)
    {
        List<string[]> rows=[];
        foreach (var f in fs)
            foreach (var r in f.Rounds)
            {
                var t=r.Time;
                long inp=Input(t.Steps);
                rows.Add([$"{f.N} R{r.N} · {Called(f,r)}",$"{At(r.A,"HH:mm:ss")} → {At(r.B,"HH:mm:ss")}",
                    r.N>1 ? Mins(r.A-f.Rounds[r.N-2].B) : "—",Mins(r.Secs,2),Mins(t.Thinking,2),
                    Mins(Audit.Builds.Sum(g=>t.Ran.GetValueOrDefault(g))),t.Steps.Count.ToString(),Big(inp),Big(inp-Cached(t.Steps)),
                    $"{Output(t.Steps):N0} ({t.Steps.Sum(s=>s.Reasoning):N0})",
                    $"{(double)inp/Math.Max(1,t.Steps.Count)/1e3:F0} / {t.Steps.Select(s=>s.Input).DefaultIfEmpty().Max()/1e3:F0}",
                    f.Folds.Count(x=>x.Round==r.N).ToString(),t.Calls.Sum(c=>c.Images).ToString()]);
            }
        return Table(["Film · round","Local start → end","Gap min","Active min","Thinking min","Min with a build running","Steps","Input",
            "Uncached","Output (reasoning)","Mean / peak context k","Compactions","Images"],rows);
    }

    static string Timelines(List<AuditFilm> fs)
    {
        var names=new Dictionary<string,string> {["candidate"]="full copy",["workprint"]="draft",["prepare"]="pre-check",["rehearse"]="rehearsal"};
        List<string> text=[];
        foreach (var f in fs)
        {
            List<(double T,string Line)> rows=[];
            foreach (var r in f.Rounds) rows.Add((r.A,$"{At(r.A)} **{(r.N==1 ? "kickoff" : Called(f,r))}**"));
            foreach (var j in f.Jobs.Where(j=>j.Secs>=20 || !j.Ok))
                rows.Add((j.A,$"{At(j.A)}–{At(j.B)} {names.GetValueOrDefault(j.Kind,j.Kind)} {j.Secs:F0} s"+
                    (j.Queued!=0 ? $" after {j.Queued:F0} s queued" : "")+(j.Ok ? "" : $" **{Cut(Audit.Reason(j),90)}**")));
            foreach (var x in f.Folds) rows.Add((x.A,$"{At(x.A)} compaction {x.B-x.A:F0} s"));
            foreach (var r in f.Rounds.SkipLast(f.Released ? 1 : 0)) rows.Add((r.B,$"{At(r.B)} ready for you"));
            text.Add($"**Part {f.N}.** "+string.Join(" · ",rows.OrderBy(r=>r.T).Select(r=>r.Line)));
        }
        return string.Join("\n\n",text);
    }

    static string Activity(List<AuditFilm> fs) => Side("Activity, minutes",fs,[
        ("Agent thinking and writing its next step",f=>$"**{Mins(f.Time.Thinking)} · {100*Ratio(f.Time.Thinking,f.Active):F0}%**"),
        ("Of that, compaction",f=>Mins(f.Folds.Sum(x=>x.B-x.A))),
        ..Each([..Waits.Select(x=>("Waiting on "+x.Label,x.Value))],(f,group)=>Mins(f.Time.Wait.GetValueOrDefault(group))),
        ("**Total**",f=>Told(f,"**{active:.1f}**")),
        ("Steps while a draft or full copy ran",f=>$"{f.Time.During.Count} · {Big(Input(f.Time.During))}")
    ]);

    static string Phases(List<AuditFilm> fs)
    {
        var names=fs.SelectMany(f=>f.Phases.Keys).Distinct().OrderBy(name=>!name.StartsWith("R1 ",StringComparison.Ordinal));
        return Side("Phase",fs,Each([..names.Select(name=>(name.Replace("R1 ","R1, "),name))],(f,name)=>
            f.Phases.TryGetValue(name,out var s) ? $"{Mins(s.Secs)} · {Mins(s.Thinking)} · {s.Steps.Count} · {Big(Input(s.Steps))}" : ""));
    }

    static string Median(IEnumerable<double> input,int places=0)
    {
        var data=input.Order().ToArray();
        if (data.Length==0) return "—";
        int i=data.Length/2;
        double middle=data.Length%2==0 ? (data[i-1]+data[i])/2 : data[i];
        return middle.ToString("F"+places,CultureInfo.InvariantCulture);
    }

    static string Lengths(List<AuditFilm> fs)
    {
        var longJobs=fs.SelectMany(f=>f.Jobs).Where(j=>j.Secs>20).ToArray();
        string Quick(AuditFilm f)
        {
            var by=f.Calls.Where(c=>c.Step is {Output:<120,Calls.Count:1}).ToLookup(c=>Math.Min(3,longJobs.Count(j=>j.Start<=c.A && c.A<j.B)),c=>c.Think);
            return string.Join(" / ",Enumerable.Range(0,4).Select(k=>by[k].Count()>2 ? Median(by[k],1) : "—"));
        }
        (string,double,double)[] stretches=[("Under 10 s",0,10),("10 to 30 s",10,30),("30 to 60 s",30,60),("1 to 3 min",60,180),("Over 3 min",180,1e9)];
        List<AuditRow> rows=[];
        foreach (var (name,start,end) in stretches)
            rows.Add((name,f=>
            {
                var hit=f.Calls.Where(c=>start<=c.Think && c.Think<end).ToArray();
                return hit.Length>0 ? $"{hit.Length} · {Mins(hit.Sum(c=>c.Think))}" : "0";
            }));
        rows.Add(("Median, s",f=>Median(f.Calls.Select(c=>c.Think),1)));
        rows.Add(("Median before short answers with 0 / 1 / 2 / 3+ jobs of the batch running, s",Quick));
        return Side("Before each call, calls · minutes",fs,rows);
    }

    static string Commands(List<AuditFilm> fs)
    {
        static string Cell(IEnumerable<AuditJob> jobs)
        {
            var rows=jobs.ToList();
            return rows.Count==0 ? "0" : $"{rows.Count} / {rows.Count(j=>!j.Ok)} / {Mins(rows.Sum(j=>j.Secs))}";
        }
        var known=Logged.SelectMany(x=>x.Value.Split(' ')).ToHashSet();
        return Side("Runs / failed or stopped / minutes",fs,[
            ..Each(Logged,(f,kinds)=>Cell(f.Jobs.Where(j=>kinds.Split(' ').Contains(j.Kind)))),
            ("Other logged commands",f=>Cell(f.Jobs.Where(j=>!known.Contains(j.Kind)))),
            ("**All in the event log**",f=>$"**{Cell(f.Jobs)}**"),
            ("Nested recognition waits within those runs, s",f=>f.Jobs.Any(j=>j.Run!=null) ? $"{f.Jobs.Sum(j=>j.NestedWait):F1}" : "—"),
            ..Each([..Unlogged.Select(x=>(x.Label+", outside the log",x.Value))],(f,kind)=>Cell(f.Extra.Where(x=>x.Kind==kind)))
        ]);
    }

    static string Checks(List<AuditFilm> fs) => Side("Checks inside builds",fs,[
        ("Groups before the movie / with it",f=>$"{f.Verified.Count(v=>!v.Movie)} / {f.Verified.Count(v=>v.Movie)}"),
        ("Groups that failed",f=>f.Verified.Count(v=>v.Failed).ToString()),
        ("Steps reused from an earlier group",f=>f.Verified.Sum(v=>v.Reused).ToString()),
        ("Minutes in all",f=>Told(f,"{check_min:.1f}")),
        ("Slowest three, s",f=>Listed(f.Verified.SelectMany(v=>v.Steps).GroupBy(x=>x.Key).Select(g=>(g.Key,Seconds:g.Sum(x=>x.Value)))
            .OrderByDescending(x=>x.Seconds).Take(3).Select(x=>$"{x.Key} {x.Seconds:F0}")))
    ]);

    static string VoiceJobs(List<AuditFilm> fs)
    {
        List<string[]> rows=[];
        foreach (var f in fs)
            if (First(f,"voices") is AuditJob j)
            {
                double speech=f.Facts.N("speech");
                rows.Add([$"Part {f.N}",At(j.A,"HH:mm:ss"),$"{j.Queued:F0}",$"{j.Secs:F0}",$"{speech:F1}",speech>0 ? $"{j.Secs/speech:F1}" : "—",
                    Listed(fs.Where(o=>o!=f && o.Jobs.Any(v=>v.Kind=="voices" && v.Start<j.B && v.B>j.Start)).Select(o=>$"Part {o.N}"))]);
            }
        return Table(["First voice job","Asked for","Queued, s","Seconds","Speech recorded, s","Seconds per second of speech","Recording at the same time"],rows);
    }

    static string Builds(List<AuditFilm> fs)
    {
        List<string[]> rows=[];
        var jobs=from film in fs from job in film.Jobs where Audit.Builds.Contains(job.Group) orderby job.A select (film,job);
        foreach (var (f,j) in jobs)
        {
            bool copy=j.Kind=="candidate";
            var later=f.Copies.FirstOrDefault(x=>x.A>j.B && x.Round==j.Round);
            string end=!copy ? "" : later!=null ? $", replaced, next started {Mins(later.A-j.B)} min later" :
                $", handed over {Mins(f.Rounds[j.Round-1].B-j.B)} min later";
            string cuts=j.Stages.TryGetValue("drawing",out double drawn) && j.Stages.TryGetValue("movie",out double movie) ?
                $"{drawn:F0} / {movie-drawn:F0} / {j.Secs-movie:F0}" : "no movie";
            rows.Add([At(j.A,"HH:mm:ss"),$"{f.N} R{j.Round} {(copy ? "full copy" : "draft")}",j.Ok ? "pass"+end : Cut(Audit.Reason(j),150),
                $"{j.Secs:F0}"+(j.Queued==0 ? "" : $" after {j.Queued:F0} queued"),cuts,$"{j.Shared[0]:F0} / {j.Shared[1]:F0}",
                Listed(j.Others.Select(o=>$"{o.N} {(o.Job.Kind=="candidate" ? "copy" : "draft")}").Distinct())]);
        }
        return Table(["Asked for","Film · round","Result","Seconds","To drawing / to movie / to result, s","Shared with one / two others, s","Other films building"],rows);
    }
}
