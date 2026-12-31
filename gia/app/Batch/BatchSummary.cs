using System.Text.Json.Nodes;
using static Gia.BatchPages;

namespace Gia;

/// Keep review movies, attempts, guide changes and decisions for the owner together.
public sealed class BatchSummary(BatchStore store)
{
    public const string FileName="REPORT.md";
    readonly BatchRecords records=new(store);
    readonly BatchServices services=new(store);
    readonly BatchPlans plans=new(store);
    readonly BatchRunner runner=new(store);

    IEnumerable<string> Film(int n,JsonObject mine)
    {
        var record=records.Load(n) ?? [];
        var told=record["described"] as JsonObject ?? [];
        var meant=record["intended"] as JsonObject ?? [];
        var now=runner.Ready(n) ?? mine.O("finished");
        bool fits=told.S("film_sha256")==now.S("sha256");
        yield return $"### Part {n} • {(record.S("title") is {Length:>0} title ? title : "untitled")}";
        yield return "";
        yield return $"* Movie: `{now.S("movie")}`, {now.N("seconds"):F1} seconds";
        yield return $"* SHA-256: `{now.S("sha256")}`";
        if (fits) yield return "* Story: "+told.S("premise");
        if (meant.S("lane") is {Length:>0} lane)
        {
            string based=string.Join(", ",meant.A("builds_on").Select(m=>"Part "+m));
            yield return $"* Direction: {lane}, {plans.Meaning(lane)}"+(based!="" ? $" (builds on {based})" : "");
        }
        if (meant["test"] is JsonObject test)
        {
            bool? delivered=fits ? BatchLearn.Check(records.Traits(record),test.S("condition")) : null;
            string verdict=delivered switch
            {
                true=>"the finished film does it",false=>"the finished film does something else, so it does not count as a test",
                null=>"not checked yet"
            };
            yield return $"* Tries out: {test.S("asked_for")} Result: {verdict}.";
        }
        if (fits && meant.S("family")!="" && told.S("family")!=meant.S("family"))
            yield return $"* It became a different kind of story than planned: {told.S("family")} instead of {meant.S("family")}.";
        if (now.S("sha256")!=mine.O("finished").S("sha256")) yield return "* It was changed after this batch finished it.";
        foreach (string line in services.Reply("look",n.ToString(),"--tell").A("summary").Strings()) yield return "* "+line;
        yield return "";
    }

    IEnumerable<int[]> Together(IEnumerable<int> done)
    {
        var tests=done.Select(n=>(n,test:records.Load(n)?["intended"]?["test"] as JsonObject)).Where(k=>k.test!=null);
        foreach (var group in tests.GroupBy(k=>k.test!.S("question")))
            if (group.Select(k=>k.test!.S("side")).Distinct().Count()==2) yield return group.Select(k=>k.n).Order().ToArray();
    }

    public string Build(string name,bool ending=false)
    {
        using var guard=store.Lock("prepare");
        var (batch,word)=runner.Standing(name,ending);
        new BatchLedger(store).Update(batch);
        var parts=batch.O("episodes").ToDictionary(k=>int.Parse(k.Key),k=>k.Value.Obj());
        var done=parts.Where(k=>k.Value["finished"]!=null).ToDictionary();
        string read=string.Join(", ",batch.O("numbers").O("platforms").Select(k=>
            FormattableString.Invariant($"{BatchPosts.Label(k.Key)} {BatchStore.When(k.Value.Obj().S("observed")):MMM d HH:mm}")));
        List<string> lines=[$"# Batch {name}","",$"{done.Count} of {parts.Count} review movies are ready. The batch is {word}. "+
            $"It was planned from numbers read at these times: {(read!="" ? read : "none")}.",""];
        if (batch.S("contract")==BatchTen.Contract && new BatchLedger(store).Report(name) is JsonObject audit)
            lines.AddRange(BatchOperations.Summary(audit));
        var numbers=batch.O("numbers");
        if (numbers.A("stale").Count>0 || numbers.A("missing").Count>0)
            lines.AddRange(["Not everything was current when it was planned. "+numbers.S("text"),""]);
        foreach (var (n,mine) in done) lines.AddRange(Film(n,mine));
        if (done.Count<parts.Count)
        {
            lines.AddRange(["## Not finished",""]);
            foreach (var (n,row) in parts.Keys.Zip(runner.Rows(batch)))
                if (!done.ContainsKey(n)) lines.Add("* "+row);
            lines.Add("");
        }
        List<string> trouble=[];
        foreach (var (n,mine) in parts)
            foreach (var trial in mine.A("earlier").Concat(mine.A("tries")).Select(Data.Obj))
                if (!trial.B("ok")) trouble.Add($"* Part {n}: {BatchRunner.Stages[trial.S("step")]} took more than one try");
        var after=batch["guides_after"] as JsonObject ?? plans.Guides();
        foreach (var (file,hash) in batch.O("guides"))
            if (after.S(file)!=hash.Str()) trouble.Add($"* {file} was changed while the batch was running, so later episodes may follow newer rules.");
        if (trouble.Count!=0) lines.AddRange(["## On the way","",..trouble.Distinct(),""]);
        if (done.Count!=0)
            lines.AddRange(["## What you can do","","* To ask for changes, write what you want in plain words and name the part.",
                "* To release one, send: \"I approve Part N for release, SHA-256\" and the full code from above.",
                "* Post them on the same day if you can, because films are compared with others from that day."+string.Concat(Together(done.Keys)
                    .Select(group=>$" {BatchFresh.Parts(group)} try out both sides of one question, so they belong together.")),
                "* After posting, run `gia numbers` on your desktop or let its scheduled job run. The next batch learns from these films by itself.",""]);
        var against=ForTheOwner(store.Load(plans.Home(name,BatchLearn.Findings)) ?? []);
        if (against.Length>0)
        {
            lines.AddRange(["## What only you can decide","","These numbers point away from something you asked for. No agent acts on them.",""]);
            foreach (var (_,e) in against)
                lines.Add($"* {Capital(e.S(e.S("side")+"_is"))} did better. {Evidence(e)}. {Capital(Say(e.S("strength")))}. {e.S("guide_says")}");
            lines.Add("");
        }
        string text=string.Join('\n',lines);
        store.Write(plans.Home(name,FileName),text);
        return text;
    }
}
