namespace Gia;

public sealed partial class MixSession
{
    /// Apply a gain curve, add a recording directly or replace a passage, keeping the same clock.
    public void Edit(string operation, string stem, int start, int end, SoundClip x)
    {
        Data.Require(Stems.TryGetValue(stem, out var data) && start >= 0 && start < end && end <= Samples,
            stem, "choose a passage of this film");
        Data.Require(x.Channels is 1 or 2 && (x.Length == end-start || x.Length == 1), stem, "match the passage length");
        Data.Require(operation is "set" or "overlay" or "multiply", stem, "choose set, overlay or multiply");
        int stride = x.Length == 1 ? 0 : x.Channels;
        for (int i = start; i < end; i++)
        {
            int j = (i-start)*stride;
            for (int c = 0; c < 2; c++)
            {
                int k = i*2+c;
                double value = x.Samples[j + c*(x.Channels-1)];
                if (operation == "multiply") value = data[k] * (x.Single ? (float)value : value);
                else if (operation == "overlay") value += data[k];
                data[k] = (float)value;
            }
        }
    }

    /// Round off the peaks of a layer with a soft saturating curve.
    public void Saturate(string stem, int start, int end, double gain, double scale)
    {
        Data.Require(Stems.TryGetValue(stem, out var data) && start >= 0 && start < end && end <= Samples,
            stem, "choose a passage of this film");
        Data.Require(double.IsFinite(gain) && scale > 0, stem, "choose a positive saturation scale");
        for (int i = start*2; i < end*2; i++)
            data[i] = (float)gain * MathF.Tanh(data[i] / (float)scale);
    }
}
