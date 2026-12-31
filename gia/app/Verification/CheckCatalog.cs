namespace Gia;

internal enum CheckRoute { Step, Production, Video, Alias }

/// The implementation of a fixed check. The independent minimum stays in the release contract.
internal sealed record CheckRule(string Name,string Mode,Action<CheckStep> Run,CheckRoute Route=CheckRoute.Step,
    bool Movie=false,bool Standard=false,bool Reusable=true)
{
    public string[] Arguments(string number,string candidate) => Route switch
    {
        CheckRoute.Video when Name=="video-deep"=>["gia","check",number,"--deep","--force"],
        CheckRoute.Video=>["gia","check",number,"--force"],
        _ when Movie=>["gia","build",number,Mode,candidate],
        _=>["gia","build",number,Mode]
    };
}

internal static class CheckCatalog
{
    // The standard subset runs in declaration order when no local checks are needed.
    internal static readonly IReadOnlyList<CheckRule> Rules=Array.AsReadOnly<CheckRule>([
        new("direction-ready","ready",s=>s.Ready(),Standard:true,Reusable:false),
        new("review-direction-verify","verify-direction",s=>s.Direction(),Standard:true),
        new("review-production-gates","gates",s=>s.Gates(),CheckRoute.Production,Standard:true),
        new("review-production-models","models",s=>s.Models(),CheckRoute.Production,Standard:true),
        new("video-normal","check",s=>s.Video(),CheckRoute.Video,Standard:true),
        new("video-deep","check",s=>s.Video(),CheckRoute.Video,Standard:true),
        new("review-direction-candidate","rendered",s=>s.Rendered(),Movie:true),
        new("direction-candidate","rendered",s=>s.Rendered(),CheckRoute.Alias,Movie:true),
        new("engine-check","engine-check",s=>s.Engine(),Movie:true),
        new("review-delivery-encode","delivery",s=>s.Delivery(),Movie:true),
        new("review-production-screen","screen",s=>s.Screen(),CheckRoute.Production,Movie:true),
        new("candidate-sidecar","sidecar",s=>s.Sidecar(),CheckRoute.Production,Reusable:false)
    ]);

    static readonly Dictionary<string,CheckRule> ByName=Rules.ToDictionary(r=>r.Name);
    static readonly Dictionary<string,CheckRule> ByMode=Rules.Where(r=>r.Route is CheckRoute.Step or CheckRoute.Production)
        .ToDictionary(r=>r.Mode);
    internal static CheckRule Get(string name)=>ByName.GetValueOrDefault(name) ??
        throw Failure.Refuse("Missing required verification check "+name);
    internal static CheckRule? Build(string mode)=>ByMode.GetValueOrDefault(mode);
}
