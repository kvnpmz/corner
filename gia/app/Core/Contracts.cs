using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Identify the fixed production rules separately from the files an author edits.
public static partial class Contracts
{
    const string HistoricalDefinition = "095164f7a05c08fef6e74f2d0fc1f2685e9e0729db4ccd5807515145431a1c86";
    const string HistoricalTemplates = "1e2026cd05cde61ca94e4d3d575648042e1874d05845a9f633d4edf38e1d6e82";
    public static string[] Reviews =>
        ["delivery-encode","direction-verify","direction-candidate","production-gates","production-models","production-screen"];

    // This floor cannot shrink when an implementation is omitted from the registry.
    internal static string[] ReleaseChecks =>
        ["video-normal","video-deep","engine-check",..Reviews.Select(s=>"review-"+s)];

    /// Historical records identify the original templates. GIA has no files to install into an episode.
    public static JsonObject Identity(int episode,bool historical=false)
    {
        if (episode <= 0) throw Failure.Usage("Choose a positive film number");
        var definition = new
        {
            schema = 1, contract = "gia-directed-v1", scene = 1, renderer = "render_cut", slot = "films/{episode}",
            entries = System.Array.Empty<string>(), reviews = Reviews, style = "style-1"
        };
        return Data.Object(new
        {
            schema = 1, episode, contract = historical ? "directed-v1" : definition.contract, style = definition.style,
            definition_sha256 = historical ? HistoricalDefinition : Kept.Digest(definition),
            templates_sha256 = historical ? HistoricalTemplates : Files.Digest("[]")
        });
    }

    [GeneratedRegex(@"^# Part ([1-9][0-9]*)\b",RegexOptions.CultureInvariant)]
    private static partial Regex Card();

    public static int Heading(string card)
    {
        var m = Card().Match(File.ReadLines(card).FirstOrDefault() ?? "");
        return int.TryParse(m.Groups[1].Value,out int number) ? number : throw Failure.Refuse("Use a film card headed # Part N");
    }
}
