using System.Text.Json.Nodes;

namespace Gia;

public static partial class Repository
{
    internal static bool PrivateEdits(Context ctx) => ctx.Settings.Text("repository.edits")=="private" || Top(ctx)!=ctx.Root;

    internal static bool SourceFile(string name) => !name.StartsWith("out/",StringComparison.Ordinal) &&
        !name.StartsWith("media/",StringComparison.Ordinal) && Path.GetExtension(name) is ".lua" or ".glsl" or ".md";

    internal static string KeepManifest(Context ctx,JsonObject manifest,bool capture)
    {
        string text=Contracts.Encode(manifest),hash=Files.Digest(text);
        string path=Files.Inside(ctx.Out,"checks","direction-inputs",hash);
        if (capture && !Path.Exists(path)) Files.Write(path,text,false);
        Insist(Files.Regular(path) && Files.Sha(path)==hash,"missing or damaged local manifest "+hash);
        return hash;
    }

    /// Bind every private edit file to a verified recovery copy and keep only the manifest digest in Git.
    static string Edit(Context ctx,int n,bool capture)
    {
        string folder=Files.Inside(ctx.Out,"checks","direction-inputs");
        var kept=new JsonObject();
        foreach (var name in Generated.Concat(Records).Order(StringComparer.Ordinal))
        {
            string path=Files.Inside(ctx.Film,name);
            if (!Path.Exists(path)) continue;
            Insist(Files.Singular(path),"invalid private edit file "+name);
            string sha=Files.Sha(path);
            if (capture) Inputs.Store(folder,name,path,sha);
            string copy=Files.Inside(folder,sha);
            Insist(Files.Regular(copy) && Files.Sha(copy)==sha,"missing or damaged rebuild copy "+name);
            kept[name]=sha;
        }
        foreach (string name in new[]{"contract.json","installation.json","candidate.srt","direction.json","prepared.json"})
            Insist(kept.ContainsKey("out/"+name),"missing private edit file "+name);
        return KeepManifest(ctx,Data.Object(new {episode=n,files=kept}),capture);
    }

    static string Recorded(Context ctx,int n,string source) =>
        Git(ctx,"log","-1","--format=%s",$"--grep=^Record Part {n} conform ",source,"--");

    static string RecordPrivateEdit(Context ctx,int n)
    {
        string subject=$"Record Part {n} conform "+Edit(ctx,n,true);
        bool fresh=Recorded(ctx,n,"HEAD")!=subject;
        if (fresh) Git(ctx,"commit","--only","--allow-empty","-qm",subject);
        return $"PASS conform {(fresh ? 1 : 0)} changes at {Git(ctx,"rev-parse","HEAD")}";
    }

    static void CheckPrivateEdit(Context ctx,int n,string source,string? approved)
    {
        string digest=Edit(ctx,n,false);
        if (Recorded(ctx,n,source)!=$"Record Part {n} conform "+digest)
            Settled([$"films/{n}/out/direction.json"],n,approved);
    }
}
