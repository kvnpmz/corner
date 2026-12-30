using System.Runtime.ExceptionServices;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class RenderCut
{
    /// Run the changed-shot sweep alongside verification. Cancel and join the other check on the first failure.
    public static void RunChecks(Action<CancellationToken> verify,Action<CancellationToken>? cuts,CancellationToken cancel=default)
    {
        cancel.ThrowIfCancellationRequested();
        if (cuts == null)
        {
            verify(cancel);
            cancel.ThrowIfCancellationRequested();
            return;
        }
        using var source = CancellationTokenSource.CreateLinkedTokenSource(cancel);
        ExceptionDispatchInfo? first = null;
        void Run(Action<CancellationToken> action)
        {
            try { action(source.Token); }
            catch (Exception error)
            {
                if (Interlocked.CompareExchange(ref first,ExceptionDispatchInfo.Capture(error),null) == null)
                    source.Cancel();
            }
        }
        var sibling = Task.Factory.StartNew(() => Run(cuts),CancellationToken.None,TaskCreationOptions.LongRunning,TaskScheduler.Default);
        try { Run(verify); }
        finally { sibling.GetAwaiter().GetResult(); }
        first?.Throw();
        cancel.ThrowIfCancellationRequested();
    }

    public static string? ClearanceHeadline(Context ctx)
    {
        JsonObject report;
        try
        {
            report = Files.Load(Files.Inside(ctx.Out,"checks/clearance.json")).Obj();
            if (report.S("direction") != Files.Sha(Files.Inside(ctx.Out,"direction.json"))) return null;
        }
        catch (Exception e) when (Unavailable(e)) { return null; }
        int count = report.A("cases").Count;
        if (count > 0) throw new Failure($"Clearance found {count} problem{(count==1 ? "" : "s")}, see out/checks/clearance.json");
        return "PASS clearance " + report.S("headline");
    }
}
