using System.Text.Json.Nodes;

namespace Gia;

/// Claim the owner's number, preserve the chosen draft and install the production records and film card.
public static class Fork
{
    public static Result Run(Context ctx) => Claim(ctx,ctx.Parse("dry-run","from"));

    public static Dictionary<string,string> Plan(Context ctx,int n,string? title=null)
    {
        var plan = Contracts.Records(n).ToDictionary(pair => pair.Key,pair => Contracts.Encode(pair.Value));
        plan["card.md"] = Card.Starter(ctx,n,title);
        string draft=Contracts.PathFor(ctx,n,"script.md");
        if (File.Exists(draft)) plan["out/briefs/draft.md"]=Contracts.Text(draft);
        return plan;
    }

    public static JsonObject Manifest(Dictionary<string,string> plan) =>
        Data.Object(new { files = plan.ToDictionary(pair => pair.Key,pair => Files.Digest(pair.Value)) });

    private static Result Restore(Context ctx,int n,string[] lost,bool preview)
    {
        Contracts.CheckCard(ctx,n);
        Contracts.Unlinked(Contracts.Slot(ctx,n));
        if (!preview)
        {
            using var hold = Locks.Film(ctx,n);
            Contracts.Provision(ctx,n);
        }
        var action = preview ? "Would restore" : "Restored";
        var result = new Result { Episode=n }.Note(action+" "+string.Join(", ",lost)).Suggest($"gia status {n} --resume");
        result.Data["contract"] = Contracts.Current;
        result.Data["source"] = null;
        result.Data["files"] = lost.Select(name => $"films/{n}/{name}").ToArray();
        result.Data["restored"] = true;
        result.Data["dry_run"] = preview;
        return result;
    }

    internal static Result Claim(Context ctx,Arguments args)
    {
        if (args.Count == 0) throw Failure.Usage($"Name the episode number the owner assigned, gia {ctx.Command} N");
        args.Require(1);
        int n = ctx.Select(args[0]);
        int? source = args.Has("from") ? args.Integer("from",0) : null;
        bool preview = args.Has("dry-run");
        using var claim = preview ? null : Locks.Take(ctx,"new",-1);
        Contracts.Between(ctx);
        var (word,why,hint) = Contracts.State(ctx,n);
        string marker = Contracts.Pending(ctx,n);
        if (word == "production")
        {
            Contracts.Guard(ctx,n);
            var lost = Contracts.Missing(ctx,n);
            if (lost.Length > 0) return Restore(ctx,n,lost,preview);
        }
        if (word is not ("free" or "planned" or "interrupted")) throw Failure.Refuse(why,hint);
        Contracts.Guard(ctx,n);
        string[] extra = [];
        if (source != null)
        {
            int number = source.Value;
            if (number < 1 || number == n) throw Failure.Refuse("Use a different, released episode with --from");
            if (Contracts.Released(ctx,number) is not (Contracts.Current or "directed-v1" or "directed-unstamped"))
                throw Failure.Refuse("Read-only layout, use a compatible directed film");
            _ = Ratchet.Baseline(ctx,number);
            extra = Repository.ExtraReviews(ctx,number);
        }
        var plan = Plan(ctx,n,Briefs.Title(ctx,n));
        var manifest = Manifest(plan);
        bool resumed = word == "interrupted";
        if (resumed && !Contracts.Matches(marker,manifest)) throw Failure.Refuse("Interrupted fork differs, inspect its files");
        if (Directory.Exists(ctx.Film)) Contracts.Unlinked(ctx.Film);
        var pending = new List<string>();
        foreach (var (name,content) in plan)
        {
            var path = Contracts.PathFor(ctx,n,name);
            if (!Path.Exists(path)) pending.Add(name);
            else if (!resumed || Contracts.Text(path) != content ||
                     !OperatingSystem.IsWindows() && ((int)File.GetUnixFileMode(path)&511) != 420)
                throw Failure.Refuse("Conflict at "+path);
        }
        string rel = $"films/{n}";
        if (!preview)
        {
            using var film = Locks.Film(ctx,n);
            Contracts.Guard(ctx,n);
            if (!resumed) Contracts.Write(ctx,marker,Contracts.Encode(manifest));
            foreach (var name in pending) Contracts.Write(ctx,Contracts.PathFor(ctx,n,name),plan[name]);
            Contracts.Validate(ctx,n,true);
            File.Delete(marker);
        }
        var verb = preview ? "Preview of" : "Installed";
        var result = new Result { Episode=n }
            .Note($"{verb} the {Contracts.Current} contract and film card in {rel}")
            .Note($"Write script.md, the Lua files and your checks. Keep the story facts in {rel}/card.md.")
            .Note("Use the shared stage for drawing. See gia help \"Drawing the scene\". Choose the place, the colors and the light to fit this story.")
            .Note("Before building something new, try gia reference find WORDS for earlier films")
            .Note("gia help \"Script and voices\" • gia help helpers lists staging calls • gia direct actions lists cues")
            .Note("Let short calls finish in one tool call. Allow 240 s for builds or use --detach for independent work.")
            .Note($"gia direct {n} takes waits for voices. RESULT running (exit 5) means rejoin with the same command.");
        if (source != null) result.Note($"Extra checks in Part {source} • "+(extra.Length == 0 ? "none" : string.Join(", ",extra)));
        if (preview) result.Suggest($"gia fork {n}");
        result.Data["contract"] = Contracts.Current;
        result.Data["source"] = source;
        result.Data["files"] = pending.Select(name => $"{rel}/{name}").ToArray();
        result.Data["reviews"] = extra;
        result.Data["dry_run"] = preview;
        result.Data["resumed"] = resumed;
        result.Data["todo"] = new[] { rel+"/set.lua",rel+"/card.md" };
        result.Data["edit_points"] = Array.Empty<string>();
        result.Data["plan"] = pending.Select(name => new { src=(string?)null,dst=rel+"/"+name,action="generate" }).ToArray();
        return result;
    }
}
