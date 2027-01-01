using System.Text;

namespace Gia;

/// The production record is a single sha256sum line relative to the project.
internal static class CandidateSidecar
{
    static string Movie(int n,string sidecar) => $"films/{n}/out/"+ReleaseFiles.ReviewName(Path.GetDirectoryName(sidecar)!,n);
    public static byte[] Format(string movie,string digest) => Encoding.UTF8.GetBytes($"{digest}  {movie}\n");

    // Read raw bytes so a BOM, CR, trailing spaces or a second line cannot disappear.
    public static string? Parse(string movie,byte[] bytes) => ParseLine(movie,bytes,false);
    public static string? Read(int n,string path) => Parse(Movie(n,path),File.ReadAllBytes(path));
    public static string? ReviewDigest(int n,string path) => ParseLine(Movie(n,path),File.ReadAllBytes(path),true);

    static string? ParseLine(string movie,byte[] bytes,bool legacyReview)
    {
        string line=Encoding.UTF8.GetString(bytes);
        if (line.EndsWith('\n')) line=line[..^1];
        if (line.Length<64) return null;
        string digest=line[..64],tail=line[64..];
        if (tail=="  "+movie && digest.All(char.IsAsciiHexDigitLower)) return digest;
        if (legacyReview && tail is "" or "  candidate.mp4" && Recovery.Sha(digest))
            return digest.ToLowerInvariant();
        return null;
    }
}
