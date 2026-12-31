using System.Runtime.InteropServices;
using System.Security.Cryptography;

namespace Gia;

public static partial class Sound
{
    static readonly Lazy<string> Decoder = new(() =>
    {
        var version = ProcessTool.Run("ffmpeg",["-version"]).Require("ffmpeg");
        return Files.Digest("f32le 48000 mono\n" + version);
    });

    /// Reuse a verified mono decode while always checking the source recording itself.
    static float[] DecodeTake(string path, string digest)
    {
        if (!path.Contains("/library/vo/cache/",StringComparison.Ordinal) ||
            Environment.GetEnvironmentVariable("GIA_FRESH_AUDIO") == "1") return Raw(path);
        string? local = null;
        var identity = Files.Digest(Decoder.Value + digest);
        try
        {
            local = Files.Inside(Program.Home,".build","cache","speech",identity[..2],identity);
            if (File.Exists(local))
            {
                var data = File.ReadAllBytes(local);
                if (DecodeRetention.Valid(data,identity))
                    return MemoryMarshal.Cast<byte,float>(data.AsSpan(32,data.Length-64)).ToArray();
            }
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { }
        var raw = Raw(path);
        Data.Require(Files.Sha(path) == digest,path,"recording changed during decoding");
        if (local == null || raw.Length > Rate*60) return raw;
        try
        {
            var data = new byte[64 + 4*raw.Length];
            Convert.FromHexString(identity).CopyTo(data,0);
            MemoryMarshal.AsBytes(raw.AsSpan()).CopyTo(data.AsSpan(32));
            SHA256.HashData(data.AsSpan(0,data.Length-32),data.AsSpan(data.Length-32));
            var home=new Context(Program.Home,["storage"]);
            using var writer=Locks.TryLock(home,"speech-cache",Environment.ProcessId.ToString(),out _);
            if (writer==null || File.Exists(local) || DecodeRetention.MakeRoom(home,Decoder.Value,4096L*((data.Length+4095)/4096))<0) return raw;
            Directory.CreateDirectory(Path.GetDirectoryName(local)!);
            string temp = local + "." + Guid.NewGuid().ToString("N");
            try
            {
                File.WriteAllBytes(temp,data);
                File.Move(temp,local,true);
            }
            finally { File.Delete(temp); }
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { }
        return raw;
    }
}
