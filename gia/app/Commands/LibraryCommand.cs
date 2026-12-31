using System.Text.Json.Nodes;

namespace Gia;

public static class LibraryCommand
{
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse();
        args.Require(0,1);
        bool approved=args.Count==0;
        int n=approved ? 66 : ctx.Select(args[0]);
        string root=approved ? ctx.Home : ctx.Root;
        string source=Files.Inside(root,$"films/{n}/out/direction.json");
        if (!Files.Regular(source)) throw Failure.Missing($"No pinned direction for Part {n}. Restore its original records.");
        var receipt=Files.Load(source).Obj();
        var files=approved ? ProductionLibrary.EditionFiles(root) :
            receipt.O("inputs").Where(k=>ProductionLibrary.Group(k.Key)!=null).ToDictionary(k=>k.Key,k=>k.Value.Str());
        if (approved)
            foreach (var (name,sha) in BatchReference.Pin(root))
                if (ProductionLibrary.Group(name)!=null) files[name]=sha.Str();
        var edition=approved ? ProductionLibrary.Edition : "part-"+n;
        var entries=files.OrderBy(k=>k.Key,StringComparer.Ordinal).Select(k=>
        {
            string id=k.Key,sha256=k.Value;
            string kind=ProductionLibrary.Group(id)!;
            bool adapter=approved && kind=="ensemble" && receipt.O("inputs").S(id)!=sha256;
            string storage=id=="library/cast/marv.npz" && approved ? "BatchReference, f2707b48" : adapter ? "git f2707b48" : receipt.O("recovery").O(id).S("storage","recording");
            string? copy=storage=="input-store" && sha256.Length==64 && sha256.All(char.IsAsciiHexDigit)
                ? Files.Inside(root,$"films/{n}/out/checks/direction-inputs",sha256) : null;
            string? verifiedCopy=copy!=null && Files.Regular(copy) && Files.Sha(copy)==sha256 ? copy : null;
            return new {id,kind,version=edition,sha256,storage,verifiedCopy};
        }).ToArray();
        var result=new Result().Note(approved ? BatchReference.Cast : $"Part {n} • recorded dependencies only, no substitution");
        result.Data["edition"]=edition;
        result.Data["status"]=approved ? "approved" : "recorded";
        result.Data["source"]=source;
        result.Data["sha256"]=Files.Sha(source);
        result.Data["assets"]=entries;
        result.Note($"{edition} • {entries.Length} dependencies • "+string.Join(", ",entries.GroupBy(x=>x.kind).Select(g=>$"{g.Key} {g.Count()}")));
        if (approved) result.Note("Marv • library/cast/marv.npz • "+files["library/cast/marv.npz"]);
        return result.Note("gia library --json for paths and SHA-256 • gia library N --json for the original pins");
    }
}
