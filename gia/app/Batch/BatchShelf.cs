using System.Text.Json.Nodes;
using System.Globalization;

namespace Gia;

/// Publish local relative links only after verifying the bytes for this version.
public sealed class BatchShelf(BatchStore store)
{
    readonly BatchPlans plans=new(store);
    public const string Route="Batch: app/Commands/BatchCommand.cs → app/Batch/BatchStudio.cs → BatchTen.cs → BatchRunner.cs + BatchPrimary.cs. Strategy: app/Parts.Reporting.cs → IBatchChat in app/Batch/BatchChat.cs. Tests: tests/BatchTenTests.cs and specs/features/StoryCauses.feature.";

    public IEnumerable<string> History(string key)
    {
        string name=key=="latest" ? plans.Everything().LastOrDefault()?.S("name") ?? throw new Failure("No batch yet.") : BatchPlans.Name(key);
        int[] parts=BatchPlans.Parse(name);
        if (parts.Length>100) throw Failure.Usage("Choose up to 100 parts.");
        string[] files=parts.SelectMany(n=>new[] { $"films/{n}",$"masters/part{n}.md",$"masters/part{n}.checks.json" }).ToArray();
        var history=Repository.Run(store.Context,["log","-200","--format=%h %s","--",..files]).Require("film history");
        yield return $"Parts {name} • release and story history";
        foreach (string line in history.Split('\n',StringSplitOptions.RemoveEmptyEntries))
            if (!System.Text.RegularExpressions.Regex.IsMatch(line,@"^\w+ Record Part \d+ (conform|sources|workprint|approve|prep)\b"))
                yield return line;
        yield return "Studio changes";
        foreach (string line in Repository.Run(store.Context,["log","-6","--format=%h %s","--","app","house","guides"])
            .Require("studio history").Split('\n',StringSplitOptions.RemoveEmptyEntries)) yield return line;
        yield return "All milestones remain in git log -- films/N";
    }

    public string Open(string key)
    {
        using var guard=store.Lock("shelf");
        var latest=plans.Everything().LastOrDefault();
        string name=key=="latest" ? latest?.S("name") ?? throw new Failure("No batch yet.") : BatchPlans.Name(key);
        var batch=plans.Load(name);
        if (batch==null && int.TryParse(name,out int n))
            batch=plans.Everything().LastOrDefault(b=>b.O("episodes").ContainsKey(n.ToString()));
        return Publish(key=="latest" ? key : name,name,batch,null);
    }

    public void Refresh(JsonObject batch,IReadOnlyDictionary<int,JsonObject>? reviews=null)
    {
        using var guard=store.Lock("shelf");
        string name=batch.S("name");
        reviews??=new BatchRunner(store).ReportRows(batch).Where(row=>row.Review!=null).ToDictionary(row=>row.Part,row=>row.Review!);
        Publish(name,name,batch,reviews);
        if (plans.Everything().LastOrDefault()?.S("name")==name) Publish("latest",name,batch,reviews);
    }

    string Publish(string key,string name,JsonObject? batch,IReadOnlyDictionary<int,JsonObject>? reviews)
    {
        var ctx=store.Context;
        string folder=store.PathAt("shelf",key);
        string Local(string file) => Files.Inside(folder,file);
        string Relative(string file) => Path.GetRelativePath(folder,file);
        string Link(string label,string path) => Files.Regular(path) ? $"[{label}](<{Relative(path)}>)" : label+" unavailable";
        List<string> review=["#EXTM3U"],released=["#EXTM3U"];
        List<string> index=[$"# Parts {name}","","[Review only](review.m3u) · [Released masters only](released.m3u)",""];
        foreach (int n in BatchPlans.Parse(name))
        {
            string film=ctx.PathTo("films",n.ToString()),stem=ctx.PathTo("masters","part"+n);
            string At(string path) => Files.Inside(film,path);
            var mine=batch?.O("episodes").O(n.ToString()) ?? [];
            string path=stem+".mp4";
            bool master=Files.Regular(path);
            if (!master) path=ReleaseFiles.Candidate(ctx,n);
            string state=mine.S("stopped")!="" ? "held" : "missing";
            string sha="",duration="unknown",title=$"Part {n}";
            bool valid=false;
            try
            {
                var source=new BatchFilm(ctx,n);
                if (source.Title!="") title+=" • "+source.Title;
                if (Files.Regular(path))
                {
                    JsonObject? cut=null;
                    if (!master && state!="held" && mine["finished"]!=null)
                        cut=reviews==null ? new BatchRunner(store).Current(n,mine).Review : reviews.GetValueOrDefault(n);
                    sha=Files.Sha(path);
                    valid=master ? BatchLedger.Released(ctx.Root,n,sha) : cut?.S("sha256")==sha;
                    double seconds=master ? source.Seconds() ?? 0 : cut?.N("seconds") ?? 0;
                    if (seconds>0) duration=seconds.ToString("0.###",CultureInfo.InvariantCulture);
                    state=valid ? master ? "released • approved" : "review • awaiting owner" : "held or superseded";
                    if (valid)
                    {
                        var list=master ? released : review;
                        list.Add($"#EXTINF:{(seconds>0 ? duration : "-1")},{title}");
                        list.Add(Relative(path));
                    }
                }
            }
            catch (Exception e) when (e is Failure or IOException or System.Text.Json.JsonException)
            {
                valid=false;
                state="held • check evidence";
            }
            index.AddRange([$"## {title}",$"{state} · {duration} s · {mine.S("lane")}",valid ? $"SHA-256 `{sha}`" : "No verified checksum",
                (valid ? Link("Movie",path) : "No current movie")+" · "+Link("Script",At("script.md"))+" · "+Link("Brief",At("brief.md"))+
                " · "+Link("Notes",At("notes.md"))+" · "+Link("Card",master ? stem+".md" : At("card.md"))+" · "+
                Link("Checks",master ? stem+".checks.json" : At("out/checks/review-packet.md"))+" · "+Link("Comparison",At("out/parity.json")),""]);
        }
        if (batch!=null)
            foreach (string file in new[]{"REPORT.md","production.json","comparison.md"})
                index.Add(Link(file,plans.Home(batch.S("name"),file))+"  ");
        if (name=="57-66") index.Add(Link("Audit",ctx.PathTo("benchmarks","AUDIT-57-66.md")));
        void Save(string file,List<string> lines)
        {
            string text=string.Join('\n',lines)+"\n";
            if (!Files.Regular(Local(file)) || File.ReadAllText(Local(file))!=text) store.Write(Local(file),text);
        }
        Save("review.m3u",review);
        Save("released.m3u",released);
        Save("INDEX.md",index);
        return $"{name} • {Local("INDEX.md")}\nReview {(review.Count-1)/2} • {Local("review.m3u")}\nReleased {(released.Count-1)/2} • {Local("released.m3u")}";
    }
}
