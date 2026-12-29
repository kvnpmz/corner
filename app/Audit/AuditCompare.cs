using System.Globalization;
using System.Text.RegularExpressions;
using static Gia.AuditBatches;

namespace Gia;

public static partial class AuditReport
{
    static string Format(double x,int places) => places==0 && x>=1e6 ? Big(x) : x.ToString("N"+places,CultureInfo.InvariantCulture);

    static string Compare(AuditBatch? old,AuditBatch next)
    {
        static (string Text,double? Mean) Cell(List<AuditFilm> films,string key,string? total,int places,bool adds)
        {
            if (total!=null)
            {
                var pairs=films.Where(f=>f.Facts[total]?.Num() is double y && y!=0).ToArray();
                if (pairs.Length==0) return ("—",null);
                double rate=pairs.Sum(f=>f.Facts[key]?.Num() ?? 0)/pairs.Sum(f=>f.Facts.N(total));
                return (places>0 ? rate.ToString("F"+places,CultureInfo.InvariantCulture) : $"{rate*100:F0}%",null);
            }
            var got=films.Where(f=>f.Facts[key]!=null).Select(f=>f.Facts.N(key)).ToArray();
            if (got.Length==0) return ("—",null);
            double sum=got.Sum(),mean=sum/got.Length;
            return (adds ? Format(sum,places) : "mean "+Format(mean,places),mean);
        }
        List<string[]> rows=[];
        List<AuditFilm>[] both=[old?.Films ?? [],next.Films];
        foreach (var (name,key,total,p,adds) in Measures)
        {
            var (was,before)=Cell(both[0],key,total,p,adds);
            var (now,after)=Cell(both[1],key,total,p,adds);
            if (!Regex.IsMatch(was+now,"[1-9]")) continue;
            int places=Math.Max(p,after<100 ? 1 : 0);
            string change="";
            if (before is double x && after is double y)
            {
                change=$"{Format(x,places)} → {Format(y,places)}";
                if (x!=0) change+=$", {(y/x-1>=0 ? "+" : "")}{(y/x-1)*100:F0}%";
            }
            rows.Add([name,was,now,change]);
        }
        string Crowd(List<AuditFilm> films)
        {
            var spans=films.SelectMany(f=>f.Jobs).Where(j=>Audit.Builds.Contains(j.Group)).Select(j=>(j.Start,j.B)).ToList();
            return string.Join(" / ",Enumerable.Range(0,3).Select(count=>Mins(Audit.Clock(spans,count))));
        }
        string Middle(List<AuditFilm> films)
        {
            var copies=films.SelectMany(f=>f.Copies).Where(j=>j.Ok);
            return string.Join(" / ",new[]{false,true}.Select(company=>Median(copies.Where(j=>(j.Shared[0]!=0)==company).Select(j=>j.Secs))));
        }
        void Row(string label,Func<List<AuditFilm>,string> cell) => rows.Add([label,..both.Select(fs=>fs.Count>0 ? cell(fs) : "—"),""]);
        Row("First kickoff to the last first review, clock min",fs=>Mins(fs.Max(f=>f.Rounds[0].B)-fs.Min(f=>f.A),0));
        Row("First kickoff to the last release, clock min",fs=>Mins(fs.Max(f=>f.B)-fs.Min(f=>f.A),0));
        Row("Clock min with 1+ / 2+ / 3+ builds of the batch running",Crowd);
        Row("Median passing full copy with no other build / with company, s",Middle);
        string Head(AuditBatch? b) => b==null ? "Nothing earlier" : $"{Named(b.Parts)}, {Count(b.Films.Count,"film")}";
        return Table(["Measure",Head(old),Head(next),"Per film"],rows);
    }

    static string Older((string Label,string Value)[] columns,List<AuditFilm> films,List<string> reports)
    {
        string[] head=["Film",..columns.Select(c=>c.Label)];
        var rows=new SortedDictionary<int,string>();
        string key="| "+string.Join(" | ",head)+" |\n";
        foreach (string path in reports)
        {
            string text=File.ReadAllText(path).ReplaceLineEndings("\n");
            int index=text.IndexOf(key,StringComparison.Ordinal);
            if (index<0) continue;
            foreach (var line in text[(index+key.Length)..].Split('\n').Skip(1))
            {
                var m=Regex.Match(line,@"^\| \**Part (\d+)");
                if (!m.Success) break;
                rows.TryAdd(int.Parse(m.Groups[1].Value),line.Replace("**",""));
            }
        }
        foreach (var f in films)
            rows[f.N]=$"| **Part {f.N}** | "+string.Join(" | ",columns.Select(c=>$"**{Told(f,c.Value)}**"))+" |";
        return Table(head,[])+"\n"+string.Join('\n',rows.Values);
    }

    static string Advice(string? path)
    {
        string text=path==null ? "" : File.ReadAllText(path).ReplaceLineEndings("\n");
        text=text.Split("\n## Ranked savings")[^1];
        var rows=Regex.Matches(text,@"(?m)^\| *\d+ \|.*\|$").Select(m=>m.Value.Trim(' ','|').Split(" | ").Select(c=>c.Trim()).ToArray())
            .Where(r=>r.Length>3).Select(r=>new[]{r[0],r[1],Cut(r[3],220),"WRITE","WRITE"}).ToArray();
        return rows.Length==0 ? "WRITE: The earlier report has no ranked table. List its recommendations here." :
            Table(["#","Earlier recommendation","What it promised","In place?","What happened"],rows);
    }

    static string Changes(Context ctx,double since,double until)
    {
        if (!Directory.Exists(ctx.PathTo(".git"))) return "* Nothing was committed.";
        var log=Repository.Run(ctx,["log","--reverse",$"--since=@{(long)since}",$"--until=@{(long)until}","--format=%h %ct %s","--",
            "README.md","guides","app","native","house","shaders","gia","gia.toml"]);
        var lines=log.Stdout.Split('\n',StringSplitOptions.RemoveEmptyEntries).Select(s=>s.Split(' ',3))
            .Where(r=>r.Length==3).Select(r=>$"* {At(long.Parse(r[1]),"MMM d HH:mm")} `{r[0]}` {r[2]}").ToArray();
        return lines.Length==0 ? "* Nothing was committed." : string.Join('\n',lines);
    }

    static string Oddities(Context ctx,AuditBatch? old,AuditBatch next)
    {
        List<string> lines=[];
        foreach (var batch in new[] { next,old }.OfType<AuditBatch>())
            foreach (var (n,reason) in batch.Lost) lines.Add($"**Part {n} could not be measured:** {reason}.");
        var found=Metrics.Productions(ctx,[..next.Films.Select(f=>f.N)]);
        foreach (var f in next.Films)
        {
            void Note(string text) => lines.Add($"Part {f.N}: {text}");
            var extra=new[]{"codex","claude"}.SelectMany(k=>found[f.N].O(k).A("prod").Strings())
                .Except(f.Threads.Select(t=>t.Id)).Order(StringComparer.Ordinal).ToList();
            string? last=f.Copies.LastOrDefault(j=>j.Ok)?.Sha;
            if (!f.Released) Note("no release was found in its production thread.");
            if (extra.Count>0) Note($"production threads outside sessions.toml: {Listed(extra)}.");
            if (f.Later!=0) Note($"{Count(f.Later,"round")} after the release left out.");
            if (f.Outside.Count>0) Note($"{Count(f.Outside.Count,"logged run")} outside its rounds: {Listed(f.Outside.Select(j=>j.Kind).Distinct().Order(StringComparer.Ordinal))}.");
            if (f.Threads.Count>1) Note($"it was made in {f.Threads.Count} threads.");
            if (f.Sha.Length>0 && !string.IsNullOrEmpty(last) && last!=f.Sha)
                Note($"the last passing copy {Prefix(last,12)} is not the released {Prefix(f.Sha,12)}.");
        }
        foreach (var (kind,label) in new[]{("plan","planning"),("helper","helper")})
        {
            var aside=next.Films.SelectMany(f=>found[f.N].O("goose").A(kind).Strings()).Distinct().Select(id=>$"`{id}`").ToList();
            if (aside.Count>0) lines.Add($"Left out on purpose, {label} sessions: {Listed(aside)}.");
        }
        if (next.Near.Count>0) lines.Add($"Built during the same hours but not part of this batch: {Listed(next.Near.Keys.Order().Select(n=>$"Part {n}"))}.");
        return lines.Count>0 ? string.Join('\n',lines.Select((line,i)=>$"{i+1}. {line}")) : "Nothing in the records.";
    }

    static List<string> Digest(AuditBatch? old,AuditBatch next)
    {
        List<string[]> rows=[[..DigestColumns.Select(c=>c.Label)]];
        rows.AddRange(next.Films.Select(f=>DigestColumns.Select(c=>Told(f,c.Value)).ToArray()));
        var widths=Enumerable.Range(0,DigestColumns.Length).Select(i=>rows.Max(r=>r[i].Length)).ToList();
        var lines=rows.Select(row=>string.Join("  ",row.Select((c,i)=>c.PadLeft(widths[i])))).ToList();
        lines.Add("active and round 1 in minutes, looks alone + with work, drafts and full copies failed of all, programming as share of output");
        if (old is { Films.Count:>0 })
        {
            (string Name,string Key,int P)[] fields=[("active","active",1),("round 1","first_round",1),("input M","input_m",1),("pure looks","looks",0),("own code","code",0)];
            string Value(AuditBatch b,string key,int places) => b.Films.Average(f=>f.Facts.N(key)).ToString("N"+places,CultureInfo.InvariantCulture);
            lines.Add($"Per film since {Named(old.Parts)}: "+string.Join(", ",fields.Select(r=>$"{r.Name} {Value(old,r.Key,r.P)} → {Value(next,r.Key,r.P)}")));
        }
        return lines;
    }
}
