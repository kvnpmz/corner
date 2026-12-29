using static Gia.NanoNative;

namespace Gia;

/// Listen once for both the text and the word times on the configured device.
public sealed partial class Nano : IListener
{
    public const string ModelFile = "cohere-transcribe-2.0-nano-Q8_0.gguf";
    readonly Lock gate = new();
    nint model, session;
    public string Backend { get; }
    public string DeviceName { get; }
    public string Identity { get; }

    public Nano(Context ctx, int threads = 0)
    {
        Backend = ctx.Settings.Text("listener.backend", "vulkan");
        int backend = Backend switch
        {
            "vulkan" => Vulkan, "cpu" => Cpu,
            _ => throw Failure.Usage("Choose vulkan or cpu explicitly in listener.backend")
        };
        if (threads < 0) throw Failure.Usage("Nano threads cannot be negative");
        string folder = Files.Inside(ctx.Home, ".deps", "nano");
        string native = Files.Inside(folder, "work", "site", "transcribe_cpp_native", "_native");
        string file = Files.Inside(folder, "models", "nano", ModelFile);
        if (!File.Exists(file) || !File.Exists(Path.Combine(native, "libtranscribe.so")))
            throw Failure.Missing("The local Nano model or runtime is missing. Run gia bootstrap.");
        try { Install(native); }
        catch (Exception e) when (e is IOException or DllNotFoundException or BadImageFormatException or EntryPointNotFoundException)
        {
            throw Failure.Missing($"Could not load the local Nano runtime. Run gia bootstrap. {e.Message}");
        }
        if (Available(backend) == 0) throw Failure.Missing($"Nano cannot use {Backend} on this machine");
        try
        {
            InitModel(out var options);
            options.Backend = backend;
            Check(LoadModel(file, options, out model), $"loading {ModelFile} on {Backend}");
            if (model == 0) throw Failure.Missing("Nano returned an empty model");
            InitDevice(out var device);
            Check(GetDevice(ModelDevice(model), ref device), "reading device details");
            string kind = Text(device.Kind);
            string actual = Text(ModelBackend(model));
            DeviceName = Text(device.Description);
            if (!kind.Equals(Backend, StringComparison.OrdinalIgnoreCase)
                || (Backend == "vulkan" ? device.Type is not (GpuDevice or IntegratedGpu) : device.Type != CpuDevice))
                throw Failure.Missing($"Nano requested {Backend} but selected {kind} {actual}, {DeviceName}, device type {device.Type}");
            InitSession(out var settings);
            settings.Threads = threads;
            Check(OpenSession(model, settings, out session), "opening session");
            if (session == 0) throw Failure.Missing("Nano returned an empty session");
            var libraries = Directory.EnumerateFiles(native, "lib*.so").Order(StringComparer.Ordinal)
                                     .Select(path => Path.GetFileName(path) + "=" + Files.Sha(path));
            string runtime = Files.Digest(string.Join("\n", libraries));
            Identity = $"nano:0.6.0:en:word:verbatim:{Backend}:{Files.Sha(file)}:{runtime}";
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    public unsafe Transcript Hear(float[] mono48000)
    {
        lock (gate)
        {
            ObjectDisposedException.ThrowIf(session == 0, this);
            if (mono48000.Length == 0) throw new Failure("Nano needs a recording");
            float[] samples = Resample(mono48000);
            InitRun(out var run);
            run.Timestamps = WordTimestamps;
            run.Style = Verbatim;
            run.Drafts = -1;
            fixed (byte* language = "en\0"u8)
            fixed (float* pcm = samples)
            {
                run.Language = language;
                Check(Run(session, pcm, samples.Length, run), "listening");
            }
            string text = Text(FullText(session)).Trim();
            var words = new HeardWord[WordCount(session)];
            for (int i = 0; i < words.Length; i++)
            {
                InitWord(out var word);
                Check(GetWord(session, i, ref word), $"reading word {i + 1}");
                words[i] = new(Text(word.Text), word.Start / 1000.0, word.End / 1000.0);
            }
            return new(text, words);
        }
    }

    public void Dispose()
    {
        lock (gate)
        {
            if (session != 0) FreeSession(session);
            session = 0;
            if (model != 0) FreeModel(model);
            model = 0;
        }
    }
}
