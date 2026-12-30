namespace Gia;

/// Select one reviewed cut from a message whose sender is supplied by the conversation host.
public static class ReleaseAuthority
{
    public enum Sender { Unknown, Agent, Owner }
    public const string Worker="GIA_BATCH_REVIEW_ONLY";

    public static string? Select(Context ctx,int n,Sender sender,string? message,string reviewed)
    {
        if (sender!=Sender.Owner || !Recovery.Sha(reviewed) || string.IsNullOrWhiteSpace(message)) return null;
        var sha=reviewed.ToLowerInvariant();
        string series=ctx.Settings.Text("series.name","GIA");
        string full=$"I approve {series} Part {n} for release, SHA-256 {sha}.";
        string[] forms=[$"approve part{n} {sha}",$"I approve Part {n} for release, {sha}",
            $"I approve Part {n} for release, SHA-256 {sha}",full,
            full+$" Release exactly that file by following the release steps in {ctx.Root}/guides/CONTRACT.md."];
        if (!forms.Contains(message.Trim(),StringComparer.OrdinalIgnoreCase)) return null;
        string movie=ReleaseFiles.Candidate(ctx,n);
        if (!Files.Singular(movie) || Files.Sha(movie)!=sha) return null;
        Packet.Insist(ctx,n,sha);
        CheckBatch(ctx,n,sha);
        return sha;
    }

    public static void CheckBatch(Context ctx,int n,string sha)
    {
        if (!BatchStory.Active(ctx,n) && !File.Exists(ctx.PathTo("films",n.ToString(),"out","batch-reference.json"))) return;
        var store=new BatchStore(ctx);
        var story=new BatchStory(store,n);
        var marker=store.Load(story.Marker) ?? throw Failure.Refuse("Missing batch review record.");
        string name=marker.S("batch");
        var batch=new BatchPlans(store).Load(name) ?? throw Failure.Refuse("Missing checked batch.");
        var part=batch.O("episodes").O(n.ToString());
        if (batch.S("contract")!=BatchTen.Contract || part.S("revision")!="" || part.S("stopped")!="" ||
            part.O("finished").S("sha256")!=sha || store.Held("produce"+n))
            throw Failure.Refuse("The batch has not finished reviewing this exact version.");
        story.Check("review");
    }
}
