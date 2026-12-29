using System.Text.Json.Nodes;

namespace Gia;

public static partial class VideoCheck
{
    public const int Width = 180, Height = 320;

    static void Guard(bool ok,string message)
    {
        if (!ok) throw new Failure(message);
    }

    /// Verify a complete, continuous edit, its live lines and declared offscreen speakers.
    public static void ValidateEdit(JsonArray shots,int n,JsonArray? events=null)
    {
        Guard(n>0,$"invalid total frames={n}");
        int end = 0;
        var seen = new HashSet<string>();
        foreach (var shot in shots.Select(Data.Obj))
        {
            int a = shot["start"].Int(), b = shot["end"].Int();
            string id = shot["id"].Str();
            Guard(seen.Add(id),$"duplicate shot={id}");
            Guard(a == end && a < b && b <= n,$"shot={id} expected_start={end} start={a} end={b} total={n}");
            Guard(shot.I("duration",b-a) == b-a,$"shot={id} stale duration");
            if (events != null)
            {
                var live = events.Select(Data.Obj).Where(e => Math.Max(e.I("start"),a) < Math.Min(e.I("end"),b)).ToArray();
                foreach (var (name,key) in new[] { ("lines","id"), ("speakers","speaker") })
                    if (shot.ContainsKey(name))
                    {
                        var actual = shot.A(name).Strings();
                        var set = actual.ToHashSet();
                        Guard(set.Count == actual.Length && set.SetEquals(live.Select(e => e[key].Str())),$"shot={id} stale {name}");
                    }
            }
            if (shot.ContainsKey("offscreen"))
                Guard(shot.A("offscreen").Strings().ToHashSet().SetEquals(shot["speakers"].Strings().Except(shot["visible"].Strings())),
                    $"shot={id} offscreen mismatch");
            end = b;
        }
        Guard(end == n,$"incomplete edit covered={end} frames={n}");
    }

    public static void CheckClock(JsonObject board,JsonArray events)
    {
        int fps = board.I("fps",30), rate = board.I("rate",48000);
        Guard(fps > 0 && rate > 0,"invalid fps or rate");
        var seen = new HashSet<string>();
        foreach (var e in events.Select(Data.Obj))
        {
            var id = e["id"].Str();
            Guard(seen.Add(id),$"duplicate performance={id}");
            int a = e["start"].Int(), b = e["end"].Int();
            Guard(0 <= a && a < b && b <= board["frames"].Int(),$"performance={id} outside edit");
            if (e.ContainsKey("startSample") || e.ContainsKey("endSample"))
                Guard(e.ContainsKey("samples"),$"performance={id} sample boundary requires samples");
            if (!e.ContainsKey("samples")) continue;
            int begin = e.I("startSample",Window(a,fps,rate,true).Low);
            long end = (long)begin+e.I("samples");
            Guard(0 <= begin && begin < end && (long)begin*fps/rate == a && (end*fps+rate-1)/rate == b &&
                (!e.ContainsKey("endSample") || end == e.I("endSample")),$"performance={id} sample clock");
        }
    }

    public static void ValidateBoard(JsonObject board,JsonArray events)
    {
        ValidateEdit(board["shots"].Arr(),board["frames"].Int(),events);
        CheckClock(board,events);
    }

    static int Floor(long value,int divisor)
    {
        long quotient = Math.DivRem(value,divisor,out long rest);
        return checked((int)(quotient - (rest < 0 ? 1 : 0)));
    }

    /// Give the aligned sample range for the opening or exclusive end of a frame.
    public static (int Low,int High) Window(int frame,int fps,int rate,bool begin)
    {
        Guard(fps > 0 && rate > 0,"invalid fps or rate");
        long value = (long)frame*rate;
        if (begin) return (Floor(value+fps-1,fps),Floor(value+rate+fps-1,fps)-1);
        return (Floor(value-rate,fps)+1,Floor(value,fps));
    }

    public static void Retime(JsonObject e,int delta,int fps=30,int rate=48000)
    {
        e["start"] = checked(e["start"].Int()+delta);
        e["end"] = checked(e["end"].Int()+delta);
        if (!e.ContainsKey("samples")) return;
        var (a,b) = Window(e.I("start"),fps,rate,true);
        int begin = a;
        if (e.ContainsKey("startSample"))
        {
            begin = Math.Min(Math.Max(checked(e.I("startSample")+Floor((long)delta*rate,fps)),a),b);
            e["startSample"] = begin;
        }
        var (low,high) = Window(e.I("end"),fps,rate,false);
        int finish = Math.Min(Math.Max(checked(begin+e.I("samples")),low),high);
        e["samples"] = finish-begin;
        if (e.ContainsKey("endSample")) e["endSample"] = finish;
    }

    /// Resize a take on a private clock and move the later starts by the same delay.
    public static JsonArray ResizeLine(JsonArray events,int index,int delta,int fps=30,int rate=48000)
    {
        var shifted = events.DeepClone().AsArray();
        var line = shifted[index].Obj();
        line["end"] = checked(line.I("end")+delta);
        if (line.ContainsKey("samples"))
        {
            int begin = line.I("startSample",Window(line.I("start"),fps,rate,true).Low);
            var (low,high) = Window(line.I("end"),fps,rate,false);
            int proposed = checked(begin+line.I("samples")+Floor((long)delta*rate,fps));
            int finish = Math.Min(Math.Max(Math.Max(proposed,low),begin+1),high);
            line["samples"] = finish-begin;
            if (line.ContainsKey("endSample")) line["endSample"] = finish;
        }
        for (int i=index+1; i<shifted.Count; i++) Retime(shifted[i].Obj(),delta,fps,rate);
        return shifted;
    }
}
