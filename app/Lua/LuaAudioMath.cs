using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

internal sealed partial class LuaAudio
{
    static int Count(int n)
    {
        Require(n is > 0 and <= MaxLength, "sound", "choose 1 to 2880000 samples");
        return n;
    }

    SoundClip Binary(string name, JsonNode? left, JsonNode? right)
    {
        var a = left.IsNumber() ? new SoundClip([left.Num()]) : Get(left);
        var b = right.IsNumber() ? new SoundClip([right.Num()]) : Get(right);
        int n = Math.Max(a.Length, b.Length), channels = Math.Max(a.Channels, b.Channels);
        Require((a.Length == n || a.Length == 1) && (b.Length == n || b.Length == 1),
            "sound", "use clips of equal length or a scalar");
        int stepA = a.Length == 1 ? 0 : a.Channels, stepB = b.Length == 1 ? 0 : b.Channels;
        var output = new double[checked(n * channels)];
        for (int i = 0; i < n; i++)
            for (int c = 0; c < channels; c++)
            {
                double x = a.Samples[stepA*i + (a.Channels-1)*c], y = b.Samples[stepB*i + (b.Channels-1)*c];
                output[i*channels+c] = name switch
                {
                    "+" => x+y, "-" => x-y, "*" => x*y, "/" => x/y, "^" => Math.Pow(x, y),
                    "maximum" => Math.Max(x, y), "minimum" => Math.Min(x, y),
                    _ => throw new Failure($"unknown clip operation {name}")
                };
            }
        return new(output, channels);
    }

    SoundClip Buffer(JsonNode?[] args)
    {
        string name = args[0].Str();
        JsonNode? Arg(int i) => i < args.Length ? args[i] : null;
        int I(int i, int fallback = 0) => Arg(i)?.Int() ?? fallback;
        double N(int i) => Arg(i).Num();
        Rng Stream(int i) => lua.Stream(Arg(i).Int());
        switch (name)
        {
            case "+": case "-": case "*": case "/": case "^": case "minimum": case "maximum":
                return Binary(name, args[1], args[2]);
            case "clock": return new(Sound.Clock(N(1)));
            case "linspace":
                int length = Count(I(3));
                double first = N(1), last = N(2), step = (last - first) / Math.Max(1, length-1);
                var line = new double[length];
                for (int i = 0; i < length; i++) line[i] = first + step*i;
                if (length > 1) line[^1] = last;
                return new(line);
            case "time":
                int count = args[1].IsNumber() ? Count(I(1)) : Get(args[1]).Length;
                var t = new double[count];
                for (int i = 0; i < count; i++) t[i] = (double)i / Sound.Rate;
                return new(t);
            case "air": return new(Sound.Air(Stream(1), Count(I(2)), N(3), N(4)));
            case "noise": return new(Stream(1).StandardNormal(Count(I(2))));
            case "shoe": return new(Footsteps.Shoe(Stream(1), args[2].Str(), Arg(3)?.Num()));
            case "effect": return Sound.Effect(args[1].Str(), N(2), Stream(3));
            case "raw":
                Require(session != null && designing, name, "load recordings from the sound design");
                return SoundClip.From(session.Raw(args[1].Str()));
            case "stem":
                var sources = layers ?? session?.Stems;
                Require(sources != null, name, "read a layer only during sound design or verification");
                Require(sources.TryGetValue(args[1].Str(), out var layer), name, "choose a layer in this film");
                return SoundClip.From(layer, 2);
            case "concat":
                var list = args.Skip(1).Select(Get).ToArray();
                Require(list.Length > 0 && list.All(piece => piece.Channels == list[0].Channels), name, "match the channel counts");
                Count(list.Sum(piece => piece.Length));
                return new(list.SelectMany(piece => piece.Samples).ToArray(), list[0].Channels);
            case "stereo":
                var left = Get(args[1]);
                var right = Get(args[2]);
                Require(left.Length == right.Length && left.Channels == 1 && right.Channels == 1, name, "match two mono clips");
                var stereo = new double[left.Length * 2];
                for (int i = 0; i < left.Length; i++)
                {
                    stereo[2*i] = left.Samples[i];
                    stereo[2*i+1] = right.Samples[i];
                }
                return new(stereo, 2);
        }
        var source = Get(args[1]);
        var x = source.Samples;
        int channels = source.Channels;
        switch (name)
        {
            case "channel":
                int c = I(2) - 1;
                Require(c >= 0 && c < channels, name, "use channel 1 or 2");
                var mono = new double[source.Length];
                for (int i = 0; i < mono.Length; i++) mono[i] = x[i*channels + c];
                return new(mono);
            case "slice": return source.Slice(I(2), I(3, source.Length));
            case "shift":
                int offset = I(2);
                var shifted = new double[x.Length];
                if (offset > -source.Length && offset < source.Length)
                    x.AsSpan(Math.Max(0, -offset)*channels, (source.Length-Math.Abs(offset))*channels)
                        .CopyTo(shifted.AsSpan(Math.Max(0, offset)*channels));
                return new(shifted, channels);
            case "shorten":
                Require(channels == 1, name, "use one mono recording");
                return SoundClip.From(Sound.Shorten(System.Array.ConvertAll(x, v => (float)v), I(2), I(3)));
            case "speech": return Sound.Speech(source);
            case "norm": return new(Sound.Norm(x, N(2)), channels);
            case "shelf": return new(Dsp.Shelf(x, N(2), N(3), channels), channels);
            case "filt":
                if (args[2] is JsonArray band)
                {
                    Require(band.Count == 2, name, "use a two-frequency band");
                    return new(Sound.Filt(x, band[0].Num(), band[1].Num(), channels), channels);
                }
                return Arg(3).IsString() ? new(Sound.Filt(x, N(2), args[3].Str(), channels), channels)
                    : new(Sound.Filt(x, N(2), N(3), channels), channels);
            case "peak":
                Charge(I(2));
                return new(Dsp.Maximum(x, I(2), channels), channels);
            case "gaussian":
                Charge(checked((long)(x.Length * N(2)*4)));
                return new(Dsp.Gaussian(x, N(2), channels), channels);
            case "resample": return new(Dsp.Resample(x, I(2), I(3), channels), channels);
            case "interp": return new(Dsp.Interp(x, args[2].Doubles(), args[3].Doubles()), channels);
        }
        double a = Arg(2)?.Num() ?? 0, b = Arg(3)?.Num() ?? 1;
        var output = new double[x.Length];
        for (int i = 0; i < x.Length; i++)
        {
            double v = x[i];
            output[i] = name switch
            {
                "abs" => Math.Abs(v), "sin" => Math.Sin(v), "cos" => Math.Cos(v),
                "exp" => Math.Exp(v), "tanh" => Math.Tanh(v), "sqrt" => Math.Sqrt(v),
                "clip" => Math.Clamp(v, a, b),
                "cumsum" => i < channels ? v : output[i-channels] + v,
                _ => throw new Failure($"unknown audio operation {name}")
            };
        }
        return new(output, channels);
    }

    JsonNode? Execute(JsonNode?[] args)
    {
        Charge();
        string op = args[0].Str();
        if (op is not ("std" or "rms" or "db" or "max" or "min" or "mean")) return Store(Buffer(args));
        var x = Get(args[1]).Samples;
        Charge(x.Length);
        return op switch
        {
            "std" => Dsp.Std(x),
            "rms" => Dsp.Rms(x),
            "db" => 20*Math.Log10(Math.Max(1e-7, Dsp.Rms(x))),
            "max" => x.Max(),
            "min" => x.Min(),
            _ => x.Average()
        };
    }
}
