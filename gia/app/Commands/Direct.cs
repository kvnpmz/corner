using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Direct
{
    public static JsonObject Catalog(JsonObject house)
    {
        string[] Table(string key) => house.O(key).Keys().ToArray();
        string[] target = ["an actor", "a prop or prop.spot", "a mark", "[x,y,z]", "[left,up] in degrees", ..Table("body")];
        return Object(new
        {
            look = new { settings = Acting.LookSettings.Split(), manner = Table("manners"), target },
            feel = new { settings = Acting.FeelSettings.Split(), mood = Table("moods") },
            hand = new { settings = (Business.HandFields + " " + Business.Adjust).Split(), grip = Table("grips"), pose = Table("poses"), rest = Business.Rests },
            move = new { settings = Business.MoveFields.Split(), curve = Business.Curves },
            walk = new { settings = Footwork.WalkFields.Split(), gait = Table("gaits") },
            place = new { settings = Footwork.PlaceFields.Split() },
            idle = new { settings = house.O("idles").O("calm").Keys(), style = Table("idles") }
        });
    }

    static Result Actions(Context ctx)
    {
        var house = SceneSetup.ReadHouse(ctx.House);
        var cues = Catalog(house);
        var gestures = new JsonObject();
        var result = new Result();
        foreach (var (key, value) in cues)
        {
            var line = value.Obj();
            string names = string.Join(" • ", line.Where(p => p.Key != "settings").Select(p => p.Key + ": " + string.Join(", ", p.Value.Strings())));
            result.Note($"{key}: {string.Join(" ", line.A("settings").Strings())}" + (names == "" ? "" : " • " + names));
        }
        foreach (var (key, value) in house.O("gestures"))
        {
            var row = value.Obj();
            gestures[key] = Node(new { controls = row.O("controls"), rise = row.I("rise"), fall = row.I("fall") });
            result.Note($"{key}: {string.Join(",", row.O("controls").Keys())} rise={row.I("rise")} fall={row.I("fall")}");
        }
        result.Note("phrase: custom keys").Note("camera: cut, ease, linear, lua • at + over or until within the shot • with THING fixes it there, follow THING goes along");
        result.Note("Rise from a chair • [\"up\",\"G\",\"place\",\"moment.bell\",{\"stand\":true,\"over\":30}] • use sit to settle");
        var examples = Gia.Catalog.Holds(ctx).Select(item => item.Line).ToArray();
        foreach (string line in examples.Take(2)) result.Note(line);
        if (examples.Length > 0) result.Note("gia help holds • pocket, handoff, lid, carry • rehearse FRAME --try ID=JSON --contacts");
        result.Data["holds"] = examples;
        result.Data["cues"] = cues;
        result.Data["actions"] = gestures;
        result.Data["custom"] = "phrase";
        result.Data["camera"] = new[] { "cut", "ease", "linear", "lua", "with", "follow" };
        result.MaxLines = result.Summary.Count + 4;
        return result;
    }

    public static Result Inspect(Performance film, string mode, string key)
    {
        var plan = film.Plan;
        var shots = plan.Board.A("shots").Select(Data.Obj).ToArray();
        var beats = plan.Beats.ToDictionary(p => p.Key, p => p.Value.Obj());
        var result = new Result();
        if (mode == "shot")
        {
            var shot = shots.FirstOrDefault(s => s.S("id") == key) ?? throw new Failure($"{key}: choose a shot ID");
            beats = beats.Where(p => p.Value.I("start") < shot.I("end") && p.Value.I("end") > shot.I("start")).ToDictionary();
            result.Data["shot"] = shot;
            var captions = film.Captions.Select(Data.Obj).Where(c => c.I("start") < shot.I("end") && c.I("end") > shot.I("start")).ToArray();
            result.Data["subtitles"] = captions;
            result.Note($"{key} [{shot.I("start")},{shot.I("end")}) camera={shot.S("camera")} visible={shot["visible"]?.ToJsonString()}")
                  .Note($"lines={shot["lines"]?.ToJsonString()} offscreen={shot["offscreen"]?.ToJsonString()} {shot.S("action")}");
            if (shot["move"] is JsonObject move) result.Note($"camera moves from frame {move.I("first")} to {move.I("last")}");
            if (shot["hold"] is JsonObject hold) result.Note($"hold [{hold.I("start")},{hold.I("end")}) {hold.S("why")}");
            foreach (var caption in captions)
                result.Note($"subtitle [{caption.I("start")},{caption.I("end")}) {caption.S("text").Replace("\n", " / ")}");
        }
        else if (mode == "actor")
        {
            Require(plan.Setup.Actors.ContainsKey(key), key, "choose a cast ID");
            beats = beats.Where(p => p.Value.S("actor") == key).ToDictionary();
            string[] seen = shots.Where(s => s.A("visible").Strings().Contains(key)).Select(s => s.S("id")).ToArray();
            string[] lines = plan.Events.Select(Data.Obj).Where(e => e.S("speaker") == key).Select(e => e.S("id")).ToArray();
            result.Data["actor"] = key;
            result.Data["shots"] = seen;
            result.Data["lines"] = lines;
            result.Note($"{key} shots={string.Join(", ", seen)}").Note("lines=" + string.Join(", ", lines));
        }
        else
        {
            var cuts = shots.ToDictionary(s => s.S("id"), s => s.I("start"));
            result.Data["frames"] = plan.Frames;
            result.Data["cuts"] = cuts;
            result.Data["subtitles"] = film.Captions;
            result.Note($"{plan.Frames} frames, {cuts.Count} shots, {beats.Count} actions, {film.Captions.Count} subtitles");
            result.Note("cuts " + string.Join(" ", cuts.Select(pair => pair.Key + "@" + pair.Value)));
        }
        result.Data["beats"] = beats;
        foreach (var (name, beat) in beats)
            result.Note($"{name} {beat.S("actor")} {beat.S("action")} [{beat.I("start")},{beat.I("end")}) peak={beat.I("peak")}");
        for (int i = 0; i < result.Summary.Count; i++)
            if (result.Summary[i].Length > 190) result.Summary[i] = result.Summary[i][..179] + " … (--json)";
        return result;
    }

    /// Check, measure, compile or preview the scene written in Lua.
    public static Result Run(Context ctx)
    {
        if (ctx.Arguments is [_, "rehearse" or "eyes" or "where" or "levels" or "trial", ..]) return DirectViews.Run(ctx);
        var args = ctx.Parse("dry-run timing detach","wait");
        if (args.Words is ["actions"]) return Actions(ctx);
        args.Require(2, 3);
        int n = ctx.Production(args[0]);
        Contracts.Validate(ctx,n);
        var mode = args[1];
        string key = args.Count == 3 ? args[2] : "";
        if (args.Has("timing") && mode != "takes") throw Failure.Usage($"--timing does not go with {mode}");
        if (mode is "takes" or "take")
        {
            if (mode == "take" ? !Directions.Identifier(key) : key.Length != 0) throw Failure.Usage("Supply one ID for take only");
            string reader = $"gia direct {n} {mode}"+(key!="" ? " "+key : args.Has("timing") ? " --timing" : "");
            var pending=Jobs.AwaitAudition(ctx,n,args,reader);
            if (pending!=null) return pending;
            return Jobs.Beside(ctx,n,args.Has("timing") ? "timing" : mode,
                () => Voicebank.Inspect(ctx,mode == "take" ? key : null,args.Has("timing")));
        }
        if (mode is "preview" or "compile")
        {
            if (mode=="preview" ? !Directions.Identifier(key) : key!="") throw Failure.Usage("Give one ID for preview only");
            if (!Jobs.Worker) return Jobs.Run(ctx,n,Jobs.Join(args.Words.Skip(1)),["direct",n.ToString(),..args.Words.Skip(1)],args);
        }
        if (mode is "preview" or "compile") BatchStory.Before(ctx,n,false);
        if (mode=="preview") return RenderCut.Preview(ctx,key,Resources.Cancel);
        if (mode == "geometry") return int.TryParse(key,out var frame) ? Play.Geometry(ctx,frame) : throw Failure.Usage("Supply one frame number");
        if (mode is not ("check" or "compile" or "shot" or "actor"))
            throw Failure.Usage("Choose actions, check, compile, shot, actor, geometry or preview");
        if ((mode is "shot" or "actor") != (key != "") || key != "" && !Directions.Identifier(key))
            throw Failure.Usage("Supply one ID for shot or actor");
        if (!File.Exists(Files.Inside(ctx.Film, "scene.lua")))
            throw Failure.Refuse($"films/{ctx.Episode}/scene.lua is missing, put back its last version from Git");
        if (mode == "compile" && args.Has("dry-run")) return new Result().Note($"dry-run: would compile films/{ctx.Episode}");
        var film = Directed.Compile(ctx, mode == "compile");
        var result = Inspect(film, mode, key);
        if (mode == "compile") result.Artifacts["compile"] = Files.Inside(ctx.Out, "direction.json");
        return result;
    }
}
