using CsCheck;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Story guarantees measured on the scene's own landmarks, sound clock and cuts.
public sealed class Constraints(ProbeCases checks,JsonObject clock,JsonArray events)
{
    readonly int n = clock.I("frames"), fps = clock.I("fps",30), rate = clock.I("rate",48000);
    readonly Dictionary<int,string> cuts = clock.A("shots").Select(Data.Obj).Skip(1)
        .ToDictionary(s => s.I("start"),s => s.S("id"));

    static string Rule(string kind,string name)
    {
        Require(Regex.IsMatch(name,@"\A[A-Za-z0-9_.-]{1,64}\z"),kind,"invalid name="+name);
        return kind+"."+name;
    }

    void Span(int a,int b) => Require(0 <= a && a < b && b <= n,$"span=[{a},{b})",$"invalid range for {n} frames");

    void Window(string kind,string name,(int Start,int End) span,Action<int> test,bool every)
    {
        var (start,end) = span;
        Span(start,end);
        IEnumerable<int> required = every ? Enumerable.Range(start,end-start) :
            new[] { start,(start+end)/2,end-1 }.Concat(cuts.Keys.Where(c => start < c && c < end).SelectMany(c => new[] { c-1,c }));
        checks.Frames(Rule(kind,name),start,end-1,f =>
        {
            Require(start <= f && f < end,name,$"frame={f} outside [{start},{end})");
            test(f);
        },required:required);
    }

    static double Norm(Vec p)
    {
        double norm = double.Hypot(double.Hypot(p.X,p.Y),p.Z);
        Require(double.IsFinite(norm),"landmark","expected three finite coordinates");
        return norm;
    }

    static Vec Unit(Vec v)
    {
        double length = Norm(v);
        Require(length > 0,"sightline","degenerate gaze ray or target");
        return v/length;
    }

    public void Contact(string name,(int,int) span,Func<int,(Vec,Vec)> points,double tolerance,bool every=false)
    {
        Require(double.IsFinite(tolerance) && tolerance>=0,name,"expected nonnegative contact tolerance");
        Window("contact",name,span,f =>
        {
            var (a,b) = points(f);
            double gap = Norm(a-b);
            Require(gap <= tolerance,name,$"frame={f} distance={gap:G6} max={tolerance:G6}");
        },every);
    }

    public void Clearance(string name,(int,int) span,Func<int,double> gap,double minimum,bool every=false)
    {
        Require(double.IsFinite(minimum),name,"invalid minimum");
        Window("clearance",name,span,f =>
        {
            double actual = gap(f);
            Require(double.IsFinite(actual) && actual >= minimum,name,$"frame={f} clearance={actual:G6} min={minimum:G6}");
        },every);
    }

    public void Foley(string name,int frame,Func<int?> onset,int toleranceSamples,int offsetSamples=0)
    {
        Require((uint)frame < n,name,$"invalid Foley frame={frame}");
        Require(toleranceSamples >= 0,name,"expected nonnegative sample tolerance");
        long target = (long)VideoCheck.Window(frame,fps,rate,true).Low+offsetSamples;
        long stop = (long)n*rate/fps;
        Require(0 <= target && target < stop,name,$"Foley target={target} outside edit");
        checks.Frames(Rule("foley",name),frame,frame,f =>
        {
            Require(f == frame,name,$"cue moved to frame={frame}");
            int? sample = onset();
            Require(sample >= 0 && sample < stop,name,$"frame={f} invalid onset={sample}");
            long delta = sample.Value-target;
            Require(Math.Abs(delta) <= toleranceSamples,name,
                $"frame={f} onset={sample} target={target} delta={delta} max={toleranceSamples} samples");
        });
    }

    public void Ownership(string name,IEnumerable<(int Start,int End,string Owner)> spans,Func<int,string?> owner)
    {
        var schedule = new Dictionary<int,string>();
        int? first=null,previous=null;
        foreach (var (a,b,expected) in spans)
        {
            Span(a,b);
            Require(previous == null || a == previous,name,$"ownership gap or overlap at {a}");
            Require(!string.IsNullOrEmpty(expected),name,"invalid owner");
            for (int f=a; f<b; f++) schedule.Add(f,expected);
            first ??= a;
            previous = b;
        }
        Require(first.HasValue && previous.HasValue,name,"empty ownership schedule");
        Window("ownership",name,(first.Value,previous.Value),f =>
        {
            string? actual = owner(f);
            Require(actual == schedule[f],name,$"frame={f} owner={actual ?? "none"} expected={schedule[f]}");
        },true);
    }

    public void Eyeline(string name,(int,int) span,Func<int,(Vec Eye,Vec Ray,Vec Target)> sight,double degrees,bool every=false)
    {
        Require(degrees is >= 0 and <= 180,name,"eyeline degrees outside [0,180]");
        Window("eyeline",name,span,f =>
        {
            var (eye,ray,target) = sight(f);
            double chord = Norm(Unit(ray)-Unit(target-eye));
            double angle = Model.Deg(2*Math.Asin(Math.Min(1,chord*.5)));
            Require(angle <= degrees+1e-12,name,$"frame={f} angle={angle:G6} max={degrees:G6} degrees");
        },every);
    }

    public void Continuity(string name,Func<int,JsonNode?> state,IEnumerable<int>? selected=null,double? maxJump=null)
    {
        int[] frames = (selected ?? cuts.Keys).ToArray();
        Require(frames.Length > 0 && frames.All(cuts.ContainsKey),name,"expected nonempty cut starts");
        Require(maxJump == null || double.IsFinite(maxJump.Value) && maxJump >= 0,name,"invalid max_jump");
        JsonNode[] values = frames.Select(f => (JsonNode)f).ToArray();
        checks.Sample(Rule("continuity",name),values,value =>
        {
            int f = value.Int();
            Require(frames.Contains(f),name,$"unknown cut={f}");
            string where = $"cut={cuts[f]} frames={f-1},{f}";
            var a = state(f-1);
            var b = state(f);
            if (maxJump == null)
                Require(JsonNode.DeepEquals(a,b),where,$"state={a?.ToJsonString()} -> {b?.ToJsonString()}");
            else
            {
                double jump = Norm(Point(a)-Point(b));
                Require(jump <= maxJump,where,$"jump={jump:G6} max={maxJump:G6}");
            }
        },required:values);
    }

    internal static Vec Point(JsonNode? value)
    {
        var p = value.Doubles();
        Require(p.Length == 3,"coordinate","expected XYZ");
        return new Vec(p);
    }

    public void Dialogue(string name,Func<JsonArray,JsonObject> compose,(int Lo,int Hi) durationFrames,
        IEnumerable<string>? lines=null,Action<JsonObject,JsonArray>? check=null)
    {
        Require(events.Count > 0,name,"dialogue needs performance events");
        var indices = events.Index().ToDictionary(row => row.Item.Obj().S("id"),row => row.Index);
        var ids = (lines ?? indices.Keys).ToArray();
        Require(ids.Length > 0 && ids.Distinct().Count() == ids.Length && ids.All(indices.ContainsKey),name,"invalid dialogue lines");
        var (lo,hi) = durationFrames;
        Require(lo <= hi && (lo != 0 || hi != 0),name,"invalid duration_frames");
        foreach (string key in ids)
        {
            var row = events[indices[key]].Obj();
            Require((long)row.I("end")+lo > row.I("start"),name,"nonpositive duration for "+key);
        }
        JsonNode Choice(int i,int delta) => Object(new { line=ids[i],delta });
        var strategy = Gen.Select(Gen.Int[0,ids.Length-1],Gen.Int[lo,hi]).Select(pair => Choice(pair.Item1,pair.Item2));
        var required = Enumerable.Range(0,ids.Length).SelectMany(i => new[] { Choice(i,lo),Choice(i,hi) });
        checks.Property(Rule("dialogue",name),strategy,value =>
        {
            var probe = value.Obj();
            var key = probe["line"].Str();
            int delta = probe["delta"].Int();
            Require(ids.Contains(key) && lo <= delta && delta <= hi,name,"retiming case outside contract");
            var shifted = VideoCheck.ResizeLine(events,indices[key],delta,fps,rate);
            var board = compose(shifted.DeepClone().AsArray());
            Require(board.I("fps",30) == fps && board.I("rate",48000) == rate,name,"retimed edit changed fps or rate");
            VideoCheck.ValidateBoard(board,shifted);
            if (check != null) check(board,shifted);
            else Require(board.I("frames") == n+delta,name,$"retimed frames={board.I("frames")} expected={n+delta}");
        },required:required);
    }
}
