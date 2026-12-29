using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed record CameraRow(string Shot, Vec Eye, Vec Aim, double Fov)
{
    public JsonArray Json() => new(Shot, Eye.X, Eye.Y, Eye.Z, Aim.X, Aim.Y, Aim.Z, Fov);
    public double[] Values() => [Eye.X, Eye.Y, Eye.Z, Aim.X, Aim.Y, Aim.Z, Fov];
    public static CameraRow Read(JsonArray row) =>
        new(row[0].Str(), new(row[1].Num(), row[2].Num(), row[3].Num()), new(row[4].Num(), row[5].Num(), row[6].Num()), row[7].Num());
}

public static partial class Directions
{
    static void Attached(JsonObject move, HashSet<string> known, string where)
    {
        Require(!(move.ContainsKey("with") && move.ContainsKey("follow")), where, "choose with or follow");
        foreach (var way in new[] { "with", "follow" })
        {
            if (!move.ContainsKey(way)) continue;
            Require(move[way].IsString(), where, $"{way} takes a named prop, mark, person or part of one");
            Acting.Place(move[way], known, where);
        }
        Require(move.ContainsKey("follow") || !(move.ContainsKey("share") || move.ContainsKey("steady")), where, "share and steady belong to follow");
        Require(move.N("share", 1) is >= 0 and <= 1, where, "share runs from 0 to 1");
        Require(move.I("steady") is >= 0 and <= 90, where, "give steady in whole frames, up to 90");
    }

    static void CameraMoves(ScenePlan plan)
    {
        var cameras = plan.Setup.Scene.O("cameras");
        foreach (var raw in plan.Board.A("shots"))
        {
            var shot = raw.Obj();
            if (cameras[shot.S("camera")] is not JsonObject move || !move.Keys().Any(k => k is "at" or "until" or "over")) continue;
            var name = $"{shot.S("id")} camera {shot.S("camera")}";
            Require(move.ContainsKey("to"), name, "give the move a destination with to");
            int a = shot.I("start"), b = shot.I("end");
            int first = move.ContainsKey("at") ? When(plan, move["at"]) : a;
            int last = move.ContainsKey("until") ? When(plan, move["until"]) : b-1;
            if (move.ContainsKey("over"))
            {
                int over = move.I("over");
                Require(over > 0, name, "give over in positive whole frames");
                Require(!move.ContainsKey("at") || !move.ContainsKey("until"), name, "choose at and until, or one of them with over");
                if (move.ContainsKey("until")) first = checked(last - over);
                else last = checked(first + over);
            }
            if (first < a || first >= last || last >= b) throw new EditBoundsError($"{name}: keep both pictures of the move {first}..{last} inside {a}..{b-1}");
            shot["move"] = Data.Node(new { first, last });
        }
    }

    /// Sample a lens on the first and last pictures of its shot or its explicit movement.
    public static CameraRow[] CameraFrames(ScenePlan plan, IFilmHooks? hooks = null, Func<string, int, (Vec At, Mat Turn)>? spot = null)
    {
        var frames = new CameraRow[plan.Frames];
        foreach (var item in plan.Board.A("shots"))
        {
            var shot = item.Obj();
            var key = shot.S("camera");
            var id = shot.S("id");
            var label = $"{id} camera {key}";
            var camera = plan.Setup.Scene.O("cameras")[key];
            int a = shot.I("start"), b = shot.I("end");
            void Set(int f, double[] row)
            {
                Require(row.Length == 7 && row.All(double.IsFinite) && row[6] is > 0 and < 180, label, $"fix position, aim or lens at {f}");
                var eye = new Vec(row.AsSpan(0, 3));
                var aim = new Vec(row.AsSpan(3, 3));
                Require((eye - aim).Length > 1e-6 && (eye.X != aim.X || eye.Z != aim.Z), label, $"fix position, aim or lens at {f}");
                frames[f] = new(id, eye, aim, row[6]);
            }
            if (camera.IsString() && camera.Str() is "lua" or "python")
            {
                Require(hooks != null, label, "define scene.camera(frame, shot)");
                for (int f = a; f < b; f++) Set(f, hooks.Camera(f, shot));
                continue;
            }
            var move = camera is JsonArray ? new JsonObject { ["from"] = camera.DeepClone() } : camera.Obj();
            Fields(move, "from to curve at until over with follow share steady", label);
            var span = shot.O("move");
            int first = span.I("first", a), last = span.I("last", b - 1);
            var start = move["from"].Doubles();
            var end = move.ContainsKey("to") ? move["to"].Doubles() : start;
            Require(start.Length == 7 && end.Length == 7, label, "supply [x,y,z, aimX,aimY,aimZ, fov]");
            var curve = move.S("curve", "ease");
            Require(curve is "linear" or "ease", label, "choose linear or ease");
            var rows = new double[b-a][];
            for (int f = a; f < b; f++)
            {
                double t = Math.Clamp((double)(f-first) / Math.Max(1, last-first), 0, 1);
                rows[f-a] = Motion.Mix(start, end, curve == "linear" ? t : Motion.Ease(t));
            }
            if (move.ContainsKey("with") || move.ContainsKey("follow"))
            {
                Require(spot != null, label, "load body and prop positions for a carried camera");
                string name = move.S("with", move.S("follow"));
                if (plan.Setup.Actors.ContainsKey(name)) name += ".chest";
                var poses = Enumerable.Range(a, b-a).Select(f => spot(name, f)).ToArray();
                var path = move.ContainsKey("with") ? null : Motion.Steady(poses.Select(p => p.At).ToArray(), move.I("steady", 8));
                for (int i = 0; i < rows.Length; i++)
                {
                    var (at, turn) = poses[i];
                    var eye = new Vec(rows[i].AsSpan(0, 3));
                    var aim = new Vec(rows[i].AsSpan(3, 3));
                    if (path == null) { eye = turn * eye + at; aim = turn * aim + at; }
                    else
                    {
                        var gone = path[i] - poses[0].At;
                        eye += gone * move.N("share", 1);
                        aim += gone;
                    }
                    rows[i] = [eye.X, eye.Y, eye.Z, aim.X, aim.Y, aim.Z, rows[i][6]];
                }
            }
            for (int f = a; f < b; f++) Set(f, rows[f-a]);
        }
        return frames;
    }
}
