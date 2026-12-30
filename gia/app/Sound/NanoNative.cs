using System.Runtime.InteropServices;

namespace Gia;

internal static unsafe partial class NanoNative
{
    const string Binding = "gia_transcribe";
    internal const int Cpu = 1, Vulkan = 3;
    internal const int CpuDevice = 0, GpuDevice = 1, IntegratedGpu = 2;
    internal const int WordTimestamps = 3, Verbatim = 1;
    static readonly Lock Gate = new();
    static nint library;
    static string? installed;

    [StructLayout(LayoutKind.Sequential)]
    internal struct ModelParams
    {
        internal ulong Size;
        internal int Backend;
        internal nint Device;
        internal byte NoMap, Metadata;
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct SessionParams
    {
        internal ulong Size;
        internal int Threads, KVType, Context;
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct RunParams
    {
        internal ulong Size;
        internal int Task, Timestamps, Pnc, Itn, Diarize;
        internal byte* Language;
        internal byte* Target;
        internal byte KeepTags;
        internal nint Family;
        internal int Drafts;
        internal nint Vocabulary;
        internal int VocabularySize;
        internal nint Prompt, Prefix;
        internal int Style;
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct Word
    {
        internal ulong Size;
        internal long Start, End;
        internal int Segment, FirstToken, Tokens;
        internal nint Text;
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct Device
    {
        internal ulong Size;
        internal nint Name, Description, Kind, Id;
        internal ulong Total, Free;
        internal int Type;
        internal nint Uuid;
    }

    [LibraryImport(Binding, EntryPoint = "transcribe_abi_struct_size")]
    private static partial nuint AbiSize(int type);
    [LibraryImport(Binding, EntryPoint = "transcribe_abi_struct_align")]
    private static partial nuint AbiAlign(int type);
    [LibraryImport(Binding, EntryPoint = "transcribe_version")]
    private static partial nint Version();
    [LibraryImport(Binding, EntryPoint = "transcribe_log_set")]
    private static partial void LogSet(delegate* unmanaged<int, nint, nint, void> callback, nint context);
    [LibraryImport(Binding, EntryPoint = "transcribe_status_string")]
    private static partial nint Status(int code);
    [LibraryImport(Binding, EntryPoint = "transcribe_init_backends", StringMarshalling = StringMarshalling.Utf8)]
    private static partial int Init(string path);
    [LibraryImport(Binding, EntryPoint = "transcribe_backend_available")]
    internal static partial byte Available(int backend);
    [LibraryImport(Binding, EntryPoint = "transcribe_model_load_params_init")]
    internal static partial void InitModel(out ModelParams options);
    [LibraryImport(Binding, EntryPoint = "transcribe_model_load_file", StringMarshalling = StringMarshalling.Utf8)]
    internal static partial int LoadModel(string path, in ModelParams options, out nint model);
    [LibraryImport(Binding, EntryPoint = "transcribe_model_backend")]
    internal static partial nint ModelBackend(nint model);
    [LibraryImport(Binding, EntryPoint = "transcribe_model_device")]
    internal static partial nint ModelDevice(nint model);
    [LibraryImport(Binding, EntryPoint = "transcribe_device_info_init")]
    internal static partial void InitDevice(out Device device);
    [LibraryImport(Binding, EntryPoint = "transcribe_device_get_info")]
    internal static partial int GetDevice(nint handle, ref Device device);
    [LibraryImport(Binding, EntryPoint = "transcribe_model_free")]
    internal static partial void FreeModel(nint model);
    [LibraryImport(Binding, EntryPoint = "transcribe_session_params_init")]
    internal static partial void InitSession(out SessionParams options);
    [LibraryImport(Binding, EntryPoint = "transcribe_session_init")]
    internal static partial int OpenSession(nint model, in SessionParams options, out nint session);
    [LibraryImport(Binding, EntryPoint = "transcribe_session_free")]
    internal static partial void FreeSession(nint session);
    [LibraryImport(Binding, EntryPoint = "transcribe_run_params_init")]
    internal static partial void InitRun(out RunParams options);
    [LibraryImport(Binding, EntryPoint = "transcribe_set_abort_callback")]
    internal static partial void OnAbort(nint session,delegate* unmanaged<nint,byte> callback,nint context);
    [LibraryImport(Binding, EntryPoint = "transcribe_run")]
    internal static partial int Run(nint session, float* samples, int count, in RunParams options);
    [LibraryImport(Binding, EntryPoint = "transcribe_full_text")]
    internal static partial nint FullText(nint session);
    [LibraryImport(Binding, EntryPoint = "transcribe_n_words")]
    internal static partial int WordCount(nint session);
    [LibraryImport(Binding, EntryPoint = "transcribe_word_init")]
    internal static partial void InitWord(out Word word);
    [LibraryImport(Binding, EntryPoint = "transcribe_get_word")]
    internal static partial int GetWord(nint session, int index, ref Word word);

    [UnmanagedCallersOnly]
    private static void Log(int level, nint message, nint context)
    {
        if (level is not (2 or 3)) return;
        try { Console.Error.Write(Text(message)); }
        catch (Exception) { }
    }

    internal static string Text(nint pointer) => Marshal.PtrToStringUTF8(pointer) ?? "";

    internal static void Check(int status, string job)
    {
        if (status != 0) throw new Failure($"Nano {job} failed ({status}): {Text(Status(status))}");
    }

    /// Verify the shipped transcribe.cpp interface before passing any struct to native code.
    internal static void Install(string path)
    {
        lock (Gate)
        {
            if (installed == path) return;
            if (installed != null) throw Failure.Missing("Nano has already loaded a different local runtime");
            if (library == 0)
            {
                var contract = Files.Load(Path.Combine(path, "contract.json")).Obj();
                if (contract.S("version") != "0.6.0" || contract.S("header_hash") != "bbf5386cbd965136")
                    throw Failure.Missing("Nano expects transcribe.cpp 0.6.0. Run gia bootstrap.");
                library = NativeLibrary.Load(Path.Combine(path, "libtranscribe.so"));
                NativeLibrary.SetDllImportResolver(typeof(NanoNative).Assembly, (name, _, _) => name == Binding ? library : 0);
            }
            static void Size(int id, int size)
            {
                if (AbiSize(id) != (nuint)size || AbiAlign(id) != 8)
                    throw Failure.Missing($"Nano expected a {size}-byte native struct with ID {id}. Run gia bootstrap.");
            }
            if (Text(Version()) != "0.6.0")
                throw Failure.Missing($"Nano requires transcribe.cpp 0.6.0, found {Text(Version())}");
            Size(0, sizeof(ModelParams));
            Size(1, sizeof(SessionParams));
            Size(2, sizeof(RunParams));
            Size(7, sizeof(Word));
            Size(13, sizeof(Device));
            LogSet(&Log, 0);
            Check(Init(path), "backend initialization");
            installed = path;
        }
    }
}
