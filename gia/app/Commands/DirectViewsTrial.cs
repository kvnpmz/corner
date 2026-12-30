using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class DirectViews
{
    private sealed record Finding(string Name, JsonArray Rows, string? Error);

    private static bool Expected(Exception error) => error is Failure or InvalidDataException or
        ArgumentException or IndexOutOfRangeException or InvalidOperationException or KeyNotFoundException;

    private static Finding Attempt(string name, Func<JsonArray> check)
    {
        try { return new(name,check(),null); }
        catch (Exception error) when (Expected(error)) { return new(name,[],error.Message); }
    }

    private static string[] Misses(JsonObject[] sights) =>
        sights.Where(row => row.N("angle") >= row.N("limit"))
            .GroupBy(row => (Actor:row.S("actor"), Target:row.S("at"), Limit:row.N("limit")))
            .Select(group =>
            {
                var worst = group.MaxBy(row => row.N("angle"))!;
                return $"eyelines: {group.Key.Actor} looks past {group.Key.Target} on frames {group.First().I("frame")} " +
                    $"to {group.Last().I("frame")}, worst {worst.N("angle"):F1} degrees at {worst.I("frame")}, limit {Number(group.Key.Limit)}";
            }).ToArray();

    /// Inspect blocking and gather independent problems without rendering pictures or reading the mix.
    public static JsonObject Trial(Play play, SubtitleTrack track, string? spec = null, bool current = true)
    {
        int[]? frames = string.IsNullOrEmpty(spec) ? null : Selections.Choose(spec,play.Frames,Selections.Names(play.Show.Plan));
        var wanted = (frames ?? Enumerable.Range(0,play.Frames)).ToHashSet();
        var hidden = Eyes.Keys(play.Checks,"hidden");
        var shots = play.Shots.Where(shot => !hidden.Contains(shot.S("id")) &&
            wanted.Any(f => f >= shot.I("start") && f < shot.I("end"))).ToArray();
        var calls = new List<Func<Play,Finding>>
        {
            live => Attempt("story",() => { Production.Story(live); return []; }),
            live => Attempt("eyelines",() => Screening.Aims(live)),
            live => Attempt("subtitles",() => Screening.Covered(live,track,hidden:hidden))
        };
        foreach (var shot in shots)
            calls.Add(live => Attempt("faces",() => { Eyes.Opened(live,shot); return []; }));
        var jobs = Enumerable.Range(0,calls.Count).ToArray();
        int workers = Capacity.Count(play.Context,jobs.Length);
        Finding[] answers;
        using (var queue = new PipelineWorkers<Finding>(jobs,workers < 2 ? 0 : workers,() =>
        {
            var worker = new Play(play.Context,play.Show);
            return (i => calls[i](worker),worker);
        })) answers = queue.Read().ToArray();

        var failed = answers.Where(answer => answer.Error != null).Select(a => $"{a.Name}: {a.Error}").ToList();
        var sights = answers[1].Rows.Select(Data.Obj).Where(r => wanted.Contains(r.I("frame"))).ToArray();
        failed.AddRange(Misses(sights));
        var names = shots.Select(shot => shot.S("id")).ToHashSet();
        var advice = new List<string>();
        foreach (var row in answers[2].Rows.Select(Data.Obj).Where(r => names.Contains(r.S("shot"))))
        {
            string cure = row["place"] == null ? "no height is free there" : $"\"subtitles\": {row["place"]} on that shot frees it";
            advice.Add($"a subtitle covers {row.S("actor")}'s face in {row.S("shot")} at frame {row.I("frame")}, {cure}");
        }
        var done = new List<string> { $"{sights.Length} eyeline samples",$"{shots.Length} shots with every face in view" };
        try
        {
            var (report,warnings) = Clearance.Survey(play,frames);
            failed.AddRange(MeshChecks.Cases(report).Select(item => "clearance: "+item.Obj().S("text")));
            advice.AddRange(warnings);
            done.Add($"{report.I("pairs")} pair checks across {report.I("frames")} frames");
        }
        catch (Exception error) when (Expected(error)) { failed.Add("clearance: "+error.Message); }
        done.Add("automatic gaze, reach and steady grips are sampled");
        return Object(new { failed,advice,@checked=done,current });
    }

    private static Result Trial(Context ctx, string spec)
    {
        var (show,current) = Rehearsal.Scene(ctx);
        using var play = new Play(ctx,show);
        var answer = Trial(play,new SubtitleTrack(show.Captions,show.Plan.Board.A("shots")),spec,current);
        var failed = answer.A("failed").Strings();
        var warnings = answer.A("advice").Strings();
        const int room = 20;
        var lines = failed.Select(line => "FAIL "+line).Concat(warnings.Select(line => "WARN "+line)).ToList();
        if (lines.Count > room)
        {
            int rest = lines.Count-room;
            lines.RemoveRange(room,rest);
            lines.Add($"{rest} more in --json");
        }
        lines.Add((lines.Count == 0 ? "PASS " : "Checked ") + string.Join(", ",answer.A("checked").Strings()));
        var result = Answer(answer,room+4);
        result.Code = failed.Length == 0 ? 0 : 1;
        result.Token = failed.Length == 0 ? "ok" : "fail";
        result.Errors.AddRange(failed);
        foreach (var line in lines)
        {
            var words = line.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
            string text = string.Join(" ",words);
            if (text.Length > 260)
            {
                int stop = text.LastIndexOf(' ',254);
                text = stop <= 0 ? "[...]" : text[..stop]+" [...]";
            }
            result.Note(text);
        }
        if (!current) result.Note(Stale);
        return result;
    }
}
