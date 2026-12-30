using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Packet
{
    static readonly Dictionary<string,string> Terms = new()
    {
        ["LUFS"]="loudness",["dBTP"]="peak",["max_lag_samples"]="sync lag",["min_correlation"]="sync match",
        ["zero_motion_noncut_frames"]="still frames",["internal_width"]="render width",["map_taps"]="map samples"
    };

    static string Join(IEnumerable<string> phrases,string empty = "")
    {
        string words = string.Join(", ",phrases);
        return words.Length == 0 ? empty : words;
    }

    static string Numbers(string[] values,int width=12) =>
        Join(values.Take(width))+(values.Length > width ? $" and {values.Length-width} more" : "");
    static string Frames(JsonArray values) => Numbers(values.Select(f => f.Int().ToString()).ToArray());
    static string Stretches(JsonArray on) => Numbers(on.Select(r => r.Arr())
        .Select(pair => pair[0].Int() == pair[1].Int() ? pair[0]!.ToString() : $"{pair[0]} to {pair[1]}").ToArray(),4);

    static string Pair(JsonObject row)
    {
        double depth = 1000*row.A("allow")[1].Num();
        string allowed = depth == 0 ? "" : $", up to {depth:g6} mm allowed";
        return $"{row.S("first")} and {row.S("second")} (frames {Stretches(row.A("on"))}{allowed})";
    }

    static string Beside(JsonObject facts)
    {
        if (facts["part"] == null) return $"No released film to compare with, {facts.S("why")}.";
        string moved = Join(facts.O("difference").Where(p => Math.Abs(p.Value.Num()) >= .001)
            .Select(p => $"{Terms[p.Key]} {(p.Value.Num()>0 ? "+" : "")}{p.Value.Num():g6}"),"the same measurements");
        return $"Beside Part {facts.I("part")}, {facts.S("why")}: {moved}.";
    }

    static string Since(JsonObject? old,int total)
    {
        if (old == null) return "No earlier candidate was kept for this film.";
        if (old.ContainsKey("unknown")) return $"The change since the last cut could not be measured, {old.S("unknown")}.";
        var ids = old.A("changed_shots").Strings();
        string shots = ids.Length > 8 ? $"{ids.Length} of {total} shots" : ids.Length == 0 ? "no shot" : "shots "+Join(ids);
        string audio = old.B("audio_changed") ? "the sound changed" : "the sound is the same";
        return $"Since the last cut, {old.S("sha256")[..12]}: {old.I("changed_frames")} frames differ in {shots}, {audio}.";
    }

    static IEnumerable<string> Covered(JsonObject facts)
    {
        var clear = facts.O("clearance");
        string ground = clear["floor"].IsString() && clear.S("floor") == "function" ? "from checks.floor" :
            $"at {clear["floor"]?.Num() ?? 0:g6} m";
        var matched = facts.A("matched");
        yield return $"{matched.Count} frames of the movie matched a fresh render: {Frames(matched)}.";
        foreach (var row in facts.A("held").Select(Data.Obj))
            yield return $"{row.S("shot")} holds still on purpose from frame {row.I("start")} to {row.I("end")}: {row.S("why").TrimEnd('.')}.";
        if (facts.A("still").Count > 0)
            yield return "Still stretches compared with fresh renders, which are just as still: "+
                Join(facts.A("still").Select(Data.Obj).Select(r => $"{r.S("shot")} {r.I("start")} to {r.I("end")}"))+".";
        if (facts.I("subtitles") > 0)
            yield return $"All {facts.I("subtitles")} subtitles were read back from the movie on every one of their frames.";
        yield return $"{facts.I("poses")} poses were opened in Blender.";
        yield return "Eyes were measured in "+Join(facts.A("eyes").Select(Data.Obj)
            .Select(r => $"{r.S("shot")} ({r.S("who","one person")}, {r.I("frames")} frames)"),"no shot")+".";
        foreach (var row in facts.A("sights").Select(Data.Obj))
            yield return $"{row.S("actor")} looks at {row.S("at")}, at most {row.N("worst"):g6} degrees off with "+
                $"{row.N("limit"):g6} allowed, on frames {Frames(row.A("frames"))}.";
        yield return "Lips were compared with the sound for "+Join(facts.O("lips").Keys(),"no line")+".";
        if (clear.O("figures").Count > 0)
            yield return $"Feet, seams and mesh faults were measured with the ground {ground}: "+
                Join(clear.O("figures").Select(p => $"{p.Key} (frames {Stretches(p.Value.Arr())})"))+".";
        if (clear.A("pairs").Count > 0)
            yield return "Pairs checked for passing through each other: "+Numbers(clear.A("pairs").Select(Data.Obj).Select(Pair).ToArray())+".";
    }

    [GeneratedRegex(@"\btest_\w+")]
    private static partial Regex Substitutes();

    static IEnumerable<string> Uncovered(JsonObject facts,string[] passed)
    {
        foreach (var (shot,why) in facts.O("unseen_faces"))
            yield return $"No face to check in {shot}: {why.Str().TrimEnd('.')}.";
        foreach (var (key,words) in new[] { ("covered_lips","Lips behind a subtitle, so not compared"),
            ("covered_eyes","Eyes behind a subtitle, so not measured"), ("offscreen_lines","Spoken off screen, so no lips to compare") })
            if (facts.A(key).Count > 0) yield return words+": "+Join(facts.A(key).Strings())+".";
        foreach (var (shot,cast) in facts.O("unwatched_eyes"))
            yield return $"Nobody's eyes were measured in {shot}, which shows {string.Join(" and ",cast.Strings())}. "+
                "principal in checks.lua names whose to check.";
        if (facts.A("sights").Count == 0) yield return "No gaze samples were recorded against a target.";
        foreach (var (who,why) in facts.O("clearance").O("not_measured"))
        {
            string terms = string.Concat(Substitutes().Matches(why.Str()).Select(m =>
                $". {m.Value} {(passed.Contains(m.Value) ? "passed on this movie" : "did not run")}"));
            yield return $"{who} was left out of the check of feet and seams: {why.Str().TrimEnd('.')}{terms}.";
        }
        if (facts.O("clearance").A("pairs").Count == 0) yield return "No pairs were checked for crossings.";
        yield return "Performance, humour, pacing, music and story are judgments. No check makes them.";
        yield return "Automatic gaze and reach checks sample visible frames. A wrist on target cannot prove fingertip contact.";
        yield return "A sweep can check different pairs on different frames. A steady grip is sampled every 15 frames. "+
            "Check critical handoffs and landings on the exact frame.";
    }

    static IEnumerable<string> Earlier(JsonObject history)
    {
        var settled = history.A("settled");
        if (settled.Count > 12) yield return $"{settled.Count-12} older ones are in out/checks/{Attempts.Name}.";
        foreach (var row in settled.TakeLast(12).Select(Data.Obj))
        {
            int first = row.I("first"),last = row.I("last");
            string when = first == last ? $"Round {last}" : $"Rounds {first} to {last}";
            string which = row.S("movie").Length > 0 ? ", movie "+row.S("movie")[..12] :
                row.S("commit").Length > 0 ? ", commit "+row.S("commit")[..7] : "";
            yield return $"{when}{which}: {row.S("what").TrimEnd('.')}. {row.S("how")}";
        }
    }

    static string Own(JsonObject checks)
    {
        string parts = Join(new[] {("tests","tests"),("rules","rule files"),("hooks","hooks in checks.lua")}
            .Where(t => checks.A(t.Item1).Count > 0).Select(t => t.Item2+" "+Join(checks.A(t.Item1).Strings())));
        return parts.Length == 0 ? "This film adds no checks of its own." : "This film adds its own "+parts+".";
    }

    static string Speech(JsonObject row)
    {
        string heard = row.S("heard").Length > 0 ? $", heard as \"{row.S("heard")}\"" : "";
        return $"{row.S("id")}: \"{row.S("text")}\"{heard} ({Join(row.A("reasons").Strings())})";
    }

    static string Warning(JsonObject row) => $"{row.S("check")}: {row.S("message")}";

    /// Generate the readable record solely from the captured measurements and coverage.
    public static string Render(JsonObject data)
    {
        var film = data["candidate"].Obj();
        var proof = data["evidence"].Obj();
        var sound = data["measurements"].Obj();
        var history = data["history"].Obj();
        var heard = data["listening"].Obj();
        var passed = proof["passed"].Strings();
        string title = data.S("title");
        static IEnumerable<string> Bullets(IEnumerable<string> rows,string empty) => rows.Select(s => "- "+s).DefaultIfEmpty(empty);
        List<string> lines = [
            $"# Part {data.I("episode")} • {(title.Length == 0 ? "no title yet" : title)} • review packet","",
            "GIA wrote this page from the checked movie. Do not edit it.",
            "The filmmaker's own view is in notes.md, under the same SHA-256.","",
            "## The movie",$"`{film.S("path")}`",$"SHA-256 `{film.S("sha256")}`",
            $"{film.I("frames")} frames, {film.N("seconds"):F3} seconds, {film.I("shots")} shots, "+
                $"{film.I("lines")} spoken lines, {film["bytes"]} bytes","",
            "## Checks",$"{passed.Length} passed on this exact movie, {proof.S("verified")}: {Join(passed)}.",Own(proof.O("own"))
        ];
        if (proof.O("skipped").Count > 0)
            lines.Add("Not run: "+Join(proof.O("skipped").Select(p => $"{p.Key} ({p.Value})"))+".");
        lines.AddRange([
            $"Sound {sound.N("LUFS"):g6} LUFS, peak {sound.N("dBTP"):g6} dBTP, picture and sound apart by at most {sound.I("max_lag_samples")} samples.","",
            "## Beside other cuts",Beside(data["comparison"].Obj()),Since(data["previous"]?.Obj(),film.I("shots")),"",
            "## Still open",..Bullets(data["warnings"].Arr().Select(Data.Obj).Select(Warning),"The checks left no warnings."),"",
            "## Lines to listen to",..Bullets(data["speech"].Arr().Select(Data.Obj).Select(Speech),"The transcription found nothing to question."),
            "","## What the listener said",Hearing.Limits,
            ..Bullets(heard.A("answers").Strings(),"Nobody asked it about this movie.")
        ]);
        if (heard.A("never").Count > 0) lines.Add("Never asked about by name: "+Join(heard.A("never").Strings())+".");
        lines.AddRange([
            "","## What the checks looked at",..Bullets(Covered(data["coverage"].Obj()),""),"",
            "## What they did not",..Bullets(Uncovered(data.O("coverage"),passed),""),"",
            "## Found earlier and settled since",$"On record: {Attempts.Count(history.I("rounds"))}.",
            ..Bullets(Earlier(history),"None of them found anything that is gone now.")
        ]);
        if (data["batch_reference"] is JsonObject pins)
            lines.AddRange(["","## Production reference",BatchReference.Describe(pins)]);
        return string.Join('\n',lines)+"\n";
    }

    public static string[] Brief(Context ctx,JsonObject data)
    {
        var film = data.O("candidate");
        int n = data.I("episode");
        var proof = data.O("evidence");
        var sound = data.O("measurements");
        List<string> lines = [
            $"Part {n} • {film.S("path")}",$"SHA-256 {film.S("sha256")}",
            $"{film.I("frames")} frames, {film.N("seconds"):F3} s, {film.I("shots")} shots, {film.I("lines")} lines • "+
            $"{proof.A("passed").Count} checks passed {proof.S("verified")}",
            $"{sound.N("LUFS"):g6} LUFS, {sound.N("dBTP"):g6} dBTP • "+Beside(data.O("comparison")),
            Since(data["previous"]?.Obj(),film.I("shots"))
        ];
        lines.AddRange(data.A("warnings").Take(3).Select(row => "Still open • "+Warning(row.Obj())).Select(s => s[..Math.Min(s.Length,200)]));
        if (data.A("speech").Count > 0)
        {
            string ids = Join(data.A("speech").Select(r => r.Obj().S("id")));
            lines.Add($"gia review {n} --speech to hear "+ids[..Math.Min(ids.Length,160)]);
        }
        lines.AddRange(Problems(ctx,n,film.S("sha256")).Select(p => "Missing • "+p.Message));
        lines.Add($"Packet films/{n}/out/checks/{Page}");
        return lines.ToArray();
    }
}
