using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed record CheckStep(Context Context,JsonObject Step,Retained Prior,bool Development,bool Certify,
    Action<string> Log,CancellationToken Cancel)
{
    string Name => Step.S("name");
    int Episode => Context.Episode!.Value;
    string Movie => Cut.At(Context,"candidate").MoviePath;

    internal void Ready() => Log($"PASS prepared {Directed.Prepared(Context).Plan.Frames} frames");
    internal void Direction() => Log($"PASS verified {Directed.Verify(Context).Plan.Frames} frames and every compiled byte");
    internal void Rendered() => Log("PASS rendered "+Production.Candidate(Context,Movie));
    internal void Delivery()
    {
        Presets.Delivery(Movie);
        Log("PASS delivery encode");
    }

    internal void Gates()
    {
        using var play=new Play(Context,Directed.Prepared(Context));
        Clearance.Run(play,Prior.Clearance,Kept.Fresh,Log,Cancel);
        var scheduled=Certify ? Verification.Own(Context).A("tests").Strings().ToHashSet() : null;
        Production.Gates(play,Log,scheduled);
    }

    internal void Models()
    {
        using var play=new Play(Context,Directed.Prepared(Context));
        string validation=Files.Inside(Context.Out,"checks","poses","validation.json");
        bool reuse=Prior.Poses!=null && !Kept.Fresh && Files.Regular(validation) && Files.Sha(validation)==Prior.Poses;
        var models=PoseChecks.Models(play,Prior.Poses,Prior.Picture,Cancel);
        if (reuse) Log("REUSE posed models"+(Prior.Picture ? " and sampled picture" : ""));
        foreach (string warning in models.A("warnings").Strings()) Log("WARN "+warning);
        Log($"PASS Blender checked {models.I("poses")} poses");
    }

    internal void Video()
    {
        var options=new VideoOptions(Deep:Name=="video-deep",Force:!Development,Timing:Prior.Timing,VerifyInputs:Certify);
        Log($"PASS films/{Episode} "+VideoCheck.Run(Context,options,Cancel));
    }

    internal void Engine() => MovieCheck.Verify(Context,Movie,log:Log,cancel:Cancel);

    internal void Screen()
    {
        using var play=new Play(Context,Directed.Prepared(Context));
        Production.Screen(play,Movie,Log,Cancel);
        Log("PASS screening");
    }

    internal void Sidecar()
    {
        Production.Sidecar(Context);
        Log("PASS screening and candidate checksum");
    }

    internal void Test()
    {
        var words=Step.A("argv").Strings();
        Require(words.Length is 5 or 6 && words[3]=="test","verification","unknown check "+Name);
        string function=words[4];
        using var play=new Play(Context,Directed.Prepared(Context));
        JsonNode?[] other=[];
        if (words.Length==6)
        {
            Require(function.StartsWith("review_",StringComparison.Ordinal) && Context.PathTo(words[5])==Movie,function,"name the current movie");
            var metrics=Ratchet.Read(Files.Inside(Context.Out,"checks","checks.json"));
            Require(metrics.S("sha256")==Production.Candidate(Context,Movie),function,"check the current movie first");
            other=[metrics];
        }
        var message=play.Staging.Test(function,other);
        if (!string.IsNullOrWhiteSpace(message)) Log(message);
    }

    public void Execute()
    {
        Cancel.ThrowIfCancellationRequested();
        if (Parts.Checks.TryGetValue(Name,out var perform)) perform(this);
        else Test();
        Cancel.ThrowIfCancellationRequested();
    }

    public static Result One(Context ctx,string[] words)
    {
        int n=ctx.Episode!.Value;
        string kind=words[0];
        string name=kind switch
        {
            "ready"=>"direction-ready","verify-direction"=>"review-direction-verify",
            "rendered"=>"review-direction-candidate","delivery"=>"review-delivery-encode",
            "engine-check"=>"engine-check","test" when words.Length>=2=>words[1].StartsWith("review_") ?
                "review-"+words[1][7..] : words[1],
            _=>throw Failure.Usage("Unknown check "+kind)
        };
        if (kind=="test" && (Parts.Checks.ContainsKey(name) ||
            !(Verification.Own(ctx).A("tests").Strings().Contains(words[1]) ||
                Verification.Extra(ctx).Any(item=>"review_"+item.Name==words[1] && !item.Missing))))
            throw Failure.Usage("Choose a declared function in checks.lua");
        if (kind is "rendered" or "delivery" or "engine-check" || kind=="test" && words.Length==3)
            Require(ctx.PathTo(words[^1])==Cut.At(ctx,"candidate").MoviePath,kind,"supply this film's candidate");
        var row=Object(new {name,argv=new string[]{"gia","build",n.ToString()}.Concat(words)});
        var result=new Result();
        new CheckStep(ctx,row,new(),false,false,s=>result.Note(s),Resources.Cancel).Execute();
        return result;
    }
}
