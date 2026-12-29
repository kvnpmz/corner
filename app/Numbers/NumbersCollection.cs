using System.Globalization;
using System.Text.Json.Nodes;
using static Gia.NumbersStore;

namespace Gia;

/// Record each attempt before opening a dashboard, and only reuse a channel after verification.
public static class NumbersCollection
{
    static bool Ok(JsonObject state,string site) => state.O(site).S("status")=="ok";

    static string Save(NumbersStore store,string run,JsonObject state)
    {
        string report=NumbersReport.Review(store,run,state);
        store.Write(store.At(run,"status.json"),state.ToJsonString(Files.Pretty)+"\n");
        if (Sites.Any(site=>Ok(state,site))) store.Write(store.At("LATEST.md"),report);
        return report;
    }

    public static (string Folder,int Code,string Report) Collect(NumbersStore store,IReadOnlyDictionary<string,IVideoPlatform> platforms,
        bool force=false,string? only=null)
    {
        DateOnly day=store.Today;
        string date=Date(day);
        var attempts=store.Runs(date).ToArray();
        if (!force && only==null && attempts.FirstOrDefault() is string latest)
        {
            var saved=State(latest);
            if (Sites.All(site=>Ok(saved,site)))
            {
                store.Progress("Already captured today. Use pull to refresh again.");
                string path=store.At(latest,"REPORT.md");
                return (latest,0,Has(path) ? Read(path) : Save(store,latest,saved));
            }
        }
        string run=store.Folder(store.At("snapshots",date,store.Now.ToString("HHmmss",CultureInfo.InvariantCulture)),true);
        store.Progress("Using signed-in Firefox, keyboard focus and clipboard. Keep this workspace free until finished.");
        store.Progress(run);
        JsonObject state=[];
        foreach (string site in Sites)
        {
            if (only==site || force && only==null) continue;
            foreach (var attempt in attempts)
            {
                var item=State(attempt).O(site);
                if (item.Count==0) continue;
                if (item.S("status")=="ok")
                {
                    store.Reuse(attempt,run,site);
                    state[site]=item.DeepClone();
                }
                break;
            }
        }
        string status=store.At(run,"status.json");
        foreach (string site in Sites)
        {
            if (state.ContainsKey(site) || only!=null && site!=only) continue;
            if (store.Today!=day)
            {
                store.Progress("Date changed. Re-run to start a new day.");
                break;
            }
            store.Progress("Collecting "+site);
            string folder=store.Folder(store.At(run,site),true);
            state[site]=new JsonObject { ["status"]="running" };
            store.Write(status,state.ToJsonString(Files.Pretty));
            try
            {
                store.Desktop.Cancel.ThrowIfCancellationRequested();
                string? notes=platforms[site].Collect(store,folder,day);
                store.Desktop.Cancel.ThrowIfCancellationRequested();
                var verified=NumbersReport.Verify(folder,store.Stamp);
                if (!string.IsNullOrEmpty(notes)) verified["notes"]=notes;
                state[site]=verified;
            }
            catch (Exception e) when (e is not OutOfMemoryException)
            {
                string why=e switch
                {
                    CaptureProblem=>e.Message,
                    Failure { Code:4 } when e.Message.StartsWith("Install private",StringComparison.Ordinal)=>e.Message,
                    OperationCanceledException=>"KeyboardInterrupt",
                    _=>e.GetType().Name
                };
                state[site]=Data.Object(new {status="incomplete",reason=why,observed=store.Stamp});
                store.Progress(site+" "+why);
                if (e is DashboardSignIn or OperationCanceledException ||
                    why.Contains("focus",StringComparison.OrdinalIgnoreCase) ||
                    why.Contains("clipboard",StringComparison.OrdinalIgnoreCase) || why.StartsWith("Install private",StringComparison.Ordinal)) break;
            }
            finally { store.Write(status,state.ToJsonString(Files.Pretty)); }
        }
        string message=Save(store,run,state);
        bool ok=only!=null ? Ok(state,only) : Sites.All(site=>Ok(state,site));
        return (run,ok ? 0 : 1,message);
    }
}
