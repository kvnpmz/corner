using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Check edits on private copies while retaining the real takes for playback.
public sealed partial class SceneChecks
{
    private readonly Context ctx;
    private readonly JsonObject scene;
    private readonly JsonArray events;
    private readonly Dictionary<string,double[][]> art;
    private readonly ScenePlan original;
    private bool retained;

    public int Scenes { get; private set; }
    public int Variations { get; private set; }
    public int Unfit { get; private set; }
    public int Readbacks { get; private set; }

    public SceneChecks(Context ctx, Performance show)
    {
        this.ctx = ctx;
        scene = show.Plan.Setup.Scene.DeepClone().Obj();
        events = show.Plan.Events.DeepClone().Arr();
        art = show.Articulation;
        original = Directions.Resolve(scene,events,show.Plan.Setup.House,show.Plan.Columns);
    }

    private ScenePlan Resolve(JsonArray shifted) =>
        Directions.Resolve(scene,shifted,original.Setup.House,original.Columns);

    /// Move speech along with the take, holding the final articulation if the line grows.
    public (Dictionary<string,double[][]> Art,Dictionary<string,bool[]> Speaking) Mouths(JsonArray shifted, int frames)
    {
        var actors = original.Setup.Actors.Keys();
        var moved = actors.ToDictionary(k => k,_ => Animation.Rows(frames,4));
        var speaking = actors.ToDictionary(k => k,_ => new bool[frames]);
        Require(events.Count == shifted.Count,"takes","take order changed");
        foreach (var (old,line) in events.Select(Data.Obj).Zip(shifted.Select(Data.Obj)))
        {
            string actor = line.S("speaker"), id = line.S("id");
            int a = line.I("start"), b = line.I("end");
            Require(old.S("id") == id && old.S("speaker") == actor && moved.ContainsKey(actor),id,"take order changed");
            Require(a >= 0 && a < b && b <= frames,id,"take outside the new edit");
            Require(!speaking[actor].AsSpan(a,b-a).Contains(true),id,"same-speaker overlap");
            System.Array.Fill(speaking[actor],true,a,b-a);
            int start = old.I("start"), end = old.I("end");
            Require(art.TryGetValue(actor,out var track) && start >= 0 && start < end && end <= track.Length,
                actor,"incomplete recorded mouth shapes");
            for (int f = a; f < b; f++)
            {
                var source = track[Math.Min(start+f-a,end-1)];
                Require(source.Length == 4,actor,"incomplete recorded mouth shapes");
                source.CopyTo(moved[actor][f],0);
            }
        }
        return (moved,speaking);
    }

    public static void CheckMouth(string actor, Animation animation, double[][] recorded, bool[] speaking)
    {
        int n = speaking.Length;
        Require(animation.Actors.TryGetValue(actor,out var rows) && rows.Length == n && rows.All(row =>
            row.Length == animation.Columns.Length && row.All(double.IsFinite)),actor,"incomplete or nonfinite animation");
        Require(animation.Silent.TryGetValue(actor,out var silent) && silent.Length == n && silent.All(double.IsFinite),
            actor,"invalid silent jaw");
        Require(recorded.Length == n && recorded.All(row => row.Length == Gestures.Speech.Length)
            && Gestures.Speech.All(animation.Slots.ContainsKey),actor,"incomplete recorded mouth shapes");
        int[] columns = Gestures.Speech.Select(c => animation.Slots[c]).ToArray();
        bool blinks = animation.Slots.TryGetValue("blink",out int blink);
        for (int f = 0; f < n; f++)
        {
            Require(!speaking[f] || silent[f] == 0,actor,"silent jaw during speech");
            for (int j = 0; j < columns.Length; j++)
            {
                Require(speaking[f] || recorded[f][j] == 0,actor,"recorded mouth movement outside a take");
                Require(rows[f][columns[j]] == recorded[f][j],actor,"gesture changed the recorded mouth shapes");
            }
            Require(!blinks || rows[f][blink] is >= 0 and <= 1,actor,"blink outside 0..1");
        }
    }

    private void Variation(JsonArray shifted, JsonObject board, ScenePlan? plan = null)
    {
        plan ??= Resolve(shifted);
        Require(JsonNode.DeepEquals(plan.Board,board),"shots","retimed board disagrees with cues");
        Timeline.Anchors(plan);
        var (moved,speaking) = Mouths(shifted,plan.Frames);
        var result = Directions.Animate(plan,moved,aim:false);
        foreach (var (key,track) in moved) CheckMouth(key,result,track,speaking[key]);
        Variations++;
    }

    /// Accept an out-of-length hypothetical delay, without swallowing errors in the resolver.
    public void Gap(Func<JsonArray,JsonObject> compose, JsonArray shifted)
    {
        if (retained) return;
        JsonObject board;
        try { board = compose(shifted); }
        catch (EditBoundsError ex) when (ex.Length) { Unfit++; return; }
        VideoCheck.ValidateBoard(board,shifted);
        Variation(shifted,board);
    }

    /// Probe both positive and negative length changes and require every take to be tried.
    public void Generated(ProbeCases checks, bool reuseTiming = false)
    {
        retained = (reuseTiming || Environment.GetEnvironmentVariable("GIA_REUSE_TIMING") == "1")
            && !Kept.Fresh && checks.Saved.Count == 0 && !checks.Replay;
        if (retained) return;
        Scenes = SceneTrials.Generated(checks,original.Setup.House);
        if (events.Count == 0) return;
        var indices = events.Select(Data.Obj).Index().ToDictionary(p => p.Item.S("id"),p => p.Index);
        var cases = new List<JsonNode>();
        foreach (var e in events.Select(Data.Obj))
            foreach (int delta in new[] { -2,-1,1,2,3,4 })
                if (e.I("end")+delta > e.I("start")) cases.Add(Object(new { line=e.S("id"),delta }));
        void Duration(JsonNode value)
        {
            string line = value.Obj().S("line");
            Require(cases.Any(item => JsonNode.DeepEquals(item,value)),line,"duration probe outside this cut");
            var shifted = VideoCheck.ResizeLine(events,indices[line],value.Obj().I("delta"));
            ScenePlan plan;
            try { plan = Resolve(shifted); }
            catch (EditBoundsError) { Unfit++; return; }
            VideoCheck.ValidateBoard(plan.Board,shifted);
            Variation(shifted,plan.Board,plan);
        }
        checks.Sample("direct.duration",cases,Duration,12,indices.Keys.Select(line => Object(new { line,delta=1 })));
    }

    public string Summary() => (retained ? " scenes=retained retimed=retained" :
        $" scenes={Scenes} retimed={Variations} unfit={Unfit}") + $" readback_runs={Readbacks}";
}
