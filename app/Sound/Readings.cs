using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Voicebank
{
    public static JsonObject Bank(Context ctx)
    {
        string path = Options(ctx);
        if (File.Exists(path)) return Files.Load(path).Obj();
        if (File.Exists(Files.Inside(ctx.Out,"saved-times.json")))
        {
            var source = Path.Combine(ctx.Settings.Text("paths.archive"),"part" + ctx.Episode, "checks","night");
            string original = Path.Combine(source,"options.json");
            if (File.Exists(original))
            {
                var bank = Files.Load(original).Obj();
                foreach (var (key,options) in bank)
                    for (int i = 0; i < options.Arr().Count; i++)
                        options.Arr()[i]!["clip"] = Files.Inside(source,$"{i}-{key}.wav");
                return bank;
            }
        }
        throw Failure.Refuse("missing audition",$"gia build {ctx.Episode} voices");
    }

    /// Inspect the chosen reading against the take clock and, when available, the film clock.
    public static JsonObject Measure(Context ctx, JsonObject option, JsonObject? placed)
    {
        var e = option.O("event").DeepClone().AsObject();
        var x = Samples(ctx,e);
        if (option["words"] != null) e["words"] = option["words"]!.DeepClone();
        var gaps = Subtitles.Pauses(x).Gaps.Where(g => g.End-g.Start >= .1)
            .Select(g => new[] { (int)Math.Round(g.Start*30),(int)Math.Round(g.End*30) });
        var row = Object(new { words = System.Array.Empty<int>(), word_source = e.A("words").Count != 0 ? "measured" : "estimated", silent=gaps });
        try
        {
            var times = Words.Starts(e,_ => x);
            string[] words = Words.Tokens(e.S("text"));
            Require(words.Length == times.Length,e.S("id"),"recheck word times");
            row["words"] = Data.Array(times.Select((t,i) => new object[] { Words.Picture(e,t),words[i] }));
            if (placed != null)
            {
                var keys = Words.Names(e.S("text"));
                row["placed"] = Data.Node(times.Index().ToDictionary(pair => keys[pair.Index],pair => Words.Picture(placed,pair.Item)));
            }
        }
        catch (Failure error) { row["word_source"] = "unavailable"; row["word_error"] = error.Message; }
        return row;
    }

    public static Result Inspect(Context ctx, string? key, bool timing)
    {
        var bank = Bank(ctx);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var result = new Result();
        if (timing)
        {
            var rows = Projected(ctx,lua,bank,true).Select(p => new
            {
                line=p.Id, pick=p.Pick, assumed=p.Assumed, start=p.Event.I("start"), end=p.Event.I("end")
            }).ToArray();
            int end = rows.Select(row => row.end).DefaultIfEmpty().Max();
            result.Data["timing"] = new { rows,end };
            result.Note($"Draft dialogue through {end} frames ({end/30d:F2} s) • * assumed, no pick");
            foreach (var block in rows.Chunk(3))
                result.Note(string.Join(" | ",block.Select(r => $"{r.line} #{r.pick}{(r.assumed ? "*" : "")} {r.start}–{r.end-1}")));
            return result;
        }
        if (key != null && !bank.ContainsKey(key)) throw Failure.Usage("unknown line " + key);
        var items = new JsonObject();
        Projection? selection = null;
        if (key != null)
        {
            try { selection = Projected(ctx,lua,bank).FirstOrDefault(p => p.Id == key); }
            catch (Failure) { }
        }
        List<string> summary = [];
        bool gaps = false;
        foreach (var (name,entries) in bank)
        {
            if (key != null && name != key) continue;
            var variants = new JsonArray();
            items[name] = variants;
            foreach (var raw in entries.Arr())
            {
                var option = raw.Obj();
                int index = variants.Count;
                var e = option.O("event");
                bool flag = !SpeechCheck.Match(option.S("heard"),e.S("text"));
                var row = Object(new { index, frames=e.I("end"), db=option.N("db"), pitch=option.A("pitch"),
                    heard=option.S("heard"), inspect=flag, clip=option.S("clip"), sha256=e.S("sha256") });
                if (key != null)
                {
                    row = row.Merge(Measure(ctx,option,selection?.Pick == index ? selection.Event : null));
                    gaps |= row.A("silent").Count != 0;
                    result.Note($"{index} {e.I("end")}f {option.N("db"):F1}dB pitch {option.A("pitch").ToJsonString()} Hz {option.S("heard")} • {option.S("clip")}");
                    result.Note($"  {row.S("word_source")} take frames " + string.Join(" ",row.A("words").Select(t => $"{t![0]} {t[1]}")) +
                        " • silent " + (row.A("silent").Count == 0 ? "nowhere" : string.Join(", ",row.A("silent").Select(t => $"{t![0]} to {t[1]}"))));
                    if (row.ContainsKey("placed")) result.Note("  film frames " + string.Join(" ",row.O("placed").Select(p => $"{p.Key}={p.Value}")));
                }
                variants.Add(row);
            }
            if (key == null) summary.Add(name + " " + string.Join(" / ",variants.Select(Data.Obj)
                .Select(r => $"{r.I("index")}={r.I("frames")}f {r.N("db"):F1}dB{(r.B("inspect") ? "*" : "")}")));
        }
        if (gaps) result.Note("Shorten a pause with \"shorten\":[first,end] inside the quiet take frames • gia help shorten pause");
        if (key == null)
        {
            result.Note($"* transcript differs • gia direct {ctx.Episode} take ID");
            foreach (var block in summary.Chunk(2).Take(12)) result.Note(string.Join("  |  ",block));
            if (summary.Count > 24) result.Note("All lines in --json");
        }
        result.Data["takes"] = items;
        return result;
    }
}
