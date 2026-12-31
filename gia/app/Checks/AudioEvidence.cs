using System.Text.Json.Nodes;

namespace Gia;

/// Interpret measured values independently of the engine's recorded pass label.
internal readonly record struct AudioEvidence(double Loudness,double Peak,long Lag,double Correlation,
    string? LevelError,string? SyncError)
{
    public bool LevelsPass => LevelError==null && Mixer.LevelIssues(Loudness,Peak).Count==0;
    public bool SyncPass => SyncError==null && Lag<=1 && Correlation>=.90;
    public string? Invalid => LevelError ?? SyncError;

    public static AudioEvidence Read(JsonObject data)
    {
        bool levels=data["integrated_LUFS"].IsNumber() && data["true_peak_dBTP"].IsNumber();
        long lag=0;
        double minimum=1;
        AudioEvidence Result(string? error)=>new(levels ? data.N("integrated_LUFS") : 0,
            levels ? data.N("true_peak_dBTP") : 0,lag,minimum,levels ? null : "invalid audio levels",error);

        if (!data["frames"].IsInt() || data.I("frames")<=0 || !data["mix_samples_per_channel"].IsInt() ||
            data.I("mix_samples_per_channel")!=(long)Sound.Spf*data.I("frames"))
            return Result("picture and sound clocks disagree");
        int samples=data.I("mix_samples_per_channel");
        if (data["sync_windows"] is not JsonArray { Count:3 } windows)
            return Result("need three distinct sync windows");
        var starts=new HashSet<int>();
        foreach (var row in windows)
        {
            if (row is not JsonObject w || !w["start_sample"].IsInt() || !w["length"].IsInt() ||
                !w["delay_samples"].IsInt() || !w["correlation"].IsNumber()) return Result("invalid sync windows");
            int start=w.I("start_sample"),length=w.I("length");
            double correlation=w.N("correlation");
            if (start<0 || length<=0 || length>samples-start || correlation is < -1 or > 1)
                return Result("invalid sync windows");
            if (!starts.Add(start)) return Result("need three distinct sync windows");
            lag=Math.Max(lag,Math.Abs((long)w.I("delay_samples")));
            minimum=Math.Min(minimum,correlation);
        }
        return Result(null);
    }
}
