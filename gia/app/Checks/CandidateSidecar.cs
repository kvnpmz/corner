using System.Text;

namespace Gia;

/// The production record is a single sha256sum line relative to the project.
internal static class CandidateSidecar
{
    public static string Name(int n) => $"films/{n}/out/candidate.mp4";
    public static byte[] Format(int n,string digest) => Encoding.UTF8.GetBytes($"{digest}  {Name(n)}\n");

    // Read raw bytes so a BOM, CR, trailing spaces or a second line cannot disappear.
    public static string? Parse(int n,byte[] bytes) => ParseLine(n,bytes,false);
    public static string? Read(int n,string path) => Parse(n,File.ReadAllBytes(path));
    public static string? ReviewDigest(int n,string path) => ParseLine(n,File.ReadAllBytes(path),true);

    static string? ParseLine(int n,byte[] bytes,bool legacyReview)
    {
        string line=Encoding.UTF8.GetString(bytes);
        if (line.EndsWith('\n')) line=line[..^1];
        if (line.Length<64) return null;
        string digest=line[..64],tail=line[64..];
        if (tail=="  "+Name(n) && digest.All(char.IsAsciiHexDigitLower)) return digest;
        if (legacyReview && tail is "" or "  candidate.mp4" && Recovery.Sha(digest))
            return digest.ToLowerInvariant();
        return null;
    }
}
