using System.Text.Json.Nodes;

namespace Gia;

/// Select exact dependencies from the released performance. Updating the approved edition is a deliberate source change.
public static class ProductionLibrary
{
    public const string Edition="pencil-me-in-66";
    public const string Source="films/66/out/direction.json";
    public const string Digest="eea550c7eda5825d8db49bb08e46d370748394862cc3b0d547f46fbe5cbdbff2";
    static readonly Dictionary<string,string> Compatibility=new(StringComparer.Ordinal)
    {
        ["app/Ensemble/Cast.cs"]="0829d278c0330a7ca63ff79312f1749fc494d07c6d75677565720cbc1e24a290",
        ["app/Ensemble/Figure.cs"]="b30dfd7d03066a2fde4eb19b34c2246c991d5e4f6f653da88d9f1021692350b4",
        ["app/Ensemble/FigureMaps.cs"]="9c44b5cacc17c65e59a5f2c212cc7c089c96a79b830fb2e429aea59e112bfbd0",
        ["app/Ensemble/Gus.cs"]="d5b6b33a0b1107d958dca743a0a558a1795b6b09aa4cf95ca812741fdae41ed6"
    };

    public static string? Group(string name) => name.Split('/') switch
    {
        ["app","Ensemble",_] => "ensemble",
        ["app","Scene","Camera.cs"] => "camera",
        ["house",var module] when !module.StartsWith("batch-") => "house",
        ["shaders",_] => "shaders",
        ["library","cast_sh2",..] or ["library","cast","renzo.npz"] => "historical",
        ["library",var kind,..] => kind,
        _ => null
    };

    public static Dictionary<string,string> EditionFiles(string home)
    {
        var source=Files.Inside(home,Source);
        if (!Files.Regular(source) || Files.Sha(source)!=Digest) throw Failure.Refuse($"Restore {Source} at SHA-256 {Digest}.");
        var files=Files.Load(source).Obj().O("inputs").Where(k=>Group(k.Key) is not (null or "historical" or "vo"))
            .ToDictionary(k=>k.Key,k=>Compatibility.GetValueOrDefault(k.Key,k.Value.Str()),StringComparer.Ordinal);
        files.Add("library/cast/marv.npz",BatchReference.Marv);
        return files;
    }

    public static void Check(string home,IReadOnlyDictionary<string,string> expected)
    {
        foreach (var (name,hash) in expected)
        {
            string file=Files.Inside(home,name);
            if (!Files.Regular(file) || Files.Sha(file)!=hash)
                throw Failure.Refuse($"Restore {Edition} dependency {name} at SHA-256 {hash}. Keep experiments outside the active library.");
        }
        foreach (string path in RenderCut.Tree(Files.Inside(home,"library/cast")))
        {
            string name=Path.GetRelativePath(home,path);
            if (!expected.ContainsKey(name)) throw Failure.Refuse($"Unapproved cast file {name}. Keep experimental and historical replacements separate.");
        }
    }

    public static void Frozen(Context ctx,int n)
    {
        var path=ReleaseFiles.Work(ctx,n,"batch-reference.json");
        if (!Files.Regular(path)) return;
        var pins=Files.Load(path).Obj();
        if (pins.ContainsKey(Source) && !JsonNode.DeepEquals(pins,BatchReference.Pin(ctx.Home)))
            throw Failure.Refuse("This film's pinned production library changed. Restore its edition before continuing.");
    }
}
