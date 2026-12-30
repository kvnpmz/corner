using System.Globalization;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Bounded scene queries can run while the writer prepares a different version.
public static partial class DirectViews
{
    private const string Stale = "The files changed since the last prep, so this shows them as they are now";
    private static readonly string[] StillOptions = ["captions","contacts","crop","draft","lens","motion","try","wide"];
    private static readonly string[] PlaceOptions = ["at","bone","on"];

    private static Result Answer(JsonObject row, int maximum = 28)
    {
        var result = new Result { MaxLines = maximum };
        foreach (var (key,value) in row) result.Data[key] = value;
        return result;
    }

    private static Result Stills(Context ctx, Arguments args, string key)
    {
        if (args.Has("dry-run"))
        {
            var options = StillOptions.SelectMany(name => name is "crop" or "lens" or "try"
                ? args.All(name).Select(value => $"--{name}={value}") : args.Has(name) ? ["--"+name] : System.Array.Empty<string>());
            return new Result().Note($"dry-run: would run gia direct {ctx.Episode} rehearse "+string.Join(' ',options.Prepend(key)));
        }
        var data = Rehearse.Run(ctx,key,args.Get("crop"),args.Has("wide"),args.All("lens"),args.Has("captions"),
            args.All("try"),args.Has("draft"),args.Has("motion"),args.Has("contacts"));
        string sheet = data.S("sheet"), relative = Path.GetRelativePath(ctx.Root,sheet);
        var size = data.A("size");
        var result = Answer(data);
        result.Artifacts["sheet"] = relative;
        result.Artifacts["rehearse"] = relative;
        result.Data["sheet"] = relative;
        result.Note($"Sheet {relative} {size[0]}x{size[1]}" + (data.B("known") ? " • nothing changed since that sheet" : ""));
        string shots = string.Join(", ",data.A("shots").Strings());
        result.Note($"{data.A("frames").Count} frames • "+(shots.Length > 150 ? shots[..144]+" [...]" : shots));
        if (data["assumed"] is JsonArray assumed)
            result.Note("Draft audition"+(assumed.Count != 0 ? " • take zero assumed for "+string.Join(", ",assumed.Strings()) : ""));
        else if (!data.B("current")) result.Note(Stale);
        if (data["alternatives"] is JsonArray alternatives)
            result.Note("v0 as written • "+string.Join(" • ",alternatives.Select((t,i) => $"v{i+1} {t}")));
        if (data["motion"] is JsonObject motion)
        {
            string pair = "["+string.Join(", ",motion.A("pair").Select(Data.Int))+"]";
            result.Note($"Peak luma change {motion.N("change"):F2} at {pair} • small preview, limit {motion.I("limit")}"+
                (motion.B("inspect") ? " • inspect jump" : ""));
        }
        if (data["contacts"] is JsonArray samples)
        {
            foreach (string warning in data.A("unchecked").Strings()) result.Note(warning);
            result.Note("Raw overlap in mm / allowance • zero can mean a gap • --json for all pairs");
            foreach (var sample in samples.Select(Data.Obj))
            {
                var pairs = sample.A("pairs");
                var hits = pairs.Select(Data.Obj).Where(p => p["at"] != null)
                    .OrderByDescending(p => p.N("mm")-p.N("give")).Take(3)
                    .Select(p => $"{p.S("pair")} {Number(p.N("mm"))}/{Number(p.N("give"))}");
                string label = string.Join(" • ",hits);
                if (label.Length == 0) label = pairs.Count == 0 ? "no pairs to measure" : "no overlap";
                result.Note($"v{sample.I("version")} frame {sample.I("frame")} • {label}");
            }
        }
        return result;
    }

    private static Result EyeCheck(Context ctx, Arguments args, string key)
    {
        if (args.Has("dry-run")) return new Result().Note($"dry-run: sample encoded eyes in {key}");
        var data = Eyes.Recheck(ctx,key);
        var result = Answer(data,data.A("rows").Count+4);
        result.Note("Encoded samples only • the full screen still checks the candidate");
        foreach (var row in data.A("rows").Select(Data.Obj))
        {
            string verdict = row["warning"] == null ? "clear" : "WARN "+row.S("warning");
            string frames = string.Join(',',row.A("frames").Select(Data.Int));
            string hidden = row.A("covered").Count == 0 ? "" : " • behind text ["+string.Join(", ",row.A("covered").Select(Data.Int))+"]";
            string red = row["redPerEye"] == null ? "None" : "["+string.Join(", ",row["redPerEye"].Doubles().Select(v => v.ToString("0.0#")))+"]";
            result.Note($"{row.S("shot")} {row.S("actor")} • {verdict} • red L/R {red} • {(frames == "" ? "none" : frames)}{hidden}");
        }
        if (!data.B("current")) result.Note(Stale);
        return result;
    }

    private static string Number(double value) => value.ToString("G6",CultureInfo.InvariantCulture).ToLowerInvariant();

    private static string Place(JsonObject row, string field = "at")
    {
        string at = row[field] == null ? "" : string.Join(' ',row[field].Doubles().Select(Number))+" ";
        return at+(row["px"] is JsonArray p ? $"at {p[0]},{p[1]}" : "off screen");
    }

    private static string Describe(JsonObject row)
    {
        string label = $"{row.I("frame")} {row.S("shot")}";
        if (row["point"] != null) return $"{label} {row.S("point")} {Place(row)}";
        if (row["props"] is JsonObject props)
            return string.Join(" • ",props.Select(p => $"{p.Key} {Place(p.Value.Obj())}").Prepend(label));
        label += " "+row.S("actor");
        var parts = new List<string>();
        if (row["eyes"] != null)
        {
            label += " eyes "+Place(row,"eyes");
            var looks = row.O("looks");
            if (looks.Count != 0)
                parts.Add("gaze misses "+string.Join(", ",looks.Select(p => $"{p.Key} by {Number(p.Value.Num())}°")));
        }
        foreach (string key in new[] { "hands","carries","bones" })
            foreach (var (name,value) in row.O(key))
                parts.Add((key == "hands" ? "hand " : "")+name+" "+Place(value.Obj()));
        return string.Join(" • ",parts.Prepend(label));
    }

    private static Result Listing(JsonArray rows, bool current, string title, Func<JsonObject,string> describe, string warning)
    {
        const int room = 2*Selections.Most;
        var result = Answer(new JsonObject { ["rows"] = rows, ["current"] = current },room+4);
        result.Note(title);
        foreach (var row in rows.Take(room)) result.Note(describe(row.Obj()));
        if (rows.Count > room) result.Note($"{rows.Count-room} more rows in --json");
        if (!current) result.Note(warning);
        return result;
    }

    private static Result Where(Context ctx, Arguments args, string key)
    {
        var (show,current) = Rehearsal.Scene(ctx);
        using var play = new Play(ctx,show);
        var rows = Positions.Where(play,key,args.Get("on")?.Split(','),args.All("at"),args.Get("bone")?.Split(','));
        return Listing(rows,current,"metres, then pixels of the 720x1280 picture",Describe,Stale);
    }

    private static Result Levels(Context ctx, string key)
    {
        var (show,current) = Rehearsal.Scene(ctx);
        string saved = Files.Inside(ctx.Out,"shots.json");
        int frames = File.Exists(saved) ? Files.Load(saved).Obj().I("frames") : show.Plan.Frames;
        var rows = Positions.Levels(show.Plan,key,Files.Inside(ctx.Out,"audio"),frames);
        try { _ = Directed.Prepared(ctx); current = true; }
        catch (Exception e) when (e is Failure or IOException or KeyNotFoundException) { current = false; }
        static string Level(JsonObject row)
        {
            string[] names = ["music","foley","atmosphere"];
            string stems = string.Join(' ',names.Select(k => row.N(k) > -90 ? $"{k} {row.N(k):F1}" : $"no {k}"));
            return $"{row.S("name")} {row.I("start")}-{row.I("end")} speech {row.N("dialogue"):F1}, leads by {Number(row.N("leads"))} • {stems} • peak {Number(row.N("peak"))}";
        }
        return Listing(rows,current,"dB below full scale, before mastering",Level,
            $"This is the last mix. The scene changed since, run gia build {ctx.Episode} prep");
    }

    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("dry-run wide draft captions contacts motion detach","crop lens try on at bone wait");
        args.Require(2,3);
        int n = ctx.Production(args[0]);
        string mode = args[1], key = args.Count > 2 ? args[2] : "";
        if (mode == "eyes" && !key.Split(',').All(Directions.Identifier))
            throw Failure.Usage("choose shot IDs, for example reply,table");
        if ((key.Length == 0 && mode is "rehearse" or "where") ||
            key.Any(c => !char.IsAsciiLetterOrDigit(c) && c is not ('_' or ':' or ',' or '-')))
            throw Failure.Usage("name frames, START:END[:STEP] ranges or IDs, such as 0,14,40:80:10,table");
        string[] allowed = mode == "rehearse" ? StillOptions : mode == "where" ? PlaceOptions : [];
        foreach (string name in StillOptions.Concat(PlaceOptions).Except(allowed).Order())
            if (args.Has(name)) throw Failure.Usage($"--{name} does not go with {mode}");
        _ = args.Integer("wait",0);
        if (!File.Exists(Files.Inside(ctx.Film,"scene.lua")))
            throw Failure.Refuse($"films/{n}/scene.lua is missing, put back its last version from Git");
        if (mode is "eyes" or "rehearse") RenderCut.Writable(ctx);
        if (ctx.Command=="direct" && !args.Has("dry-run"))
            return Jobs.Beside(ctx,n,mode,Measure);
        return Measure();
        Result Measure() => mode switch
        {
            "rehearse" => Stills(ctx,args,key),
            "eyes" => EyeCheck(ctx,args,key),
            "where" => Where(ctx,args,key),
            "levels" => Levels(ctx,key),
            "trial" => Trial(ctx,key),
            _ => throw Failure.Usage("choose rehearse, eyes, where, levels or trial")
        };
    }
}
