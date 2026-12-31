using System.Text.Json.Nodes;

namespace Gia;

/// Freeze the production choices at reservation and share provider cooldowns across the batch.
internal sealed record ProductionModels(ProductionChat Primary,ProductionChat? Fallback)
{
    static ProductionModels Pair(ProductionChat primary,ProductionChat? fallback)
    {
        if (primary.Provider==fallback?.Provider)
            throw Failure.Refuse("Choose a different production fallback provider or disable failover.");
        return new(primary,fallback);
    }

    public static ProductionModels Current(Context ctx,bool ten=false)
    {
        var primary=ProductionChat.Current(ctx);
        var settings=ctx.Settings;
        string provider=settings.Text("batch.production_fallback_provider");
        string model=settings.Text("batch.production_fallback_model");
        bool configured=provider!="" || model!="";
        bool enabled=settings.Text("batch.production_failover") switch
        {
            ""=>configured || ten && primary==ProductionChat.Astra,
            "true"=>true,
            "false"=>false,
            _=>throw Failure.Usage("Set batch.production_failover to true or false.")
        };
        if (!enabled) return new(primary,null);
        return Pair(primary,configured ? ProductionChat.Checked(provider,model) : new("claude-acp","opus"));
    }

    public void Freeze(JsonObject budget)
    {
        Primary.Stamp(budget);
        if (Fallback!=null) budget["fallback"]=Data.Object(new {provider=Fallback.Provider,model=Fallback.Model});
    }

    public static ProductionModels Saved(JsonObject budget)
    {
        // Earlier budgets allowed only the original pair, or Astra before profiles were saved.
        var primary=ProductionChat.Read(budget) ?? ProductionChat.Astra;
        if (!budget.ContainsKey("fallback")) return new(primary,null);
        if (budget["fallback"] is not JsonObject saved || ProductionChat.Read(saved) is not ProductionChat fallback)
            throw Failure.Refuse("Incomplete saved production fallback. Restore the batch budget.");
        return Pair(primary,fallback);
    }

    public ProductionChat Assigned(JsonObject attempt)
    {
        var profile=ProductionChat.Read(attempt);
        if (profile==null && Fallback==null) return Primary;
        if (profile==null) throw Failure.Refuse("Missing model assignment for the production attempt.");
        if (profile!=Primary && profile!=Fallback) throw Failure.Refuse("Attempt is outside the saved production budget.");
        return profile;
    }

    public ProductionChat? Next(JsonObject batch,double clock)
    {
        if (batch.N("pause")>clock) return null;
        var until=batch.O("quota_until");
        if (until.N(Primary.Provider)<=clock) return Primary;
        return Fallback!=null && until.N(Fallback.Provider)<=clock ? Fallback : null;
    }

    public string Status(JsonObject batch,double clock)
    {
        if (batch.S("producer_hold")!="") return batch.S("producer_hold");
        static string Reset(double seconds) => BatchStore.Iso(BatchStore.Local(DateTimeOffset.FromUnixTimeSeconds((long)seconds)));
        var next=Next(batch,clock);
        if (next==null) return $"Production quota reached. Earliest retry {Reset(batch.N("pause"))}.";
        string reason=next==Primary ? "." : $". {Primary.Model} is limited until {Reset(batch.O("quota_until").N(Primary.Provider))}.";
        return $"Next production model is {next.Provider} {next.Model}"+reason;
    }

    public bool Cooldown(JsonObject batch,JsonObject attempt,double pauseMinutes)
    {
        var profile=Assigned(attempt);
        // Only quota can switch away from the primary. An inaccessible fallback must not drain the remaining calls.
        if (!attempt.B("quota") && !(profile==Fallback && attempt.B("unavailable"))) return false;
        double ended=BatchStore.When(attempt.S("ended")).ToUnixTimeSeconds();
        double reset=0;
        if (attempt.S("reset")!="")
        {
            try { reset=BatchStore.When(attempt.S("reset")).ToUnixTimeSeconds(); }
            catch (Failure) {}
        }
        if (reset<=ended)
        {
            reset=ended+Math.Max(60,pauseMinutes*60);
            attempt["reset_unknown"]=true;
        }
        attempt["failure"]=attempt.B("quota") ? "quota" : "unavailable";
        attempt["retry_at"]=reset;
        var until=(batch["quota_until"]??=new JsonObject()).Obj();
        until[profile.Provider]=Math.Max(reset,until.N(profile.Provider));
        double resume=until.N(Primary.Provider);
        if (Fallback!=null) resume=Math.Min(resume,until.N(Fallback.Provider));
        batch["pause"]=Math.Max(batch.N("pause"),resume);
        return true;
    }
}
