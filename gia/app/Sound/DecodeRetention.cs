using System.Security.Cryptography;

namespace Gia;

/// A speech cache entry is disposable only when the decoder, source recording and payload can all be identified.
public static class DecodeRetention
{
    public static bool Valid(byte[] data,string identity) =>
        data.Length>64 && data.Length%4==0 &&
        data.AsSpan(0,32).SequenceEqual(Convert.FromHexString(identity)) &&
        SHA256.HashData(data.AsSpan(0,data.Length-32)).AsSpan().SequenceEqual(data.AsSpan(data.Length-32));

    public static long MakeRoom(Context ctx,string decoder,long incoming)
    {
        var disk=new Storage(ctx);
        string root=ctx.PathTo(".build/cache/speech");
        long limit=disk.Policy("speech_mib",512)*Storage.MiB;
        long need=disk.Measure(root).allocated+incoming-limit;
        if (need<=0) return 0;
        if (incoming>limit || disk.Policy("auto_trim",0)!=1 || !Files.SameDevice(ctx.Root,root)) return -1;
        string library=ctx.PathTo("library/vo/cache");
        if (!Directory.Exists(library)) return -1;
        var sources=Directory.EnumerateFiles(library,"*.wav").Where(Files.Regular)
            .Select(p=>Files.Digest(decoder+Files.Sha(p))).ToHashSet(StringComparer.Ordinal);
        int days=disk.Policy("retain_days",30);
        long removed=0;
        foreach (var file in sources.Select(id=>new FileInfo(Files.Inside(root,id[..2],id)))
            .Where(f=>f.Exists).OrderBy(f=>f.LastWriteTimeUtc).ThenBy(f=>f.Name,StringComparer.Ordinal))
        {
            string path=file.FullName;
            if ((DateTime.UtcNow-file.LastWriteTimeUtc).TotalDays<days || file.Length>64+4*Sound.Rate*60 ||
                !Files.Singular(path) || !Files.SameDevice(path,root) || !Valid(File.ReadAllBytes(path),file.Name) ||
                Files.OpenElsewhere(path)) continue;
            long bytes=Files.Space(path)?.allocated ?? 0;
            File.Delete(path);
            removed+=bytes;
            if (removed>=need) return removed;
        }
        return -1;
    }
}
