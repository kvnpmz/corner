using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Production
{
    /// Confirm the edit, meshes, imported poses and both sets of scene probes before spending time on a cut.
    public static void Before(Context ctx,Performance show,string[]? shots,Action<string> log,CancellationToken cancel)
    {
        void Verify(CancellationToken token)
        {
            var live = Directed.Verify(ctx);
            using var play = new Play(ctx,live);
            Clearance.Run(play,log:log,cancel:token);
            Gates(play,log);
            var models = PoseChecks.Models(play,cancel:token);
            foreach (string warning in models.A("warnings").Strings()) log("WARN "+warning);
            log($"PASS Blender checked {models.I("poses")} poses");
            foreach (bool deep in new[] {false,true})
                log("PASS "+VideoCheck.Run(ctx,new(Deep:deep,Force:true,VerifyInputs:true),token));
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
    }

    /// Finish an interrupted review against its existing movie or check a newly written cut.
    public static void ReviewCut(Cut cut,Performance show,JsonObject? picture,Action<string> log,CancellationToken cancel)
    {
        var ctx = cut.Context;
        if (cut.Mode == "candidate")
        {
            try
            {
                Candidate(ctx);
                Presets.Delivery(cut.MoviePath);
                MovieCheck.Verify(ctx,cut.MoviePath,log:log,cancel:cancel);
                using var play = new Play(ctx,show);
                Screen(play,cut.MoviePath,log,cancel);
                Sidecar(ctx);
                log("PASS screening and candidate checksum");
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
