using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Voicebank
{
    public sealed record Session(JsonObject Bank, int Measured, int Reused, int Asked);
    public sealed record Projection(string Id, int Pick, JsonObject Event, bool Assumed);

    static Dictionary<string,Reading> Choices(Context ctx, FilmLua lua)
    {
        var scene = lua.Read("scene").Obj();
        Guest.Modules(ctx,lua,scene.O("actors"),Guest.Checks(lua).O("cast"));
        return Lines(ctx,scene,lua.Read("voices").Obj(),File.ReadAllText(Files.Inside(ctx.Film,"script.md")));
    }

    static string Clip(Context ctx, string id, int index) => Files.Inside(Night(ctx),$"{index}-{id}.wav");

    /// Measure only new takes, with one question to the listener for both transcript and starts.
    public static Session Audition(Context ctx, FilmLua lua, IListener? listener = null, IVoice? voice = null, Repair? repair = null, Action<string>? log = null)
    {
        repair ??= (key,name,raw) => Mixer.Repair(lua,key,name,raw);
        var choices = Choices(ctx,lua);
        var bank = new JsonObject();
        var old = File.Exists(Options(ctx)) ? Files.Load(Options(ctx)).Obj() : new();
        int reused = 0, asked = 0;
        var bundle = new Dictionary<string,byte[]>();
        var pending = new List<(JsonObject Option,float[] Take,float[] Clip)>();
        var recorded = voice == null ? RecordPocket(ctx,choices.Values.SelectMany(r => r.Variants),log) : null;
        foreach (var (key, reading) in choices)
        {
            var options = new JsonArray();
            var paths = new HashSet<string>();
            var previous = old.A(key);
            foreach (var spec in reading.Variants)
            {
                int i = options.Count;
                var e = ReadTake(ctx,spec,true,repair,voice,log,recorded);
                Require(paths.Add(e.S("path")),key,"duplicate audition keys");
                var path = Clip(ctx,key,i);
                if (i < previous.Count && previous[i] is JsonObject saved &&
                    JsonNode.DeepEquals(saved["event"],e) && File.Exists(path) && saved.S("clipSHA") == Files.Sha(path)
                    && saved["heard"].IsString() && saved.S("clip") == Path.GetRelativePath(ctx.Root,path))
                {
                    options.Add(saved.DeepClone());
                    reused++;
                    continue;
                }
                var x = Samples(ctx,e);
                float[] clip = Recognition.Quantize(x,32000,9600);
                byte[] bytes = Pcm16(clip);
                bundle[Path.GetFileName(path)] = bytes;
                var item = Object(new { @event=e, clipSHA=Directed.Digest(bytes), clip=Path.GetRelativePath(ctx.Root,path),
                    pitch=Pitch(x), db=Math.Round(20*Math.Log10(Deviation(x)),1) });
                pending.Add((item,x,[.. new float[4800], .. x, .. new float[4800]]));
                options.Add(item);
            }
            bank[key] = options;
        }
        if (pending.Count > 0)
        {
            using var owned = listener == null ? Parts.Listener(ctx) : null;
            var recognition = new Recognition(listener ?? owned!, ctx.PathTo(".build","recognition"));
            var answers = recognition.Batch(pending.Select(q => q.Clip).ToArray());
            asked = recognition.LastMisses;
            for (int i = 0; i < answers.Length; i++)
            {
                var (item,x,_) = pending[i];
                var answer = answers[i];
                var text = item.O("event").S("text");
                item["heard"] = answer.Text;
                var measured = answer.Words.Select(w => new HeardWord(w.Text,w.Start-.1,w.End-.1)).ToArray();
                var times = Words.Align(text,measured);
                if (times != null) item["words"] = Data.Array(Words.Settle(x,text,times));
            }
        }
        bundle["options.json"] = Directed.Encode(bank);
        Directed.Publish(Night(ctx),bundle);
        return new(bank,pending.Count,reused,asked);
    }

    /// Try the latest picks in memory, substituting take zero only in an explicit draft.
    public static IEnumerable<Projection> Projected(Context ctx, FilmLua lua, JsonObject bank, bool draft = false)
    {
        var choices = lua.Read("voices").Obj().O("lines");
        var events = new JsonArray();
        foreach (var (key,(actor,caption)) in ScriptLines(File.ReadAllText(Files.Inside(ctx.Film,"script.md"))))
        {
            Require(choices.ContainsKey(key) && bank.ContainsKey(key),key,"script changed since the audition");
            var row = choices.O(key);
            bool assumed = draft && row["pick"] == null;
            int i = assumed ? 0 : row.I("pick",-1);
            Require(i >= 0 && i < bank.A(key).Count,key,"choose an auditioned reading");
            var option = bank.A(key)[i].Obj();
            var e = option.O("event");
            Require(e.S("speaker") == actor && e.S("text") == caption,key,"script changed since the audition");
            var placed = Placed(e,row,events);
            if (option["words"] is JsonArray words) placed["words"] = words.DeepClone();
            events.Add(placed);
            yield return new(key,i,placed,assumed);
        }
    }

    /// Validate all audition evidence on approval and recheck each chosen take every time it is used.
    public static JsonArray Conform(Context ctx, FilmLua lua, bool approve = false, Repair? repair = null)
    {
        repair ??= (key,name,raw) => Mixer.Repair(lua,key,name,raw);
        var choices = Choices(ctx,lua);
        if (!File.Exists(Options(ctx))) throw Failure.Refuse("Nothing has been auditioned", $"gia build {ctx.Episode} voices");
        string fingerprint = Files.Sha(Options(ctx));
        var options = Files.Load(Options(ctx)).Obj();
        Require(choices.Keys.ToHashSet().SetEquals(options.Keys()),"voices.lua","the lines changed, audition again");
        var events = new JsonArray();
        var locked = new JsonObject();
        var reasons = new JsonObject();
        var voices = new Dictionary<string,string>();
        foreach (var (key,reading) in choices)
        {
            var (row,variants) = reading;
            int pick = row.I("pick",-1);
            Require(pick >= 0 && pick < variants.Length && !string.IsNullOrWhiteSpace(row.S("why")), key, "audition, set pick and explain why");
            var takes = options.A(key);
            Require(takes.Count == variants.Length,key,"the readings changed, audition again");
            JsonObject? selected = null;
            for (int i = 0; i < takes.Count; i++)
            {
                if (!approve && i != pick) continue;
                var item = takes[i].Obj();
                var e = ReadTake(ctx,variants[i],false,repair,null,null,null,item.O("event").S("engine"));
                Require(JsonNode.DeepEquals(item["event"],e),key,"this take changed, audition and approve again");
                if (approve)
                {
                    string path = Clip(ctx,key,i);
                    Require(item["heard"].IsString() && item.S("clip") == Path.GetRelativePath(ctx.Root,path)
                        && File.Exists(path) && Files.Sha(path) == item.S("clipSHA"), key,"the audition clip changed, audition again");
                }
                if (i == pick)
                {
                    if (item["words"] is JsonArray times) e["words"] = times.DeepClone();
                    selected = e;
                }
            }
            var chosen = selected!;
            string speaker = chosen.S("speaker"), name = chosen.S("voice");
            Require(voices.TryAdd(speaker,name) || voices[speaker] == name,key,"inconsistent voice");
            events.Add(Placed(chosen,row,events));
            locked[key] = new JsonArray(chosen.S("take"), chosen.S("path"), chosen.S("sha256"));
            reasons[key] = new JsonArray(pick,row.S("why"));
        }
        var decisions = Object(new { format = "gia", choices = reasons, options = fingerprint,
            variants = Directed.Digest(Directed.Encode(choices.Values.Select(v => v.Variants))) });
        Require(Files.Sha(Options(ctx)) == fingerprint,"options.json","audition changed, try again");
        if (approve)
            Directed.Publish(ctx.Out, new Dictionary<string,byte[]> { ["take-decisions.json"] = Directed.Encode(decisions),
                ["approved.json"] = Directed.Encode(locked) });
        var approvedPath = Files.Inside(ctx.Out,"approved.json");
        var choicesPath = Files.Inside(ctx.Out,"take-decisions.json");
        Require(File.Exists(approvedPath) && File.Exists(choicesPath) &&
            JsonNode.DeepEquals(locked,Files.Load(approvedPath)) && JsonNode.DeepEquals(decisions,Files.Load(choicesPath)),
            "approved.json","stale lock, audition and approve again");
        return events;
    }
}
