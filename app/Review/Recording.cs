using System.Buffers.Binary;
using System.Diagnostics;
using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;
using IO = System.IO.Path;

namespace Gia;

public enum Provenance { Studio, Reference, Unknown }

/// Decode exactly the window being discussed and fingerprint its samples independently of its filename.
public sealed partial class Recording
{
    public const int Rate = 24000, Longest = 180;
    public string Source { get; }
    public string Path { get; }
    public string Sha256 { get; }
    public string FileSha { get; }
    public double Start { get; }
    public double? End { get; }
    public byte[] Pcm { get; }
    readonly int sampleRate;
    public double Seconds => Pcm.Length/(2d*sampleRate);

    [GeneratedRegex(@"^(.+)@(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)$")]
    private static partial Regex Window();

    public static Provenance Origin(Context ctx,string path)
    {
        path = IO.GetFullPath(path);
        string[] parts = path.Split(IO.DirectorySeparatorChar);
        if (parts.SkipLast(1).Any(name => name.Contains("reference",StringComparison.OrdinalIgnoreCase) ||
            name.ToLowerInvariant() is "ref" or "refs" or "downloads")) return Provenance.Reference;
        string stem = IO.GetFileNameWithoutExtension(path).ToLowerInvariant();
        if (stem.Contains("reference") || Regex.Split(stem,@"[\W_]+").Contains("ref")) return Provenance.Unknown;
        static string[] Under(string root,string name)
        {
            string rel = IO.GetRelativePath(root,name);
            return rel == ".." || rel.StartsWith("../",StringComparison.Ordinal) ? [] : rel.Split(IO.DirectorySeparatorChar);
        }
        static bool Prior(string s) => Regex.IsMatch(s,@"^part[1-9][0-9]*$");
        static bool Film(string[] entry) => entry is ["masters",..] or ["library","vo",..] or ["films",_,"out",..];
        if (Film(Under(ctx.Root,path)) || Film(Under(ctx.Home,path))) return Provenance.Studio;
        string old = ctx.Settings.Text("paths.corner");
        if (old.Length > 0)
        {
            var relative = Under(old,path);
            if (relative is ["films",..] or ["library","vo",..] ||
                relative is ["episodes",var slot,not "media",..] && Prior(slot)) return Provenance.Studio;
            var archive = ctx.Settings.Text("paths.archive",IO.Combine(IO.GetDirectoryName(old)!,"archive","corner"));
            var archived = Under(archive,path);
            if (archived is [var part,not "media",..] && Prior(part)) return Provenance.Studio;
        }
        return Provenance.Unknown;
    }

    public Recording(string source,string[]? bases = null,double room = 0) : this(source,bases,room,Rate) {}

    Recording(string source,string[]? bases,double room,int rate)
    {
        sampleRate = rate;
        Source = source;
        var window = Window().Match(source);
        string name = window.Success ? window.Groups[1].Value : source;
        Start = window.Success ? double.Parse(window.Groups[2].Value,CultureInfo.InvariantCulture) : 0;
        End = window.Success ? double.Parse(window.Groups[3].Value,CultureInfo.InvariantCulture) : null;
        if (!double.IsFinite(Start) || End != null && (!double.IsFinite(End.Value) || End <= Start))
            throw Failure.Usage($"{source} needs @START:END in seconds");
        if (name.StartsWith("~/",StringComparison.Ordinal)) name = IO.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),name[2..]);
        Path = (bases ?? [Directory.GetCurrentDirectory()]).Select(root => IO.Combine(root,name)).Where(Files.Regular)
            .Select(IO.GetFullPath).FirstOrDefault() ?? throw Failure.Usage($"no file {name}");
        FileSha = Files.Sha(Path);
        double lead = Math.Min(Start,room),start = Start-lead,end = Math.Min(End ?? Longest+1,Start+Longest+1)+room;
        string trim = FormattableString.Invariant($"atrim=start={start:R}:end={end:R},asetpts=PTS-STARTPTS");
        if (lead > .01) trim += FormattableString.Invariant($",afade=t=in:d={Math.Min(.1,lead):F3}");
        if (room > 0) trim += FormattableString.Invariant($",afade=t=out:st={end-start-.1:F3}:d=0.1");
        Pcm = Decode(Path,1,rate,trim);
        if (Seconds < .1) throw Failure.Usage($"no usable audio in {source}");
        if (Seconds > Longest) throw Failure.Usage($"{source} is longer than {Longest} s, add @START:END in seconds");
        Sha256 = Directed.Digest(Pcm);
        Unchanged();
    }

    /// Decode the bounded excerpt once at the local listener's input rate.
    internal static (Recording Clip,float[] Mono) Local(string source,string[] bases)
    {
        var clip=new Recording(source,bases,0,Sound.Rate);
        var mono=new float[clip.Pcm.Length/2];
        for (int i=0;i<mono.Length;i++)
            mono[i]=BinaryPrimitives.ReadInt16LittleEndian(clip.Pcm.AsSpan(2*i,2))/32768f;
        return (clip,mono);
    }

    internal void Unchanged()
    {
        if (!Files.Regular(Path) || Files.Sha(Path) != FileSha)
            throw Failure.Refuse("A recording changed while it was being listened to. Try again.");
    }

    internal static byte[] Decode(string path,int channels,int rate,string? trim=null)
    {
        string[] options = trim == null ? [] : ["-af",trim];
        var info = ProcessTool.Info("ffmpeg",["-v","error","-nostdin","-threads","1","-filter_threads","1",
            "-protocol_whitelist","file,pipe","-i",path,"-map","0:a:0","-ac",channels.ToString(),..options,
            "-ar",rate.ToString(),"-t","183","-f","s16le","-"]);
        using var proc = Process.Start(info) ?? throw Failure.Missing("Cannot start ffmpeg.");
        proc.StandardInput.Close();
        using var pcm = new MemoryStream();
        using var stop = new CancellationTokenSource(TimeSpan.FromSeconds(120));
        var read = proc.StandardOutput.BaseStream.CopyToAsync(pcm,stop.Token);
        var error = proc.StandardError.ReadToEndAsync(stop.Token);
        try
        {
            Task.WhenAll(read,error,proc.WaitForExitAsync(stop.Token)).GetAwaiter().GetResult();
            if (proc.ExitCode != 0)
            {
                string message = error.Result.Trim().Split('\n')[0];
                throw Failure.Usage($"no usable audio in {IO.GetFileName(path)}"+
                    (message.Length == 0 ? "" : $" ({message[..Math.Min(120,message.Length)]})"));
            }
            return pcm.ToArray();
        }
        catch (OperationCanceledException) { throw Failure.Missing("Audio decoding took too long."); }
        finally { if (!proc.HasExited) { proc.Kill(true); proc.WaitForExit(); } }
    }

    public byte[] Wav() => Wav(Pcm,1,sampleRate);

    internal static byte[] Wav(ReadOnlySpan<byte> pcm,int channels,int rate)
    {
        using var result = new MemoryStream(pcm.Length+44);
        using var writer = new BinaryWriter(result,Encoding.ASCII,true);
        writer.Write("RIFF"u8);
        writer.Write(36+pcm.Length);
        writer.Write("WAVEfmt "u8);
        writer.Write(16);
        writer.Write((short)1);
        writer.Write((short)channels);
        writer.Write(rate);
        writer.Write(rate*channels*2);
        writer.Write((short)(channels*2));
        writer.Write((short)16);
        writer.Write("data"u8);
        writer.Write(pcm.Length);
        writer.Write(pcm);
        return result.ToArray();
    }
}
