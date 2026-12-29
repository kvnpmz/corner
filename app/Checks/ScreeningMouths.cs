using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    public const int MouthMin = 8;

    /// Count the same unobscured mouth projections on a proposed edit and a decoded movie.
    public sealed class Mouths
    {
        readonly IReadOnlyList<JsonObject> cut;
        readonly Func<string,int,(int X, int Y, double Talk)?> project;
        readonly Func<int,SubtitleBox,bool> covers;
        readonly Dictionary<string,HashSet<string>> shots = [];
        readonly HashSet<string> obscured = [];
        readonly Dictionary<string,List<(int Frame, string Actor)>> lines = [];
        readonly List<(string Key,string Actor)>[] frames;
        readonly Dictionary<string,int> count = [];

        public Mouths(Play play, SubtitleTrack track, Func<string,int,FaceMarks> face)
            : this(play.Show.Plan.Events, play.Cut, Eyes.Keys(play.Checks,"hidden"), (actor, f) =>
            {
                var a = face(actor, f);
                var point = Eyes.Project(play.Show.Cameras[f], a.Mouth);
                return point == null ? null : (point[0],point[1],a.Talk);
            }, track.Covers) {}

        public Mouths(JsonArray events, IReadOnlyList<JsonObject> cut, IReadOnlySet<string> hidden,
            Func<string,int,(int X, int Y, double Talk)?> project, Func<int,SubtitleBox,bool> covers)
        {
            (this.cut,this.project,this.covers) = (cut,project,covers);
            frames = Enumerable.Range(0, cut.Count).Select(_ => new List<(string,string)>()).ToArray();
            foreach (var e in events.Select(Data.Obj))
            {
                string key = e.S("id"), actor = e.S("speaker");
                count[key] = 0;
                for (int f = e.I("start"); f < e.I("end"); f++)
                {
                    var shot = cut[f];
                    string id = shot.S("id");
                    if (hidden.Contains(id) || !shot.A("visible").Strings().Contains(actor)) continue;
                    if (!shots.TryGetValue(key, out var names)) shots[key] = names = [];
                    if (!lines.TryGetValue(key, out var list)) lines[key] = list = [];
                    names.Add(id);
                    list.Add((f,actor));
                    frames[f].Add((key,actor));
                }
            }
        }

        (string Key, SubtitleBox Box, double Talk)? Sample(string key, string actor, int f)
        {
            var (x,y,talk) = project(actor, f) ??
                throw new Failure($"{key}: mouth in {cut[f].S("id")} at frame {f}: face outside view");
            int w = cut[f].A("visible").Count == 2 ? 62 : 66;
            SubtitleBox box = new(x-w,y-w/2,x+w,y+w/2);
            if (covers(f, box))
            {
                obscured.Add(key);
                return null;
            }
            count[key]++;
            return (key,box,talk);
        }

        public IEnumerable<(string Key, SubtitleBox Box, double Talk)> At(int f)
        {
            foreach (var (key,actor) in frames[f])
                if (Sample(key,actor,f) is { } row) yield return row;
        }

        public HashSet<string> Covered() => obscured.Where(k => count[k] < MouthMin).ToHashSet();

        public IEnumerable<string> Measured() => shots.Keys.Except(Covered()).Order(StringComparer.Ordinal);

        public void CheckLength(string key)
        {
            string names = string.Join(", ", shots[key].Order(StringComparer.Ordinal));
            int n = count[key];
            Require(n >= MouthMin, key, $"mouth in {names} visible for {n} frame{(n == 1 ? "" : "s")}, need {MouthMin}");
        }

        /// Check short appearances first and stop counting each line once it qualifies.
        public void Check() => Check(default);

        internal void Check(CancellationToken cancel)
        {
            foreach (var (key,list) in lines.OrderBy(kv => kv.Value.Count))
            {
                foreach (var (f,actor) in list)
                {
                    cancel.ThrowIfCancellationRequested();
                    Sample(key,actor,f);
                    if (count[key] >= MouthMin) break;
                }
                if (!obscured.Contains(key)) CheckLength(key);
            }
        }
    }

    public static void CheckMouths(Play play, SubtitleTrack track, CancellationToken cancel = default)
    {
        if (!Eyes.Custom(play,"check_mouth")) new Mouths(play,track,Faces(play)).Check(cancel);
    }
}
