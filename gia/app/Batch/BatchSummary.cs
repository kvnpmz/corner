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

    IEnumerable<string> Film(int n,JsonObject now)
    {
        var record=records.Load(n) ?? [];
        var told=record["described"] as JsonObject ?? [];
        var meant=record["intended"] as JsonObject ?? [];
        var source=new BatchFilm(store.Context,n);
        bool fits=told.S("film_sha256")==now.S("sha256");
        string title=source.Title is {Length:>0} named ? named : record.S("title");
        string story=fits ? told.S("premise") : source.Card().GetValueOrDefault("Story") ?? "";
        yield return $"### Part {n} • {(title!="" ? title : "untitled")}";
        yield return "";
        yield return $"* Movie: `{now.S("movie")}`, {now.N("seconds"):F1} seconds";
        yield return $"* SHA-256: `{now.S("sha256")}`";
        if (story!="") yield return "* Story: "+story;
        if (now.A("recurring").Count>0)
            yield return "* Rule 13 • "+string.Join(", ",now.A("recurring").Strings());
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
        foreach (string line in services.Reply("look",n.ToString(),"--tell").A("summary").Strings()) yield return "* "+line;
        yield return "";
    }

    IEnumerable<int[]> Together(IEnumerable<int> done)
    {
        var tests=done.Select(n=>(n,test:records.Load(n)?["intended"]?["test"] as JsonObject)).Where(k=>k.test!=null);
        foreach (var group in tests.GroupBy(k=>k.test!.S("question")))
            if (group.Select(k=>k.test!.S("side")).Distinct().Count()==2) yield return group.Select(k=>k.n).Order().ToArray();
    }

    static IEnumerable<string> Production(JsonObject batch)
    {
        static string Label(JsonObject job)
        {
            string who=job.S("model")=="" ? "unrecorded" : job.S("provider")+" "+job.S("model");
            return who+(job.S("failure")=="" ? "" : $" ({job.S("failure")})");
        }
        yield return "## Production attempts";
        yield return "";
        yield return $"* {batch.I("calls")} of {batch.O("budget").I("batch_calls")} calls reserved.";
        if (batch["producer"] is JsonObject producer)
            yield return "* Plan • "+string.Join(" → ",batch.A("previous_plans").Select(Data.Obj).Append(producer).Select(Label));
        foreach (var (part,entry) in batch.O("episodes"))
        {
            var sessions=entry.Obj().A("sessions");
            if (sessions.Count>0) yield return $"* Part {part} • "+string.Join(" → ",sessions.Select(Data.Obj).Select(Label));
        }
        if (batch.S("producer_hold")!="") yield return "* "+batch.S("producer_hold");
        yield return "";
    }

    public string Build(string name,bool ending=false)
    {
        using var guard=store.Lock("prepare");
        var (batch,word)=runner.Standing(name,ending);
        var rows=runner.ReportRows(batch).ToArray();
        var ready=rows.Where(row=>row.Review!=null).ToDictionary(row=>row.Part,row=>row.Review!);
        if (ending) new BatchLedger(store).Update(batch,ready);
        else if (batch.S("contract")==BatchTen.Contract) new BatchShelf(store).Refresh(batch,ready);
        string read=string.Join(", ",batch.O("numbers").O("platforms").Select(k=>
            FormattableString.Invariant($"{BatchPosts.Label(k.Key)} {BatchStore.When(k.Value.Obj().S("observed")):MMM d HH:mm}")));
        List<string> lines=[$"# Batch {name}","",$"{ready.Count} of {rows.Length} review movies are ready. The batch is {word}. "+
            $"It was planned from numbers read at these times: {(read!="" ? read : "none")}.",""];
        if (batch.S("contract")==BatchTen.Contract)
        {
            lines.AddRange(Production(batch));
            if (new BatchLedger(store).Report(name) is JsonObject audit) lines.AddRange(BatchOperations.Summary(audit));
        }
        var numbers=batch.O("numbers");
        if (numbers.A("stale").Count>0 || numbers.A("missing").Count>0)
            lines.AddRange(["Not everything was current when it was planned. "+numbers.S("text"),""]);
        foreach (var (n,movie) in ready) lines.AddRange(Film(n,movie));
        if (ready.Count<rows.Length)
        {
            lines.AddRange(["## Other films",""]);
            foreach (var row in rows.Where(row=>row.Review==null)) lines.Add("* "+row.Text);
            lines.Add("");
        }
        List<string> trouble=[];
        foreach (var (n,item) in batch.O("episodes"))
            foreach (var trial in item.Obj().A("earlier").Concat(item.Obj().A("tries")).Select(Data.Obj))
                if (!trial.B("ok")) trouble.Add(trial.S("sha256")!="" ?
                    $"* Part {n}: nobody noted what the film contains yet. `gia batch describe {n}` does it." :
                    $"* Part {n}: {BatchRunner.Stages[trial.S("step")]} took more than one try");
        var after=batch["guides_after"] as JsonObject ?? plans.Guides();
        foreach (var (file,hash) in batch.O("guides"))
            if (after.S(file)!=hash.Str()) trouble.Add($"* {file} was changed while the batch was running, so later episodes may follow newer rules.");
        if (trouble.Count!=0) lines.AddRange(["## On the way","",..trouble.Distinct(),""]);
        if (ready.Count!=0)
            lines.AddRange(["## What you can do","","* To ask for changes, write what you want in plain words and name the part.",
                "* To release one, send: \"I approve Part N for release, SHA-256\" and the full code for that ready review movie.",
                "* Post them on the same day if you can, because films are compared with others from that day."+string.Concat(Together(ready.Keys)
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
