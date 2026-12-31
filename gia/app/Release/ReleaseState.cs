using System.Text.Json.Nodes;

namespace Gia;

/// One observation of release evidence. Writers take a fresh observation under their lock.
internal readonly record struct ReleaseState(bool Master,bool Finished,bool Started,JsonObject? Pending)
{
    public bool InProgress => !Finished && (Started || Pending!=null);
    public bool Frozen => Master || Finished || InProgress;

    public static ReleaseState Read(Context ctx,int n)
    {
        var last=ReleaseFiles.Last(ctx,n);
        if (last?.S("step") is "withdrawn" or "verified") last=null;
        return new(Path.Exists(ReleaseFiles.Master(ctx,n)),Path.Exists(ReleaseFiles.Finished(ctx,n)),
            Path.Exists(ReleaseFiles.Record(ctx,n,"state.json")) || Path.Exists(ReleaseFiles.Approval(ctx,n)) ||
            Path.Exists(ReleaseFiles.PathIn(ctx,n,"approval.json")),last);
    }
}
