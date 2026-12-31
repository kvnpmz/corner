using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

/// Only a complete plan that fails the creative rules consumes a creative retry.
internal sealed class SubmissionFailure(string message,bool creative=false) : Failure(message)
{
    public bool Creative => creative;
}

public sealed partial class BatchPlans
{
    sealed record SubmittedPlan(string Id,string File,string Sha,string Text,JsonObject Plan);

    /// Read an explicitly selected legacy submission without trimming or normalizing line endings.
    static byte[] Excerpt(byte[] bytes,string lines)
    {
        var range=lines.Split('-');
        if (range.Length!=2 || !int.TryParse(range[0],out int first) || !int.TryParse(range[1],out int last) ||
            first<1 || last<first) throw Failure.Usage("Give --line FIRST-LAST, counting from 1.");
        int start=0,end=0;
        for (int line=1;line<=last;line++)
        {
            if (end>=bytes.Length) throw new Failure("The requested lines extend past the producer log.");
            if (line==first) start=end;
            int next=Array.IndexOf(bytes,(byte)'\n',end);
            end=next<0 ? bytes.Length : next+1;
        }
        return bytes[start..end];
    }

    SubmittedPlan ReadSubmission(JsonObject batch,string id,string? expected,string? lines)
    {
        string name=batch.S("name");
        var producer=batch.O("producer");
        string stem=$"producer-{batch.A("previous_plans").Count+1}";
        string file=stem+".toml",log=stem+".txt";
        if (producer.S("id")!=id || !id.StartsWith($"Plan {name} ",StringComparison.Ordinal) ||
            producer.S("output")!=log || producer["ended"]==null || batch.O("episodes").Count!=10)
            throw Failure.Refuse("The submission does not belong to the current completed producer attempt.");
        _=ProductionModels.Saved(batch.O("budget")).Assigned(producer);
        if (batch.N("deadline")<=store.Now.ToUnixTimeSeconds()) throw Failure.Refuse("Planning deadline reached.");
        if (lines!=null && (expected==null || producer.ContainsKey("submission") || producer.ContainsKey("submission_sha")))
            throw Failure.Refuse("Only a legacy attempt without a submission file can be recovered from a log.");
        if (lines==null && !producer.ContainsKey("submission"))
            throw new SubmissionFailure("Missing producer submission. Legacy logs require explicit recovery.");
        if (lines==null && producer.S("submission")!=file) throw Failure.Refuse("Wrong producer file.");
        string source=lines==null ? file : log;
        string path=Home(name,source);
        if (!Written(path)) throw new SubmissionFailure($"Missing or empty {source}.");
        byte[] bytes=File.ReadAllBytes(path);
        if (lines!=null) bytes=Excerpt(bytes,lines);
        string text;
        try { text=new UTF8Encoding(false,true).GetString(bytes); }
        catch (DecoderFallbackException) { throw new SubmissionFailure($"{source} is not valid UTF-8."); }
        string sha=Files.Digest(text);
        if (expected!=null && sha!=expected || lines==null && sha!=producer.S("submission_sha"))
            throw Failure.Refuse("Producer submission SHA-256 mismatch.");
        JsonObject plan;
        try { plan=new SessionRegistry(text,file).Parse(false); }
        catch (Failure e) { throw new SubmissionFailure(e.Message); }
        foreach (string part in batch.O("episodes").Keys())
            if (plan["part"+part] is not JsonObject)
                throw new SubmissionFailure($"Incomplete {file}. Missing [part{part}].");
        if (expected!=null)
        {
            producer["recovery"]=Data.Object(new {source,lines,at=BatchStore.Iso(store.Now),hold=batch["producer_hold"]});
            batch.Remove("producer_hold");
        }
        return new(id,file,sha,text,plan);
    }

    /// Publish the exact validated bytes. A stopped check can retry the same digest without replacing another plan.
    void PublishSubmission(JsonObject batch,SubmittedPlan submitted)
    {
        string name=batch.S("name");
        Repository.RequireSharedBaseline(store.Context);
        string brief=Home(name,BatchPages.Brief);
        if (!Written(brief) || Files.Sha(brief)!=batch.S("brief")) throw Failure.Refuse("The frozen batch brief changed.");
        foreach (var (part,start) in Claim(Parse(name),name))
        {
            var mine=batch.O("episodes").O(part.ToString());
            if (store.Held("produce"+part) || start!=mine.S("start") || !JsonNode.DeepEquals(Drafts(part),mine["locked"]))
                throw Failure.Refuse($"Part {part} changed since reservation.");
        }
        string plan=Home(name,Plan),path=Home(name,submitted.File);
        string? original=Written(plan) ? Files.Sha(plan) : null;
        if (original!=batch.S("empty_plan") && original!=submitted.Sha)
            throw Failure.Refuse("The reserved plan changed. Restore the original template.");
        var producer=batch.O("producer");
        if (producer["submission"]==null && BatchStore.Existing(path)==null)
            store.Write(path,submitted.Text,replace:false);
        if (!Written(path) || Files.Sha(path)!=submitted.Sha)
            throw Failure.Refuse("The producer submission changed during checks.");
        if (original!=submitted.Sha) store.Write(plan,submitted.Text);
        VerifySubmission(name,submitted);
        producer["submission"]=submitted.File;
        producer["submission_sha"]=submitted.Sha;
        batch["plan_producer"]=submitted.Id;
        batch["plan_sha"]=submitted.Sha;
    }

    void VerifySubmission(string name,SubmittedPlan submitted)
    {
        string path=Home(name,submitted.File),plan=Home(name,Plan);
        if (!Written(path) || Files.Sha(path)!=submitted.Sha || !Written(plan) || Files.Sha(plan)!=submitted.Sha ||
            Load(name)?.O("producer").S("id")!=submitted.Id)
            throw Failure.Refuse("The producer submission changed during checks.");
    }
}
