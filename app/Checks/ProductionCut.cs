using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Production
{
    /// Confirm the edit, meshes, imported poses and both sets of scene probes before spending time on a cut.
    public static string? Before(Context ctx,Performance show,string[]? shots,Action<string> log,CancellationToken cancel)
    {
        string? picture=null;
        void Verify(CancellationToken token)
        {
            var result=Verification.Run(ctx,Verification.Before,cancel:token,log:log);
            if (result.Code!=0) throw new Failure(string.Join("\n",result.Summary));
            picture=result.Data.GetValueOrDefault("picture_key") as string;
        }

        void CheckCuts(CancellationToken token)
        {
            using var play = new Play(ctx,show);
            CutChecks.Run(play,shots,token);
        }

        var source = Directed.Binding(ctx);
        RenderCut.RunChecks(Verify,shots == null ? null : CheckCuts,cancel);
        Directed.Prepared(ctx);
        Require(JsonNode.DeepEquals(source,Directed.Binding(ctx)),"edit","changed during pre-render verification");
        return picture;
    }

    /// Finish an interrupted review against its existing movie or check a newly written cut.
    public static void ReviewCut(Cut cut,Performance show,JsonObject? picture,Action<string> log,CancellationToken cancel)
    {
        var ctx = cut.Context;
        if (cut.Mode == "candidate")
        {
            try
            {
                var result=Verification.Run(ctx,Verification.Groups,cancel:cancel,candidateBuild:true,log:log);
                if (result.Code!=0) throw new Failure(string.Join("\n",result.Summary));
            }
            finally
            {
                if (picture != null) CutChecks.Remember(ctx,picture,cut.Destination,cut.MoviePath);
            }
        }
        else if (!RenderCut.CheckedPreview(cut))
        {
            var folder = cut.FileAt("checks");
            MovieCheck.Verify(ctx,cut.MoviePath,cut.Mode == "workprint",folder,log,cancel);
            if (picture != null) CutChecks.Remember(ctx,picture,cut.Destination,cut.MoviePath);
            Listen(ctx,show,cut.MoviePath,folder,log:log);
            Require(RenderCut.CheckedPreview(cut),cut.Mode,"incomplete review or changed movie");
        }
        else log("PASS current preview checks");
    }
}
