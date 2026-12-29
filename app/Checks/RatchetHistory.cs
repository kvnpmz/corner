using System.Text.Json.Nodes;

namespace Gia;

public static partial class Ratchet
{
    /// Prefer earlier releases and name each unverifiable film passed over on the way.
    public static (JsonObject? Measures,JsonObject Facts) Comparison(Context ctx,int n,int? chosen=null)
    {
        int[] ready = [..Contracts.Delivered(ctx,true).Where(k => k >= 15 && k != n)];
        var skipped = new JsonArray();
        JsonObject Facts(int? part,string why) => Data.Object(new { part,why,passed_over = skipped });
        if (chosen is int selected)
        {
            if (!ready.Contains(selected))
            {
                string choices = ready.Length == 0 ? "none yet" : string.Join(", ",ready);
                throw Failure.Refuse($"Part {selected} is not a released film with comparable measurements, choose from {choices}");
            }
            return (Baseline(ctx,selected),Facts(selected,"chosen with --against"));
        }
        foreach (int part in ready.Where(k => k < n).Reverse().Concat(ready.Where(k => k > n)))
        {
            JsonObject measurements;
            try { measurements = Baseline(ctx,part); }
            catch (Exception error) when (error is IOException or UnauthorizedAccessException or Failure or ArgumentException)
            {
                string detail = error.Message;
                skipped.Add(Data.Object(new { part,why = detail[..Math.Min(200,detail.Length)] }));
                continue;
            }
            string why = part < n ? "the nearest earlier release" : "the nearest later release, nothing earlier is comparable";
            if (skipped.Count > 0) why += " with evidence that verifies";
            return (measurements,Facts(part,why));
        }
        return (null,Facts(null,"no released film has comparable measurements"));
    }
}
