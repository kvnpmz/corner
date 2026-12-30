using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Contracts
{
    public const string Current = "gia-directed-v1";

    private static void Insist(bool ok, string reason)
    {
        if (!ok) throw Failure.Refuse(reason);
    }

    internal static string Slot(Context ctx, int n)
    {
        if (n < 1) throw Failure.Usage("Give a positive film number");
        return ctx.PathTo("films",n.ToString());
    }

    internal static string PathFor(Context ctx, int n, params string[] parts) => Files.Inside(Slot(ctx,n),parts);
    public static string Installation(Context ctx, int n) => PathFor(ctx,n,"out","installation.json");
    public static string Contract(Context ctx, int n) => PathFor(ctx,n,"out","contract.json");
    public static string Pending(Context ctx, int n) => PathFor(ctx,n,"out","fork.json");

    internal static byte[] Read(string path)
    {
        Insist(Files.Singular(path),$"{path} is missing or is not a plain file");
        return File.ReadAllBytes(path);
    }

    internal static string Text(string path)
    {
        try { return new UTF8Encoding(false,true).GetString(Read(path)); }
        catch (DecoderFallbackException) { throw Failure.Refuse($"Use UTF-8 for {path}"); }
    }

    internal static void Write(Context ctx, string path, string text, bool replace = false)
    {
        path = Files.Inside(ctx.Root,path);
        var parent = Path.GetDirectoryName(path)!;
        var dirs = new Stack<string>();
        for (string here = parent; !Directory.Exists(here); here = Path.GetDirectoryName(here)!)
            dirs.Push(here);
        while (dirs.TryPop(out var folder))
        {
            Directory.CreateDirectory(folder);
            Files.Own(folder,Path.GetDirectoryName(folder)!);
        }
        Insist(!Path.Exists(path) || replace && Files.Singular(path),$"conflict {path}");
        Files.Write(path,text,replace);
        Files.Own(path,parent);
    }

    /// Refuse to act halfway through a workspace conversion.
    public static void Between(Context ctx)
    {
        string marker = ctx.PathTo("archive","lock-in","INCOMPLETE");
        Insist(!Path.Exists(marker),"Migration incomplete, finish or undo it before claiming a film");
    }

    /// Keep a cut frozen from its first release evidence onwards.
    public static void Guard(Context ctx, int n)
    {
        Between(ctx);
        var path = PathFor(ctx,n,"out");
        string hint = $"gia release {n} --status";
        if (Path.Exists(ctx.PathTo("masters",$"part{n}.mp4")) || Path.Exists(Files.Inside(path,"release","finished.json")))
            throw Failure.Refuse($"Part {n} is already released",hint);
        if (ReleaseFiles.Last(ctx,n) is { } last && last.S("step") is not ("withdrawn" or "verified"))
            throw Failure.Refuse($"Part {n} has an unfinished release",hint);
        foreach (var name in new[] { "checks/release/state.json","checks/release/approval.json","release/approval.json" })
            if (Path.Exists(Files.Inside(path,name)))
                throw Failure.Refuse($"Release already started for Part {n}, so its movie and sources stay as they are",hint);
    }

    internal static Dictionary<string, JsonObject> Records(int n) => new()
    {
        ["out/contract.json"] = Identity(n),
        ["out/installation.json"] = Data.Object(new
        {
            episode=n, contract=Current, schema=1, force=true, deep=true,
            reviews=Reviews.Select(name => new { name,required=true }).ToArray()
        })
    };

    internal static string Encode(JsonObject data) => data.ToJsonString(Files.Pretty)+"\n";

    internal static bool Matches(string path, JsonObject expected)
    {
        try
        {
            var value = JsonNode.Parse(Read(path),documentOptions:new JsonDocumentOptions { AllowDuplicateProperties=false });
            if (value is not JsonObject fields || !JsonNode.DeepEquals(fields,expected)) return false;
            return expected.All(pair => !pair.Value.IsInt() || fields[pair.Key].IsInt());
        }
        catch (JsonException) { return false; }
    }

    internal static void Unlinked(string folder)
    {
        var todo = new Stack<string>();
        todo.Push(folder);
        while (todo.TryPop(out var path))
        {
            foreach (var item in Directory.EnumerateFileSystemEntries(path))
            {
                Insist(new FileInfo(item).LinkTarget == null,$"{item} is a link, put the real file there");
                if (Directory.Exists(item)) todo.Push(item);
            }
        }
    }

    internal static void CheckCard(Context ctx, int n)
    {
        var card = PathFor(ctx,n,"card.md");
        Insist(Files.Singular(card) && Heading(card) == n,$"Part {n} and its film card disagree");
    }

    internal static string[] Missing(Context ctx, int n)
    {
        var missing = new List<string>();
        foreach (var (name,expected) in Records(n))
        {
            string path = PathFor(ctx,n,name);
            if (!Path.Exists(path)) missing.Add(name);
            else Insist(Matches(path,expected),name == "out/contract.json"
                ? $"Part {n} has an unsupported, stale or downgraded production contract"
                : $"Part {n} needs the forced checks and six required reviews in {name}");
        }
        return missing.ToArray();
    }

    /// Inspect only this film's generated contract, its required reviews and the authored card.
    public static void Validate(Context ctx, int n) => Validate(ctx,n,false);

    internal static void Validate(Context ctx, int n, bool completing)
    {
        Between(ctx);
        Insist(completing || !Path.Exists(Pending(ctx,n)),$"Part {n} has an interrupted installation, run gia fork {n}");
        var missing = Missing(ctx,n);
        if (missing.Length > 0) throw Failure.Refuse($"Part {n} is missing {string.Join(", ",missing)}", $"gia fork {n}");
        CheckCard(ctx,n);
        Unlinked(Slot(ctx,n));
    }

    public static bool Installed(Context ctx, int n)
    {
        try { Validate(ctx,n); return true; }
        catch (Exception error) when (error is Failure or IOException or UnauthorizedAccessException) { return false; }
    }

    /// Install missing production records after a conversion, without replacing any existing file.
    public static void Provision(Context ctx, int n)
    {
        Guard(ctx,n);
        CheckCard(ctx,n);
        Unlinked(Slot(ctx,n));
        Insist(!Path.Exists(Pending(ctx,n)),$"Part {n} has an interrupted installation, run gia fork {n}");
        var records = Records(n);
        foreach (var name in Missing(ctx,n)) Write(ctx,PathFor(ctx,n,name),Encode(records[name]));
        Validate(ctx,n);
    }
}
