using System.Text.Json.Nodes;

namespace Gia;

/// Read and annotate what viewers saw in one exact review movie. Once release starts its record cannot be changed.
public sealed class ViewedFilm
{
    public Context Context { get; }
    public int Number { get; }
    public string Movie { get; }
    public string Folder { get; }
    public string Sha { get; }
    public bool Closed { get; }

    public ViewedFilm(Context ctx,int n)
    {
        Context=ctx;
        Number=n;
        Folder=ctx.PathTo("films",n.ToString(),"out");
        string released=ctx.PathTo("masters",$"part{n}.mp4");
        Movie=Files.Regular(released) ? released : Files.Inside(Folder,"candidate.mp4");
        Closed=Movie==released || new[] {"checks/release/state.json","checks/release/approval.json","release/approval.json","release/finished.json"}
            .Any(s=>Path.Exists(Files.Inside(Folder,s)));
        if (!Files.Regular(Movie))
        {
            string old=ctx.Settings.Text("paths.corner");
            if (n<=56 && old.Length>0 && !Directory.Exists(ctx.PathTo("films",n.ToString())) &&
                Files.Regular(Files.Inside(old,"films",$"part{n}.mp4")))
            {
                Movie=Files.Inside(old,"films",$"part{n}.mp4");
                string archive=ctx.Settings.Text("paths.archive",Path.Combine(Path.GetDirectoryName(old)!,"archive","corner"));
                Folder=Files.Inside(archive,$"part{n}");
                Closed=true;
            }
            else throw Failure.Refuse($"Part {n} has no review movie yet");
        }
        Sha=Files.Sha(Movie);
    }

    public JsonObject[] Shots()
    {
        var board=Ratchet.Read(Files.Inside(Folder,"shots.json"));
        if (board["shots"] is JsonArray {Count:>0} shots && board["frames"] == null)
            board["frames"]=shots[^1].Obj().I("end");
        return Previews.Shots(board).Values.ToArray();
    }

    internal void Writable()
    {
        if (Closed) throw Failure.Refuse($"Part {Number} is approved or released, so its record stays as it is");
        if (Context.Episode!=Number) throw Failure.Refuse("Choose the same film as the viewing record.");
        Contracts.Guard(Context,Number);
        if (!Files.Regular(Movie) || Files.Sha(Movie)!=Sha)
            throw Failure.Missing("the movie was replaced while the viewer looked at it, so run this again when the build is done");
    }

    internal void Note(JsonObject row)
    {
        Writable();
        ReviewFiles.Append(Context,Viewing.Name,Data.Object(new {at=ReviewFiles.At(),sha256=Sha}).Merge(row));
    }

    public (JsonObject? Look,Dictionary<int,string> Kept) Standing()
    {
        JsonObject? look=null;
        Dictionary<int,string> kept=[];
        foreach (var row in ReviewFiles.Records(Files.Inside(Folder,"checks",Viewing.Name)).Select(Data.Obj))
        {
            if (row.S("sha256")!=Sha) continue;
            if (row["fine"].IsInt()) kept[row.I("fine")]=row.S("why");
            else if (row.S("by").Length>0 || look==null || look.S("by").Length==0)
            {
                look=row;
                kept.Clear();
            }
        }
        return (look,kept);
    }

    public Dictionary<int,JsonObject> Left()
    {
        var (look,kept)=Standing();
        return Viewing.Broken(look).Where(p=>!kept.ContainsKey(p.Key)).ToDictionary();
    }

    public void Settle(string number,string reason)
    {
        if (!number.All(char.IsAsciiDigit) || !int.TryParse(number,out int k) || !Viewing.Broken(Standing().Look).ContainsKey(k))
            throw Failure.Usage($"there is no finding {number} for this movie");
        var words=reason.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
        if (words.Length<4) throw Failure.Usage("say in a sentence what the full-size picture shows");
        Note(Data.Object(new {fine=k,why=string.Join(' ',words)}));
    }
}

public static partial class Viewing
{
    public const string Name="viewing.jsonl";
    public const int Fps=30, Width=720, Height=1280, Most=95, Blink=10, Share=110;
    public static readonly string[] By=["claude:claude-opus-5-6","codex:gpt-6.3-astra"];

    public static Dictionary<int,JsonObject> Broken(JsonObject? look) =>
        (look?.A("faults") ?? []).Select(Data.Obj).Where(row=>row.S("level")=="broken")
            .Select((row,i)=>(row,i)).ToDictionary(p=>p.i+1,p=>p.row);

    static string Clock(int frame) => $"{frame/Fps/60}:{frame/Fps%60:00}";

    static string Stretch(JsonArray frames)
    {
        string first=Clock(frames[0].Int()),last=Clock(frames[^1].Int());
        return first==last ? first : first+" to "+last;
    }

    public static string Listed(IEnumerable<string> words)
    {
        var parts=words.ToArray();
        return parts.Length switch
        {
            0 => "",
            1 => parts[0],
            _ => string.Join(", ",parts[..^1])+" and "+parts[^1]
        };
    }

    public static string When(JsonObject fault) =>
        Listed(fault.A("places").Select(p=>Stretch(p.Obj().A("frames"))).Distinct());

    public static string What(JsonObject fault) => $"{fault.S("who")}, {fault.S("part")}";

    static IEnumerable<string> Described(ViewedFilm film,int k,JsonObject fault)
    {
        yield return $"{k}. {What(fault)}.";
        yield return "   Wrong: "+fault.S("wrong");
        yield return "   Should be: "+fault.S("should");
        foreach (var place in fault.A("places").Select(Data.Obj))
        {
            var frames=place.A("frames");
            string text="frame"+(frames.Count>1?"s ":" ")+Listed(frames.Select(f=>f.Int().ToString()));
            yield return $"   {Stretch(frames)}, shot {place.S("shot")}, {text}, at full size: "+
                Files.Inside(film.Folder,place.S("picture"));
        }
    }

    static IEnumerable<string> Explain(int n,IEnumerable<int> numbers) =>
        numbers.Select(k=>$"gia look {n} --fine {k} \"WHAT THE FULL-SIZE PICTURE SHOWS INSTEAD\"");

    public static string[] Report(ViewedFilm film)
    {
        if (film.Closed) return [$"Part {film.Number} is approved or released, so nobody looks at it any more."];
        var found=film.Standing().Look ?? throw Failure.Refuse("No record of the viewer's answer.");
        if (found.S("by").Length==0)
            return [$"Nobody could look at Part {film.Number}. {string.Join(". ",found.A("missed").Strings())}.",
                "Go on with the film, and tell the owner that nobody has checked it for broken bodies and clothes."];
        var faults=Broken(found);
        var left=film.Left();
        int count=found.A("faults").Count-faults.Count;
        List<string> lines=[];
        if (left.Count==0)
        {
            string word=faults.Count==0 ? "Nothing is broken" : "Nothing is left to repair";
            lines.Add($"{word} in Part {film.Number}. A fresh viewer looked at {found.I("shown")} pictures of the movie {film.Sha[..12]}.");
        }
        else
        {
            lines.Add($"A fresh viewer calls {left.Count} {(left.Count==1?"thing":"things")} in Part {film.Number} broken, in the movie {film.Sha[..12]}.");
            foreach (var (k,fault) in left) lines.AddRange(Described(film,k,fault));
            lines.Add("Look at the whole shot at full size, because small pictures have hidden faults like this before. "+
                "Then repair it, make the review movie again and run this command again.");
            lines.Add("If nothing is wrong there, say so instead. The owner will be told:");
            lines.AddRange(Explain(film.Number,left.Keys));
        }
        if (count>0) lines.Add($"It also saw {count} rough {(count==1?"place":"places")}, too small or too brief to be worth a repair.");
        return lines.ToArray();
    }

    public static string[] Notes(ViewedFilm film)
    {
        var left=film.Left();
        if (left.Count==0) return [];
        List<string> lines=[
            $"A fresh viewer looked at the review movie {film.Sha[..12]}, one picture a second, and calls something in it broken. "+
            "These notes come from that viewer. The owner has not seen this movie yet and is not in this chat, so ask nothing and wait for nobody.",""
        ];
        foreach (var (k,fault) in left)
        {
            lines.AddRange(Described(film,k,fault));
            lines.Add("");
        }
        lines.AddRange([
            "Look at each of these shots at full size and in motion first, because small pictures have hidden faults like this before. "+
            "Repair what is broken so that it looks right in every frame of its shot, and check the repair at full size before you make "+
            "the new review movie. Everything else in the film stays as it is.","",
            "If nothing is wrong there, leave it alone and say what the full-size picture shows. The owner will be told. "+
            "If that goes for everything above, no new movie is needed.","",..Explain(film.Number,left.Keys),"",
            "This is not an approval. Do not release."
        ]);
        return lines.ToArray();
    }

    /// Report the viewer's advice at the gate without contacting a service.
    public static string[] Tell(Context ctx,int n) => Tell(new ViewedFilm(ctx,n));

    public static string[] Tell(ViewedFilm film)
    {
        var (found,kept)=film.Standing();
        if (found==null)
            return [$"Nobody has checked this version for broken bodies and clothes. gia look {film.Number} does it in a minute."];
        if (found.S("by").Length==0)
            return [$"Nobody could check this version for broken bodies and clothes. {string.Join(". ",found.A("missed").Strings())}."];
        List<string> lines=[];
        foreach (var (k,fault) in Broken(found))
            lines.Add(kept.TryGetValue(k,out string? why) ?
                $"Look at {When(fault)} yourself. A fresh viewer calls this broken: {What(fault)}. The filmmaking chat says it is fine: {why}" :
                $"Still broken at {When(fault)}: {What(fault)}. {fault.S("wrong")}");
        return lines.Count>0 ? lines.ToArray() : ["A fresh viewer looked for broken bodies and clothes and found none."];
    }
}
