using System.Numerics;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class MovieCheck
{
    static double[] Mono(ReadOnlySpan<float> stereo)
    {
        Need(stereo.Length % 2 == 0,"Incomplete stereo sample");
        var values = new double[stereo.Length/2];
        for (int i = 0; i < values.Length; i++)
        {
            double sample = ((double)stereo[i*2]+stereo[i*2+1])*.5;
            if (!double.IsFinite(sample)) throw new Failure("Invalid sample in audio");
            values[i] = sample;
        }
        return values;
    }

    static double Dot(ReadOnlySpan<double> x,ReadOnlySpan<double> y)
    {
        var a = MemoryMarshal.Cast<double,Vector<double>>(x);
        var b = MemoryMarshal.Cast<double,Vector<double>>(y);
        Vector<double> p = default, q = default, r = default, s = default;
        int i = 0;
        for (; i <= a.Length-4; i += 4)
        {
            p += a[i]*b[i];
            q += a[i+1]*b[i+1];
            r += a[i+2]*b[i+2];
            s += a[i+3]*b[i+3];
        }
        double total = Vector.Sum((p+q)+(r+s));
        for (i *= Vector<double>.Count; i < x.Length; i++) total += x[i]*y[i];
        return total;
    }

    /// Find the most energetic second in each third and measure its displacement in the decoded stereo signal.
    public static JsonObject Sync(ReadOnlySpan<float> pcm,ReadOnlySpan<float> decoded,CancellationToken cancel=default)
    {
        const int margin = 1024;
        int n = pcm.Length/2;
        Need(Math.Abs(n-decoded.Length/2) <= margin,"Unexpected AAC padding");
        var reference = Mono(pcm);
        var sound = Mono(decoded);
        var power = new double[n+1];
        for (int i = 0; i < n; i++) power[i+1] = power[i]+reference[i]*reference[i];
        int span = Math.Min(n,sound.Length)-2*margin;
        Need(span >= 3,"Insufficient audio for three sync windows");
        int[] cuts = [margin,margin+span/3,margin+2*span/3,margin+span];
        var windows = new JsonArray();
        int[] delays = new int[3];
        for (int j = 0; j < 3; j++)
        {
            int lo = cuts[j], hi = cuts[j+1], length = Math.Min(Sound.Rate,hi-lo), pos = lo;
            double energy = 0;
            for (int i = lo; i <= hi-length; i += Sound.Rate/10)
            {
                double value = power[i+length]-power[i];
                if (value > energy) (pos,energy) = (i,value);
            }
            Need(energy > 1e-10,$"No active PCM signal in samples {lo} to {hi}");
            var x = reference.AsSpan(pos,length);
            double best = double.NegativeInfinity;
            for (int delay = -margin; delay <= margin; delay++)
            {
                if ((delay&63) == 0) cancel.ThrowIfCancellationRequested();
                double correlation = Dot(x,sound.AsSpan(pos+delay,length));
                if (correlation > best) (delays[j],best) = (delay,correlation);
            }
            var y = sound.AsSpan(pos+delays[j],length);
            double ratio = best/Math.Max(1e-12,Math.Sqrt(Dot(x,x))*Math.Sqrt(Dot(y,y)));
            windows.Add(Data.Object(new { start_sample = pos,length,delay_samples = delays[j],correlation = ratio }));
        }
        return Data.Object(new
        {
            mix_samples_per_channel = n, decoded_samples_including_padding = sound.Length, sync_windows = windows,
            pcm_to_aac_delay_samples = delays
        });
    }

    internal static JsonObject Sync(MovieCheckInput input)
    {
        string path = Ratchet.Local(Files.Inside(input.Context.Out,"audio","mix.wav"));
        int count = checked(input.Count*Sound.Spf);
        var reference = Wave.ReadLayer(path,count,master:true);
        byte[] bytes = Encode.Invoke("ffmpeg",["-nostdin","-v","error","-xerror","-threads","1","-filter_threads","1",
            "-protocol_whitelist","file","-i",input.Path,"-map","0:a:0","-f","f32le","-"],input.Cancel);
        Need(bytes.Length % (sizeof(float)*2) == 0,"Incomplete stereo sample");
        return Sync(reference,MemoryMarshal.Cast<byte,float>(bytes),input.Cancel);
    }
}
