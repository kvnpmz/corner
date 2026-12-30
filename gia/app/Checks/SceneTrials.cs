using System.Text.Json.Nodes;
using CsCheck;
using static Gia.Data;

namespace Gia;

/// Generate small directed scenes without opening a drawing context or loading a cast.
public static class SceneTrials
{
    public static Gen<JsonNode> Cases() => Gen.Select(
        Gen.Select(Gen.Int[0,2],Gen.Int[1,24],Gen.Int[0,12],Gen.Int[0,1599]),
        Gen.OneOf("ease","linear"),Gen.Int[20,85],Gen.Int[0,5],Gen.Bool,
        Gen.OneOf("nod","glance","lean","expression"),
        (time,move,angle,lead,hidden,gesture) =>
        {
            var (lines,length,gap,offset) = time;
            return (JsonNode)Object(new { lines,length,gap,offset,move,angle,lead,hidden,gesture });
        });

    /// Check the known cut, camera curve, leading eyes, peaks and holds independently of the resolver.
    public static void Trial(JsonObject sample, JsonObject house, Func<ScenePlan,CameraRow[]>? lenses = null)
    {
        int length = sample.I("length"), count = sample.I("lines"), offset = sample.I("offset");
        int gap = sample.I("gap"), cut = length+gap, last = cut+length, n = last+32;
        var events = new JsonArray();
        foreach (var (id,speaker,start) in new[] { ("a","X",0),("b","Y",cut) }.Take(count))
        {
            int begin = start*1600+offset, stop = (start+length)*1600;
            events.Add(Object(new { id,speaker,start,end=start+length,startSample=begin,endSample=stop,samples=stop-begin }));
        }
        JsonNode at = count switch
        {
            0 => cut, 1 => $"line.a.end+{gap}", 2 => "line.b.start", _ => throw new Failure("Use zero to two lines")
        };
        JsonNode tail = count == 2 ? "line.b.end+32" : n;
        int angle = sample.I("angle"), lead = sample.I("lead");
        string gesture = sample.S("gesture");
        int[] eye = [0,1,4,0,1,0,angle], to = [2,1,3,0,1,0,52];
        var scene = Object(new
        {
            version = 1, end = tail, actors = new { X = new {}, Y = new {} },
            cameras = new { one = eye, move = new { from = eye, to, curve = sample.S("move") } },
            shots = new object[]
            {
                new { id="first", at=0, camera="one", visible=sample.B("hidden") ? System.Array.Empty<string>() : ["X"] },
                new { id="second", at, camera="move", visible=new[] { "X" } }
            },
            actions = new object[][]
            {
                ["wait","X","almost",$"shot.second.start+{length+9}"],
                ["blink","X","blink","cue.wait.peak+4"],
                ["look","Y","turn","cue.wait.peak",new { lead, eyes=new[] { 8,1 }, rise=4 }],
                ["beat","X",gesture,"cue.blink.peak",new { rise=3,fall=4 }],
                ["rest","Y","settle","shot.second.end-1",new { rise=4 }]
            }
        });
        var plan = Directions.Resolve(scene,events,house,checkLength:false);
        VideoCheck.ValidateBoard(plan.Board,events);
        var shots = plan.Board.A("shots");
        Require(plan.Frames == n && shots.Select(s => s.Obj().I("start")).SequenceEqual([0,cut]),
            "cut","lost the line or changed the tail");
        Require(shots[1].Obj().A("offscreen").Strings().SequenceEqual(count == 2 ? ["Y"] : System.Array.Empty<string>()),
            "second","offscreen speaker mismatch");
        var cameras = lenses?.Invoke(plan) ?? Directions.CameraFrames(plan);
        var startCamera = new CameraRow("first",(0,1,4),(0,1,0),angle);
        Require(cameras.Length == n && cameras[cut-1] == startCamera && cameras[cut] == (startCamera with { Shot="second" })
            && cameras[^1] == new CameraRow("second",(2,1,3),(0,1,0),52),"move","camera endpoints or cut drifted");
        for (int f = cut; f < n; f++)
        {
            double t = (f-cut)/(double)(n-cut-1);
            if (sample.S("move") == "ease") t = 3*t*t - 2*t*t*t;
            Require(Math.Abs(cameras[f].Eye.X-2*t) <= 1e-8 + 1e-5*Math.Abs(2*t),"move","camera interpolation drifted");
        }
        var art = Animation.Silence(plan);
        foreach (var line in events.Select(Data.Obj))
            for (int f = line.I("start"); f < line.I("end"); f++) art[line.S("speaker")][f] = [.6,.3,.2,.1];
        var result = Directions.Animate(plan,art);
        int[] speech = Gestures.Speech.Select(c => result.Slots[c]).ToArray();
        foreach (var (k,rows) in result.Actors)
            for (int f = 0; f < rows.Length; f++)
                for (int i = 0; i < speech.Length; i++)
                    Require(rows[f][speech[i]] == art[k][f][i],k,"gesture changed recorded speech");
        double[][] x = result.Actors["X"], y = result.Actors["Y"];
        int peak = last+9;
        int High(double[][] rows,string column)
        {
            int slot = result.Slots[column];
            return Enumerable.Range(0,n).MaxBy(f => rows[f][slot]);
        }
        Require(plan.Beats.O("wait").I("start") == last && plan.Beats.O("blink").I("peak") == peak+4
            && Enumerable.Range(0,n).MaxBy(f => result.Silent["X"][f]) == peak && High(x,"blink") == peak+4,
            "reaction","silent reply or blink lost its anchor");
        Require(y[peak][result.Slots["yaw"]] == 18 && High(y,"gazeX") == peak-lead && y[^1][result.Slots["bx"]] == -3,
            "look","eye lead, head turn or held pose drifted");
        var (control,value) = gesture switch
        {
            "nod" => ("pitch",6d), "glance" => ("gazeX",12), "lean" => ("bx",4), "expression" => ("brow",.4),
            _ => throw new Failure("Unknown trial gesture")
        };
        int index = result.Slots[control];
        Require(x[peak+4][index] == value && x[peak+8][index] == 0,"beat","gesture missed its peak or recovery");
    }

    /// Exercise the movie worker slots and bounded encoder queue with frame numbers in the geometry.
    public static void Order(JsonObject sample)
    {
        int first = sample.I("first"), count = sample.I("count");
        Require(first is >= 0 and <= 1750 && count is >= 1 and <= 24,"workers","invalid order trial");
        var frames = Enumerable.Range(first,count).ToArray();
        int shared = 0;
        PreparedFrame<float[][]> Prepare(int f)
        {
            int size = (1+f%3)*Packed.Stride;
            return Pipeline.Build<float[][]>(f,() =>
                [Enumerable.Repeat((float)f,size).ToArray(),Enumerable.Repeat((float)-f,size).ToArray()],blocks => blocks);
        }
        using var workers = new PipelineWorkers<PreparedFrame<float[][]>>(frames,Movie.GeometryWorkers,() => (Prepare,null));
        IEnumerable<(int,byte[])> Payloads(CancellationToken cancel)
        {
            foreach (var frame in workers.Read())
            {
                cancel.ThrowIfCancellationRequested();
                int f = frame.Frame;
                var mesh = frame.Value;
                if (frame.Shared) shared++;
                Require(frame.Vertices == (1+f%3)*2 && mesh[0].All(v => v == f) && mesh[1].All(v => v == -f),
                    f.ToString(),"worker slot corruption");
                yield return (f,BitConverter.GetBytes((int)mesh[0][0]));
            }
        }
        Pipeline.Encode(Payloads,(take,_) =>
        {
            foreach (int f in frames)
                Require(BitConverter.ToInt32(take(f)) == f,f.ToString(),"encoder received the wrong picture");
        },first,first+count);
        Require(shared == count,"workers","shared frames missing");
    }

    public static int Generated(ProbeCases checks, JsonObject house)
    {
        int start = checks.Count;
        checks.Property("direct.scene",Cases(),sample => Trial(sample.Obj(),house),64);
        int scenes = checks.Count-start;
        if (checks.Deep || checks.Saved.ContainsKey("direct.order"))
            checks.Property("direct.order",Gen.Select(Gen.Int[0,1750],Gen.Int[1,24],(first,count) => (JsonNode)Object(new { first,count })),
                sample => Order(sample.Obj()),1,
                [Object(new { first=11,count=17 }),Object(new { first=1633,count=5 }),Object(new { first=1598,count=2 })],external:true);
        return scenes;
    }
}
