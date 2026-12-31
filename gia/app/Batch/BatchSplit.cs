using System.Diagnostics;
using System.Text.Json.Nodes;
using static Gia.BatchPlans;

namespace Gia;

public sealed partial class BatchHands
{
    internal const string Attempts="model-attempts.json";

    /// Split and standalone jobs keep the same worker, part lock, prompt and timeout during handoff.
    void Chat(string label,string file,double seconds,string title,string text,string initialError="")
    {
        string? name=Environment.GetEnvironmentVariable("GIA_SPLIT_BATCH");
        var models=name==null ? ProductionModels.Current(store.Context) :
            ProductionModels.Saved((plans.Load(name) ?? throw new Failure("Missing split batch.")).O("production"));
        string path=name==null ? At(Attempts) : plans.Home(name,Attempts);
        string key="models-"+(name ?? "part"+part);
        var limits=store.Knobs.O("batch");
        var timer=Stopwatch.StartNew();
        string movie=ReleaseFiles.Candidate(store.Context,part);
        string? before=label is "repair" or "revision" && Written(movie) ? Files.Sha(movie) : null;
        bool Complete() => label switch
        {
            "writing"=>Written(plans.Script(part)),
            "planning"=>Written(plans.Brief(part)),
            _=>HasMovie() && (before==null || Files.Sha(movie)!=before)
        };
        for (int call=1;;call++)
        {
            string id=Guid.NewGuid().ToString("N");
            ProductionChat profile;
            using (store.Lock(key))
            {
                var log=store.Load(path) ?? new JsonObject();
                profile=models.Next(log,store.Now.ToUnixTimeSeconds()) ??
                    throw new Failure(models.Status(log,store.Now.ToUnixTimeSeconds()));
                var attempt=Data.Object(new {id,part,role=label,file,started=BatchStore.Iso(store.Now)});
                profile.Stamp(attempt);
                (log["attempts"]??=new JsonObject()).Obj()[id]=attempt;
                store.Save(path,log);
            }
            Rotate(file);
            Note($"{label} chat starts with {profile.Provider} {profile.Model}: {text.Split('\n',2)[0]}");
            string output=At(file+".txt"),errors=At(file+".err");
            var info=profile.Start(services,title,text);
            double left=seconds-timer.Elapsed.TotalSeconds;
            if (seconds>0 && left<=0) Stop("Production step timed out.");
            int code=services.Logged(info,left,output,errors,initialError);
            var result=Result(id,code,output,errors,store.Now,profile);
            Note($"{label} chat ended with code {code}");
            bool limited;
            using (store.Lock(key))
            {
                var log=store.Load(path).Obj();
                limited=models.Fallback!=null && models.Cooldown(log,result,limits.N("pause_minutes"));
                var attempts=log.O("attempts");
                attempts[id]=attempts.O(id).Merge(result);
                store.Save(path,log);
            }
            if (!limited || Complete()) return;
            if (call>=Math.Min(2,limits.I("tries"))) Stop("Production provider unavailable. Check the saved model attempts.");
            if (name!=null && BatchStore.Existing(plans.Home(name,"stop"))!=null) Stop("Batch stopped by hand.");
            CheckRelease();
            HandBack();
            text+=$"\nContinue from gia status {part} --resume --brief. Keep existing drafts, work and checks. Only finish the missing work.";
        }
    }
}
