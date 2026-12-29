using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Read the current blocking in metres and the delivered picture in pixels without a drawing context.
public static class Positions
{
    private static double[] Short(Vec v) => [Math.Round(v.X,3),Math.Round(v.Y,3),Math.Round(v.Z,3)];

    public static JsonArray Where(Play play, string spec, string[]? who = null, string[]? at = null, string[]? bones = null)
    {
        var rows = new JsonArray();
        var points = (at ?? []).Index().ToDictionary(pair => $"@{pair.Index+1}",
            pair => new Vec(Rehearsal.Numbers(pair.Item,3,"use --at X,Y,Z with the point to find")));
        var props = who?.Where(play.Crew.Props.ContainsKey).ToHashSet();
        var actors = who?.Where(k => !props!.Contains(k)).ToArray();
        foreach (int frame in Selections.Choose(spec,play.Frames,Selections.Names(play.Show.Plan)))
        {
            var lens = play.Show.Cameras[frame];
            string shot = play.Cut[frame].S("id");
            string[] visible = play.Cut[frame].A("visible").Strings();
            var seen = new Dictionary<string,FaceMarks>();
            var people = new Dictionary<string,Pose>();
            JsonObject Spot(Vec v) => Object(new { at = Short(v), px = Eyes.Project(lens,v) });
            foreach (string key in (actors ?? []).Concat(visible).Distinct())
            {
                try
                {
                    people[key] = play.Pose(key,frame);
                    seen[key] = Eyes.Face(play,key,frame,people[key]);
                }
                catch (Exception ex) when (ex is KeyNotFoundException or Failure) { }
            }
            foreach (string actor in actors ?? visible)
            {
                var pose = people.TryGetValue(actor,out var existing) ? existing : play.Pose(actor,frame);
                var row = Object(new { frame,shot,actor });
                if (seen.TryGetValue(actor,out var face))
                {
                    row["eyes"] = Node(Short(face.Centre));
                    row["px"] = Node(Eyes.Project(lens,face.Centre));
                    var looks = new JsonObject();
                    foreach (var (k,other) in seen)
                        if (k != actor) looks[k] = Math.Round(Eyes.Sightline(face,other.Centre),1);
                    foreach (var (k,point) in points) looks[k] = Math.Round(Eyes.Sightline(face,point),1);
                    row["looks"] = looks;
                }
                if (pose.P.ContainsKey("wrist.L"))
                    row["hands"] = new JsonObject { ["L"] = Spot(Hands.Grip(pose,"L")), ["R"] = Spot(Hands.Grip(pose,"R")) };
                var carries = new JsonObject();
                foreach (var (name,item) in pose.Items)
                    if (item is JsonArray { Count:2 } pair && pair[0] is JsonArray { Count:3 } xyz && xyz.All(Data.IsNumber)
                        && pair[1] is JsonArray { Count:3 } matrix && matrix.All(v => v is JsonArray { Count:3 }))
                        carries[name] = Spot(Vec.From(xyz));
                row["carries"] = carries;
                var joints = new JsonObject();
                foreach (string bone in bones ?? [])
                    if (pose.P.TryGetValue(bone,out var joint)) joints[bone] = Spot(joint);
                row["bones"] = joints;
                rows.Add(row);
            }
            foreach (var (point,value) in points) rows.Add(Node(new { frame,shot,point,px = Eyes.Project(lens,value) }));
            var places = play.Crew.Places(frame,props);
            if (places.Count != 0)
                rows.Add(Node(new { frame,shot,props = places.ToDictionary(p => p.Key,p => Spot(p.Value)) }));
        }
        return rows;
    }

    /// Compare speech with the rest of the premix under each requested line, action, shot or frame interval.
    public static JsonArray Levels(ScenePlan plan, string? spec, string directory, int? recordedFrames = null)
    {
        var known = Selections.Names(plan);
        var spans = new Dictionary<string,(int Start,int End)>();
        foreach (var line in plan.Events.Select(Data.Obj))
        {
            string key = line.S("id");
            known[key] = (line.I("start"),line.I("end"));
            if (string.IsNullOrEmpty(spec)) spans[key] = known[key];
        }
        if (!string.IsNullOrEmpty(spec))
        {
            foreach (string key in spec.Split(','))
            {
                if (!known.TryGetValue(key,out var span))
                {
                    var bounds = key.Split(':');
                    if (bounds.Length != 2 || !int.TryParse(bounds[0],out span.Start) || !int.TryParse(bounds[1],out span.End))
                    {
                        string options = string.Join(", ",known.Keys);
                        throw Failure.Usage($"choose lines, shots or START:END from {options[..Math.Min(150,options.Length)]}");
                    }
                }
                if (span.Start < 0 || span.Start >= span.End || span.End > plan.Frames)
                    throw Failure.Usage("expected START:END within the film");
                spans[key] = span;
            }
        }
        int samples = checked((recordedFrames ?? plan.Frames)*Sound.Spf);
        var stems = Mixer.Stems.Append("premix").ToDictionary(k => k,k => Wave.ReadLayer(Files.Inside(directory,k+".wav"),samples));
        var rows = new JsonArray();
        foreach (var (name,(start,end)) in spans)
        {
            int offset = start*Sound.Spf*2, stop = Math.Min(end*Sound.Spf*2,samples*2);
            Require(offset < stop,name,"this interval is outside the last mix, run gia build N prep");
            var row = Object(new { name,start,end });
            foreach (string key in Mixer.Stems) row[key] = Mixer.Db(stems[key].AsSpan(offset,stop-offset));
            var mix = stems["premix"];
            var speech = stems["dialogue"];
            var underneath = new float[stop-offset];
            double high = 1e-8;
            for (int i = offset; i < stop; i++)
            {
                underneath[i-offset] = mix[i]-speech[i];
                high = Math.Max(high,Math.Abs(mix[i]));
            }
            row["under"] = Mixer.Db(underneath);
            row["leads"] = Math.Round(row.N("dialogue")-row.N("under"),1);
            row["peak"] = Math.Round(20*Math.Log10(high),1);
            rows.Add(row);
        }
        return rows;
    }
}
