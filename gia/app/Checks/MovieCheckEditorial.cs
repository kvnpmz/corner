using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using static Gia.Directions;

namespace Gia;

public static partial class MovieCheck
{
    static void Need(bool ok,string detail)
    {
        if (!ok) throw new Failure(detail);
    }

    internal static int[][] Spans(bool[] mask)
    {
        var spans = new List<int[]>();
        for (int i = 0; i < mask.Length;)
        {
            if (!mask[i]) { i++; continue; }
            int first = i++;
            while (i < mask.Length && mask[i]) i++;
            spans.Add([first,i]);
        }
        return spans.ToArray();
    }

    static void Sources(MovieCheckInput input)
    {
        CheckLength(input.Count);
        Need(input.Board.I("fps",Fps) == Fps && input.Board.I("rate",Rate) == Rate,"Wrong edit clock");
        string story = Files.Inside(input.Context.Out,"storyboard");
        if (Directory.Exists(story))
            foreach (string file in Directory.EnumerateFiles(story))
                if (Path.GetFileName(file).Equals("storyboard.json",StringComparison.OrdinalIgnoreCase))
                    Need(JsonNode.DeepEquals(input.Board,Files.Load(Ratchet.Local(file))),"Stale storyboard");
        Need(input.Shots.Select(s => s["id"].Str()).Distinct().Count() == input.Shots.Length,"Duplicate shot ID");
        Need(input.Events.Select(e => e["id"].Str()).Distinct().Count() == input.Events.Length,"Duplicate performance ID");
        string approved = Files.Inside(input.Context.Out,"approved.json");
        if (File.Exists(approved))
        {
            var selected = input.Events.ToDictionary(e => e.S("id"),
                e => new[] { e["take"].Str(),e["path"].Str(),e["sha256"].Str() });
            Need(JsonNode.DeepEquals(Files.Load(Ratchet.Local(approved)),Data.Node(selected)),"Takes disagree with approval manifest");
        }
        Need(input.Cameras.All(row => row.Fov is > 0 and < 180 && (row.Eye-row.Aim).Length > 1e-6),"Invalid lens or aim");
        int jaw = Array.IndexOf(input.Columns,"jaw");
        foreach (var (actor,rows) in input.Actors)
        {
            Need(input.Columns.Length == rows[0].Length && input.Columns.Distinct().Count() == input.Columns.Length,
                $"{actor} animation columns");
            if (input.Art.TryGetValue(actor,out var art))
                Need(jaw >= 0 && rows.Zip(art).All(p => Math.Abs(p.First[jaw]-p.Second[0]) <= 1e-5+1e-5*Math.Abs(p.Second[0])),
                    $"{actor} jaw drift");
        }
    }

    static Dictionary<string,List<(string Shot,bool On)>> Coverage(MovieCheckInput input,List<string> silent)
    {
        var views = input.Events.ToDictionary(e => e.S("id"),_ => new List<(string,bool)>());
        int end = 0;
        foreach (var shot in input.Shots)
        {
            int a = shot["start"].Int(), b = shot["end"].Int();
            string key = shot.S("id");
            Need(a == end && a < b && b <= input.Count,$"Shot range discontinuity at {key}");
            end = b;
            Need(shot.I("duration",b-a) == b-a,$"Stale shot duration at {key}");
            Need(Enumerable.Range(a,b-a).All(f => input.Cameras[f].Shot == key),$"Camera ID mismatch at {key}");
            var present = input.Events.Where(e => a < e["end"].Int() && e["start"].Int() < b).ToArray();
            foreach (var (field,value) in new[] { ("lines","id"),("speakers","speaker") })
                Need(present.Select(e => e[value].Str()).Distinct().Order(StringComparer.Ordinal)
                    .SequenceEqual(shot[field].Strings().Order(StringComparer.Ordinal)),$"{field} disagree at {key}");
            var visible = shot["visible"].Strings().ToHashSet();
            if (shot.ContainsKey("offscreen"))
                Need(shot["offscreen"].Strings().ToHashSet().SetEquals(shot["speakers"].Strings().Except(visible)),
                    $"Offscreen list at {key}");
            if (present.Length == 0) silent.Add(key);
            foreach (var line in present)
            {
                bool on = visible.Contains(line.S("speaker"));
                Need(!on || input.Actors.ContainsKey(line.S("speaker")),$"Missing visible speaker curves at {key}");
                views[line.S("id")].Add((key,on));
            }
        }
        Need(end == input.Count,"Incomplete shot coverage");
        return views;
    }

    static void LockedRecording(Context ctx,JsonObject line)
    {
        string relative = line["path"].Str(), key = line.S("id");
        Need(Path.GetDirectoryName(relative) == "library/vo/cache" && Path.GetExtension(relative) == ".wav",$"Missing take for {key}");
        string path = ctx.PathTo(relative);
        if (!File.Exists(path)) path = Files.Inside(ctx.Settings.Text("paths.corner"),relative);
        Need(Files.Regular(path),$"Missing take for {key}");
        if (line.ContainsKey("sha256")) Need(Files.Sha(path) == line.S("sha256"),$"Stale take for {key}");
    }

    static string Csv(string s) => s.IndexOfAny([',','"','\r','\n']) < 0 ? s : "\"" + s.Replace("\"","\"\"") + "\"";
    static string Decimal(double x)
    {
        string value = x.ToString("R",CultureInfo.InvariantCulture).Replace('E','e');
        return value.Contains('.') || value.Contains('e') ? value : value + ".0";
    }

    /// Cross-check every cut, speaking turn and sample boundary against the original approved recording.
    internal static JsonObject Editorial(MovieCheckInput input)
    {
        Sources(input);
        var silent = new List<string>();
        var views = Coverage(input,silent);
        var masks = input.Art.Keys.ToDictionary(k => k,_ => new bool[input.Count]);
        var cast = new Dictionary<string,string>();
        var gaps = new List<double>();
        var overlaps = new List<string>();
        var csv = new StringBuilder("line,speaker,voice,start,end,startSample,endSample,gapBeforeSec,maxJaw,coverage\r\n");
        int last = 0, previous = 0;
        for (int i = 0; i < input.Events.Length; i++)
        {
            input.Cancel.ThrowIfCancellationRequested();
            var line = input.Events[i];
            string id = line.S("id"), actor = line.S("speaker"), voice = line["voice"].Str();
            int a = line["start"].Int(), b = line["end"].Int();
            long begin = line.I("startSample",a*Spf), finish = begin+line["samples"].Int();
            Need(a >= 0 && a < b && b <= input.Count && begin >= 0 && begin / Spf == a && begin < finish
                && (finish+Spf-1)/Spf == b && (!line.ContainsKey("endSample") || line["endSample"].Int() == finish),$"Clock at {id}");
            Need(masks.ContainsKey(actor) && views[id].Count > 0 && line.S("text").Trim().Length > 0,$"Unmapped performance {id}");
            Need(cast.TryAdd(actor,voice) || cast[actor] == voice,$"Inconsistent voice for {actor}");
            LockedRecording(input.Context,line);
            var jaw = input.Art[actor][a..b].Select(v => v[0]).ToArray();
            double peak = jaw.Max();
            Need(peak > .15 && (jaw.Length < 4 || peak-jaw.Min() > .05),$"Inactive line {id}");
            var mask = masks[actor].AsSpan(a,b-a);
            Need(!mask.Contains(true),$"Same-speaker overlap at {id}");
            mask.Fill(true);
            string gap = "";
            if (i > 0)
            {
                Need(begin >= last,$"Performance order at {id}");
                double seconds = (begin-previous)/(double)Rate;
                gaps.Add(seconds);
                gap = Decimal(seconds);
                if (seconds < 0)
                {
                    Need(line.B("overlap") || input.Events[i-1].B("overlap"),$"Undeclared interruption at {id}");
                    overlaps.Add(id);
                }
            }
            last = (int)begin;
            previous = (int)finish;
            string view = string.Join(' ',views[id].Select(v => v.Shot + (v.On ? "/on" : "/off")));
            csv.Append(Csv(id)).Append(',').Append(Csv(actor)).Append(',').Append(Csv(voice))
               .Append($",{a},{b},{begin},{finish},{gap},{Decimal(peak)},").Append(Csv(view)).Append("\r\n");
        }
        bool[] quiet = new bool[input.Count];
        Array.Fill(quiet,true);
        foreach (var (actor,active) in masks)
            for (int f = 0; f < active.Length; f++)
                if (active[f]) quiet[f] = false;
                else if (input.Art[actor][f][0] != 0) throw new Failure($"Dialogue jaw active outside takes for {actor}");
        Files.Write(input.Output("speech.csv"),csv.ToString());
        gaps.Sort();
        double[] percentiles = gaps.Count == 0 ? [] :
            [gaps[0],(gaps[(gaps.Count-1)/2]+gaps[gaps.Count/2])/2,gaps[^1]];
        return Data.Object(new
        {
            shots = input.Shots.Length, voices = input.Events.Length, cast,
            onscreen_curves = input.Actors.Keys, camera_frames = input.Count, silent_shots = silent,
            no_dialogue_ranges = Spans(quiet), overlaps,
            offscreen_lines = views.Where(p => p.Value.Any(v => !v.On)).Select(p => p.Key),
            across_cuts = views.Where(p => p.Value.Count > 1).Select(p => p.Key),
            min_median_max_gap_seconds = percentiles.Select(x => Math.Round(x,5))
        });
    }
}
