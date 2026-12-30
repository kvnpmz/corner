using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.AuditBatches;

namespace Gia;

public static partial class AuditReport
{
    internal static string Draft(Context ctx,AuditCode code,AuditBatch? old,AuditBatch next,string? before)
    {
        var fs=next.Films;
        var known=Reports(ctx,true).Where(r=>r.First<next.Parts[0]).Select(r=>r.Path).ToList();
        var seed=ctx.PathTo("benchmarks","CREW-BASELINE.md");
        string original=ctx.Settings.Text("paths.corner");
        if (!Files.Regular(seed) && original.Length>0) seed=Files.Inside(original,"benchmarks","CREW-BASELINE.md");
        if (Files.Regular(seed)) known.Add(seed);
        double start=fs.Min(f=>f.A);
        var meter=fs.SelectMany(f=>f.Meter).Order().ToList();
        string compared=old==null ? "No earlier batch was measured to compare it with." :
            $"It is compared with {Named(old.Parts)}, "+(before==null ? "which have no report of their own." :
                $"[{Path.GetFileName(before)}]({Path.GetRelativePath(ctx.PathTo("benchmarks"),before)}).");
        string Rows(string head,(string Label,string Value)[] columns) => Side(head,fs,Each(columns,Told));
        var blocks=new Dictionary<string,string>
        {
            ["SERIES"]=ctx.Settings.Text("series.name","GIA"),
            ["PARTS"]=Named(next.Parts),["BEFORE"]=old!=null ? Named(old.Parts) : "an earlier batch",
            ["RANGE"]=Span(next.Parts),["NEXT"]=(next.Parts[^1]+1).ToString(),
            ["DATE"]=DateTime.Now.ToString("yyyy-MM-dd"),["COUNT"]=Count(fs.Count,"film"),["COMPARED"]=compared,
            ["WHEN"]=$"{At(start,"MMM d HH:mm")} to {At(fs.Max(f=>f.B),"MMM d HH:mm")}",
            ["METER"]=meter.Count>0 ? $"The weekly Codex meter read {meter[0].Use:F0}% at the start and {meter[^1].Use:F0}% at the end. It counts all other use of the account too." : "",
            ["GLANCE"]=Rows("",Glance),["ROUNDS"]=Rounds(fs),["TIMELINES"]=Timelines(fs),["ACTIVITY"]=Activity(fs),
            ["PHASES"]=Phases(fs),["LENGTHS"]=Lengths(fs),["COMMANDS"]=Commands(fs),["CHECKS"]=Checks(fs),
            ["VOICES"]=VoiceJobs(fs),["BUILDS"]=Builds(fs),["LOOKS"]=Looking(fs),["PURPOSES"]=Calls(fs),
            ["TRIGGERS"]=Responding(fs),["CARRIED"]=Repeated(fs),["CUES"]=Rows("Said in cues",Cues),
            ["HOOKS"]=Hooks(code,fs),["CODE"]=Code(fs),["PROGRAMMING"]=Rows("Writing code",Programming),
            ["RECURRING"]=code.Recurring(next.Parts,[..fs.Select(f=>f.N)]),["LARGEST"]=Largest(ctx,fs),
            ["DIFFERENCES"]=Rows("",Differences),["COMPARISON"]=Compare(old,next),["ADVICE"]=Advice(before),
            ["CHANGES"]=Changes(ctx,old is {Films.Count:>0} ? old.Films.Max(f=>f.B) : start-86400,fs.Max(f=>f.A)),
            ["ODD"]=Oddities(ctx,old,next),["BASELINE"]=Older(Baseline,fs,known),["PACE"]=Older(Pace,fs,known),["CREW"]=Older(Crew,fs,known),
            ["SOURCES"]=Table(["Film","Record","Released SHA-256"],fs.Select(f=>new[]{
                $"Part {f.N}",Listed(f.Threads.Select(t=>$"`{Path.GetFileName(t.Path)}`")),$"`{Prefix(f.Sha,12)}`"}))
        };
        string template=Contracts.Text(Briefs.GuidePath(ctx,"AuditReport.md"));
        return Regex.Replace(template,@"\{([A-Z]+)\}",m=>blocks.TryGetValue(m.Groups[1].Value,out string? content) ? content :
            throw Failure.Missing("Unknown audit table "+m.Value));
    }

    /// Write local evidence and, only on request, a new report. Preserve any report already started.
    public static Result Run(Context ctx,int[] parts,int[]? against,bool draft)
    {
        var reports=Reports(ctx,true);
        if (against==null)
        {
            var previous=reports.FirstOrDefault(r=>r.Last<parts[0]);
            if (previous.Path!=null && previous.Last>=previous.First)
                against=Enumerable.Range(previous.First,previous.Last-previous.First+1).ToArray();
        }
        var code=new AuditCode(ctx);
        var batch=Audit.Batch(ctx,code,parts);
        if (batch.Films.Count==0) throw new Failure("nothing to measure. "+string.Join(". ",batch.Lost.Select(p=>$"Part {p.Key}: {p.Value}")));
        var old=against==null ? null : Audit.Batch(ctx,code,against);
        var before=reports.FirstOrDefault(r=>against!=null && r.First==against[0] && r.Last==against[^1]).Path;
        string title=Span(parts);
        string folder=ctx.PathTo(".cache","audit-"+title);
        string target=Report(ctx,parts);
        string text=Draft(ctx,code,old,batch,before);
        foreach (var f in batch.Films) Files.Write(Files.Inside(folder,$"part{f.N}.txt"),Evidence(f));
        Files.Write(Files.Inside(folder,"report.md"),text);
        bool saved=false;
        if (draft && target==ctx.PathTo("benchmarks","AUDIT-"+title+".md") && !Path.Exists(target))
        {
            try { Files.Write(target,text,false); saved=true; }
            catch (IOException) when (Files.Regular(target)) {}
        }
        int? marks=Unwritten(target);
        string state=marks==null ? "none" : saved ? "started" : "kept";
        string report=state switch
        {
            "none"=>"not started, --draft writes it",
            "started"=>$"written, {marks} places marked WRITE wait for you",
            _=>"exists, left as it is"+(marks>0 ? $", {marks} WRITE marks open" : "")
        };
        var result=new Result();
        result.Summary.AddRange(Digest(old,batch));
        foreach (var (n,reason) in batch.Lost) result.Note($"Part {n} could not be measured: {reason}");
        result.Note($"Evidence: {folder}/partN.txt for each film, report.md with the tables");
        result.Note($"Report: {target}, {report}");
        result.Next.Add("gia prompt audit "+title);
        result.MaxLines=result.Summary.Count+1;
        result.Artifacts["evidence"]=folder;
        result.Artifacts["report"]=target;
        Dictionary<string,JsonObject> MeasuresFor(AuditBatch? b) => (b?.Films ?? []).ToDictionary(f=>f.N.ToString(),f=>f.Facts);
        result.Data["films"]=MeasuresFor(batch);
        result.Data["against"]=MeasuresFor(old);
        result.Data["lost"]=batch.Lost;
        result.Data["report"]=state;
        result.Data["open"]=marks;
        return result;
    }
}
