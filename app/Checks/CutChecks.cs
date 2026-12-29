using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static class CutChecks
{
    /// Compare absolute frame ranges and reserve shared inputs for changes that can affect every shot.
    public static JsonObject Fingerprint(Context ctx, Performance show, JsonObject receipt, SubtitleTrack track)
    {
        var board = show.Plan.Board;
        var animation = show.Animation;
        var local = new HashSet<string>(["scene.lua","sound.lua","script.md","out/checks/night/options.json","out/take-decisions.json"]);
        var inputs = receipt.O("inputs").Where(row =>
            !local.Contains(Path.IsPathRooted(row.Key) ? Path.GetRelativePath(ctx.Film,row.Key) : row.Key)
            && !row.Key.StartsWith("library/music/",StringComparison.Ordinal)).ToDictionary();
        string Digest(params object?[] values) => Directed.Digest(Directed.Encode(values));
        string common = Digest(inputs,receipt["tooling"],animation.Columns,board["stage"],board["moments"]);
        var shots = new JsonObject();
        foreach (var shot in board.A("shots").Select(Data.Obj))
        {
            int a = shot.I("start"), b = shot.I("end");
            object[] rows = [animation.Actors.ToDictionary(k => k.Key,k => k.Value[a..b]),
                             animation.Silent.ToDictionary(k => k.Key,k => k.Value[a..b])];
            var masks = track.Cues.Where(c => a < c.End && c.Start < b).Select(c => new object[] {c.Start,c.End,c.Box.Bounds});
            var beats = show.Plan.Beats.Where(pair => a < pair.Value.Obj().I("end") && pair.Value.Obj().I("start") < b).ToDictionary();
            shots[shot.S("id")] = Digest(shot,show.Cameras[a..b].Select(c => c.Json()),rows,masks,beats);
        }
        return new() { ["common"] = common, ["shots"] = shots };
    }

    public static string[] Changed(JsonObject? previous, JsonObject now)
    {
        if (previous is not { Count: > 0 }) return [];
        var before = previous.O("shots");
        List<string> edits = [], others = [];
        foreach (var (key, value) in now.O("shots"))
            (before.S(key) == value.Str() ? others : edits).Add(key);
        if (previous.S("common") != now.S("common")) edits.AddRange(others);
        return edits.ToArray();
    }

    static bool Unavailable(Exception e) => e is IOException or UnauthorizedAccessException or JsonException or Failure or InvalidOperationException;

    /// Keep the last checked picture across failed renders of the same mode.
    public static (JsonObject Now, string[]? Shots) Plan(Context ctx, Performance show)
    {
        JsonObject? previous;
        try
        {
            previous = Files.Load(Files.Inside(ctx.Out,"work/last-picture.json")).Obj();
            if (previous["shots"] is not JsonObject shots || previous.S("common").Length == 0 ||
                !shots.All(k => k.Value.IsString()) || !previous["direction"].IsString()) previous = null;
        }
        catch (Exception e) when (Unavailable(e)) { previous = null; }
        string receipt = Files.Inside(ctx.Out,"direction.json");
        string direction = Files.Sha(receipt);
        if (previous?.S("direction") == direction && !Kept.Fresh) return (previous,null);
        var now = Fingerprint(ctx,show,Files.Load(receipt).Obj(),Subtitles.Load(ctx.Out));
        now["direction"] = direction;
        if (previous == null)
        {
            try
            {
                var checks = Files.Load(Cut.At(ctx,"workprint").FileAt("checks/checks.json")).Obj();
                if (checks.S("status") == "pass" && checks.S("full_decode") == "pass")
                    return (now,now.O("shots").Keys().ToArray());
            }
            catch (Exception e) when (Unavailable(e)) {}
        }
        return (now,Changed(previous,now));
    }

    /// Advance the edit history only when the exact new movie passed decoding.
    public static void Remember(Context ctx, JsonObject now, string dest, string path)
    {
        try
        {
            var render = Files.Load(Files.Inside(ctx.Out,dest,"render.json")).Obj();
            string report = Path.GetFileName(path) == "candidate.mp4" ? "checks.json" : "checks/checks.json";
            var checks = Files.Load(Files.Inside(ctx.Out,dest,report)).Obj();
            if (render["direction"].Str() == now["direction"].Str() && checks.S("status") == "pass" &&
                checks.S("full_decode") == "pass" && checks.S("sha256") == render.S("movie") &&
                render.S("movie") == Files.Sha(Files.Inside(ctx.Out,path)))
                Directed.Publish(Files.Inside(ctx.Out,"work"),new Dictionary<string,byte[]> { ["last-picture.json"] = Directed.Encode(now) });
        }
        catch (Exception e) when (Unavailable(e)) {}
    }

    /// Check every adjacent picture in long shots, excluding cuts, gaps and either frame's subtitles.
    public static void Jumps(int episode, IReadOnlyList<JsonObject> cut, IEnumerable<(int Frame,byte[] Image)> pictures,
        int width, int height, Func<int,bool[]> mask)
    {
        byte[]? last = null;
        bool[]? covered = null;
        int previous = -2, first = -1, end = -1;
        foreach (var (f, image) in pictures)
        {
            byte[] y = Stillness.Luma(image,width,height);
            bool[] hidden = mask(f);
            bool jump = false;
            if (previous == f-1 && f != cut[f].I("start"))
            {
                for (int i = 0; i < hidden.Length; i++) covered![i] |= hidden[i];
                jump = Stillness.Motion(last!,y,covered!) > Stillness.Jump;
            }
            if (jump)
            {
                if (first < 0) first = f;
                end = f;
            }
            else if (first >= 0) break;
            (previous,last,covered) = (f,y,hidden);
        }
        if (first < 0) return;
        string key = cut[first].S("id");
        throw new Failure($"large_changes {key}: the picture jumps inside the shot, frames {first} to {end}. See gia direct {episode} rehearse {key} --motion");
    }

    public static void Jumps(Play play, SubtitleTrack track, IReadOnlyList<string> shots, CancellationToken cancel = default)
    {
        var byId = play.Shots.ToDictionary(s => s.S("id"));
        int[] frames = shots.Select(key => byId[key]).SelectMany(s => Enumerable.Range(s.I("start"),s.I("end")-s.I("start"))).ToArray();
        if (frames.Length == 0) return;
        var pictures = Movie.Studio(play.Context,play.Show,frames,360,0,cancel:cancel);
        Jumps(play.Context.Episode!.Value,play.Cut,pictures,360,640,f => track.Hidden(f,Stillness.Height,Stillness.Width));
    }

    public static void Run(Play play, IReadOnlyList<string>? shots, CancellationToken cancel = default)
    {
        cancel.ThrowIfCancellationRequested();
        var track = Subtitles.Load(play.Context.Out);
        Screening.CheckMouths(play,track,cancel);
        cancel.ThrowIfCancellationRequested();
        if (shots is {Count: > 0}) Jumps(play,track,shots,cancel);
    }
}
