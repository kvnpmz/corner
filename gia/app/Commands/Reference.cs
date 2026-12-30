using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Find an earlier design on a film card and inspect labelled frames from the verified master.
public static class Reference
{
    private sealed record Line(string Words,string? Place);
    private sealed record Design(int Part,string Card,string? Folder,bool Earlier,Line[] Lines);

    private static string[] Words(string text) =>
        Regex.Matches(text.ToLowerInvariant().Replace("\\n"," "),@"[^\W_]+").Select(m => Catalog.Singular(m.Value)).ToArray();

    private static string Prefix(string word) => word.EndsWith('y') ? word[..^1] : word;

    private static IEnumerable<Line> Told(string line)
    {
        string lead = Worth.Label+" • ";
        if (!line.StartsWith(lead,StringComparison.Ordinal)) yield return new(line,null);
        else
            foreach (var (words,file,name) in Worth.Things(line[lead.Length..]))
                yield return new(words,file == null ? null : file+" "+name);
    }

    private static IEnumerable<Design> Cards(Context ctx)
    {
        string old = ctx.Settings.Text("paths.corner");
        string archive = ctx.Settings.Text("paths.archive");
        var done = new HashSet<int>();
        foreach (bool earlier in new[] { false,true })
        {
            if (earlier && old.Length == 0) continue;
            var folder = earlier ? Files.Inside(old,"films") : ctx.PathTo("masters");
            if (!Directory.Exists(folder)) continue;
            foreach (string path in Directory.EnumerateFiles(folder,"part*.md").Order(StringComparer.Ordinal))
            {
                var match = Regex.Match(Path.GetFileName(path),@"^part([1-9]\d*)\.md$");
                if (!match.Success || !int.TryParse(match.Groups[1].Value,out int n) ||
                    earlier && n > 56 || !Files.Regular(path) || !done.Add(n)) continue;
                var sources = !earlier ? Contracts.Slot(ctx,n) : archive.Length > 0 ? Files.Inside(archive,$"part{n}") : null;
                yield return new(n,Path.GetRelativePath(ctx.Root,path),sources,earlier,File.ReadLines(path).SelectMany(Told).ToArray());
            }
        }
    }

    private static IEnumerable<string> Sources(Context ctx,Design film,string[] words)
    {
        if (!Directory.Exists(film.Folder)) yield break;
        string prefix = Prefix(words[0]);
        foreach (string path in Directory.EnumerateFiles(film.Folder,film.Earlier ? "*.py" : "*.lua").Where(Files.Regular).Order(StringComparer.Ordinal))
        {
            var lines = File.ReadAllLines(path);
            for (int i=0; i<lines.Length; i++)
            {
                if (!lines[i].ToLowerInvariant().Contains(prefix,StringComparison.Ordinal) ||
                    !Words(lines[i]).Contains(words[0]) ||
                    words.Except(Words(lines[i]+" "+(i+1 == lines.Length ? "" : lines[i+1]))).Any()) continue;
                yield return Path.GetRelativePath(ctx.Root,path)+":"+(i+1);
                break;
            }
        }
    }

    private static Result Find(Context ctx,IEnumerable<string> terms)
    {
        var words = Words(string.Join(" ",terms));
        if (words.Length == 0) throw Failure.Usage("Give words to find on the film cards");
        var cards = Cards(ctx).ToArray();
        string prefix = words.Select(Prefix).MaxBy(term => term.Length)!;
        var roots = new Dictionary<string,string>(StringComparer.Ordinal);
        string Stem(string term) => roots.TryGetValue(term,out string? root) ? root : roots[term] = Catalog.Stem(term);
        foreach (bool near in new[] { false,true })
        {
            bool Matches(Line entry)
            {
                if (!near && !entry.Words.ToLowerInvariant().Contains(prefix,StringComparison.Ordinal)) return false;
                var terms = Words(entry.Words);
                return near ? words.All(w => terms.Any(t => Stem(w) == Stem(t) ||
                    w.Length > 3 && t.StartsWith(w,StringComparison.Ordinal))) : !words.Except(terms).Any();
            }
            var matches = cards.Select(film =>
            {
                var found = film.Lines.Where(Matches).ToArray();
                var pieces = found.Where(line => line.Place != null && film.Folder != null)
                    .Select(line => new { words=line.Words,source=Path.GetRelativePath(ctx.Root,film.Folder!)+"/"+line.Place }).ToArray();
                string[] sources = pieces.Length > 0 ? pieces.Select(p => p.source).ToArray() :
                    near || found.Length == 0 ? [] : Sources(ctx,film,words).Take(3).ToArray();
                return new { part=film.Part,card=film.Card,mentions=found.Select(line => line.Words).ToArray(),pieces,sources,near };
            }).Where(row => row.mentions.Length > 0).OrderBy(row => row.pieces.Length == 0).ThenByDescending(row => row.part).ToArray();
            if (matches.Length == 0) continue;
            var result = new Result().Note((near ? "Close matches, no card has exactly those words. " : "")+
                (matches.Length > 1 ? "Multiple films match. Check the part and design before fitting." : "Film card match • confirm in the released picture"));
            foreach (var row in matches.Take(10))
            {
                if (row.pieces.Length > 0)
                    result.Note(row.card+" • "+string.Join(" • ",row.pieces.Take(3).Select(piece => piece.words+" • "+piece.source)));
                else
                {
                    string mention = row.mentions.FirstOrDefault(line => !line.StartsWith('#')) ?? row.mentions[0];
                    result.Note(row.card+" • "+mention[..Math.Min(mention.Length,220)]+string.Concat(row.sources.Select(s => " • "+s)));
                }
            }
            if (matches.Length > 10) result.Note($"{matches.Length-10} more in --json");
            result.Note("See gia reference frames PART FRAME,FRAME");
            result.Data["matches"] = matches;
            return result;
        }
        throw Failure.Usage("no matching film card, try fewer words or gia help WORDS");
    }

    internal static (string Layout,string Sha) Verified(Context ctx,int n,string path)
    {
        if (!Files.Regular(path)) throw Failure.Refuse("Missing "+Path.GetFileName(path));
        string layout = Contracts.ReleaseLayout(ctx,n,path);
        string sha = Files.Sha(path);
        if (layout is Contracts.Current or "directed-v1")
        {
            var record = Files.Load(Path.ChangeExtension(path,".checks.json")).Obj();
            var approved = record["approval"] as JsonObject;
            var verified = record["verified"] as JsonObject;
            if (!record["episode"].IsInt() || record.I("episode") != n || approved == null ||
                !approved["episode"].IsInt() || approved.I("episode") != n || verified == null ||
                verified.S("status") != "ok" || approved.S("approved_sha256") != sha || verified.S("master_sha256") != sha)
                throw Failure.Refuse($"Part {n} does not match its approval");
        }
        return (layout,sha);
    }

    internal static Result Frames(Context ctx,Arguments args,string? choice=null)
    {
        if (args.Count != 3 || !Regex.IsMatch(args[1],@"^[1-9]\d*\z")) throw Failure.Usage("Use gia reference frames PART FRAME,FRAME");
        int n = ctx.Select(args[1]);
        string path = choice ?? Contracts.Master(ctx,n);
        var (_,sha) = Verified(ctx,n,path);
        if (!Regex.IsMatch(args[2],@"^\d+(,\d+)*\z")) throw Failure.Usage("Choose comma-separated frame numbers");
        var frames = args[2].Split(',').Select(s => int.TryParse(s,out int frame) ? frame :
            throw Failure.Usage("Choose valid frame numbers")).Distinct().Order().ToArray();
        if (frames.Length > Selections.Most) throw Failure.Usage($"Choose at most {Selections.Most} frames");
        var (width,height) = Previews.Dimensions(path);
        var cell = Selections.Layout(frames.Length,width,height);
        var pictures = Previews.Pictures(path,frames,cell.Width,cell.Height);
        var png = Sheets.Page(pictures,frames.Select(f => $"Part {n} / f{f}").ToArray(),width,height).Png;
        if (Files.Sha(path) != sha) throw Failure.Refuse("Movie changed while reading frames");
        var cache = Files.Inside(ctx.Home,ctx.Settings.Text("limits.cache_dir",ctx.PathTo(".build","cache")));
        var dest = Files.Inside(cache,"references",$"part{n}-{Directed.Digest(png)[..16]}.png");
        if (!Path.Exists(dest))
        {
            Directed.Publish(Path.GetDirectoryName(dest)!,new Dictionary<string,byte[]> { [Path.GetFileName(dest)]=png });
            Files.Own(dest,ctx.Root);
        }
        if (!Files.Singular(dest) || Files.Sha(dest) != Directed.Digest(png)) throw Failure.Refuse("A different sheet exists at "+dest);
        var result = new Result { Episode=n }.Note($"{Path.GetFileName(path)} • {sha}").Note("Sheet "+dest);
        result.Artifacts["sheet"] = dest;
        result.Data["sha256"] = sha;
        result.Data["frames"] = frames;
        return result;
    }

    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("","style");
        Contracts.Between(ctx);
        return args[0] switch
        {
            "find" => Find(ctx,args.Words.Skip(1)),
            "frames" => Frames(ctx,args),
            "accept" => throw Failure.Refuse("No command accepts a look. Only the owner does, by name and in so many words. Until then keep the current version"),
            "render" => throw Failure.Refuse("The approved shots belong to a released film. Compare the cuts of a film in production instead","gia review N --changes --compare MOVIE"),
            _ => throw Failure.Usage("Choose find, frames, render or accept")
        };
    }
}
