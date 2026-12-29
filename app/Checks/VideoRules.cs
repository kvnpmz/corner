using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Connect optional film observations to the same checks as the compiled scene.
public sealed class VideoRules(Play play)
{
    const string Module = "house.probes";
    readonly Dictionary<string,float[]> samples = [];
    byte[]? picture;
    int imageWidth,imageHeight;
    bool Has(string name) => play.Lua.Present("checks") && play.Lua.Has("checks",name);
    JsonNode? Call(string method,params JsonNode?[] args) => play.Staging.Call(Module,method,args);

    JsonNode? Onset(JsonNode?[] args)
    {
        Require(args.Length is >= 2 and <= 4,"onset","use a layer, threshold and optional start and end samples");
        string key = args[0].Str();
        double threshold = args[1].Num();
        int count = play.Frames*Sound.Spf, start = args.Length >= 3 ? args[2].Int() : 0, end = args.Length == 4 ? args[3].Int() : count;
        Require(Mixer.Layers.Contains(key) && threshold >= 0 && start >= 0 && end <= count && start < end,
            "onset","choose a sound layer and a sample window within the mix");
        if (!samples.TryGetValue(key,out var data))
            samples[key] = data = Wave.ReadLayer(Files.Inside(play.Context.Out,"audio",key+".wav"),count,key=="mix");
        for (int i=start; i<end; i++)
            if (Math.Max(Math.Abs(data[2*i]),Math.Abs(data[2*i+1])) > threshold) return i;
        return null;
    }

    JsonNode Pixel(JsonNode?[] args)
    {
        Require(picture != null && args.Length == 2,"pixel","use two coordinates in a frame check");
        int x = args[0].Int(), y = args[1].Int();
        Require((uint)x < imageWidth && (uint)y < imageHeight,"pixel","point outside the frame");
        int index = 3*(x+y*imageWidth);
        return new JsonArray((int)picture[index],(int)picture[index+1],(int)picture[index+2]);
    }

    public bool AllowSolid(int frame) => Has("allow_solid") && Call("solid",frame).Bool();

    public void Picture(int frame,int width,int height,byte[] rgb)
    {
        if (!Has("check_frame")) return;
        picture = rgb;
        imageWidth = width;
        imageHeight = height;
        try { Check(Call("picture",frame,width,height),"check_frame"); }
        finally { picture = null; }
    }

    static void Check(JsonNode? result,string name)
    {
        if (result != null) Require(result.Bool(),name,"returned false");
    }

    public IEnumerable<int> Frames() => Has("frames") ? Call("frames").Arr().Select(Data.Int) : [];

    public int Register(ProbeCases probes,Func<JsonArray,JsonObject> compose)
    {
        if (!play.Lua.Present("checks")) return 0;
        var plan = play.Show.Plan;
        var rules = new Constraints(probes,plan.Board,plan.Events);
        play.Lua.Bind("probe.onset",Onset).Bind("probe.pixel",Pixel);
        var rows = Call("prepare",plan.Board,plan.Beats,plan.Events).Arr();
        int registered = 0;
        foreach (var row in rows.Select(Data.Obj))
        {
            string kind = row["kind"].Str(), name = row["name"].Str();
            int id = row.I("ref");
            bool every = row.B("every");
            (int,int) Pair(string key)
            {
                var a = row[key].Arr();
                Require(a.Count == 2,name,"give two frame numbers");
                return (a[0].Int(),a[1].Int());
            }
            JsonArray Points(int f,int count)
            {
                var result = Call("points",id,f).Arr();
                if (result is [JsonArray values] && values.Count == count && values[0] is JsonArray) result = values;
                Require(result.Count == count,name,$"expected {count} points");
                return result;
            }
            JsonNode? At(int f) => Call("test",id,f);
            if (kind != "property") registered++;
            switch (kind)
            {
                case "contact":
                    rules.Contact(name,Pair("span"),f =>
                    {
                        var p = Points(f,2);
                        return (Constraints.Point(p[0]),Constraints.Point(p[1]));
                    },row["tolerance"].Num(),every);
                    break;
                case "clearance":
                    rules.Clearance(name,Pair("span"),f => At(f).Num(),row["minimum"].Num(),every);
                    break;
                case "ownership":
                    rules.Ownership(name,row["spans"].Arr().Select(a => (a![0].Int(),a[1].Int(),a[2].Str())),f => At(f)?.Str());
                    break;
                case "eyeline":
                    rules.Eyeline(name,Pair("span"),f =>
                    {
                        var p = Points(f,3);
                        return (Constraints.Point(p[0]),Constraints.Point(p[1]),Constraints.Point(p[2]));
                    },row["degrees"].Num(),every);
                    break;
                case "foley":
                    rules.Foley(name,row["frame"].Int(),() => Call("test",id)?.Int(),
                        row["tolerance_samples"].Int(),row.I("offset_samples"));
                    break;
                case "continuity":
                    rules.Continuity(name,At,row["cuts"]?.AsArray().Select(Data.Int),row["max_jump"]?.Num());
                    break;
                case "dialogue":
                    rules.Dialogue(name,id == 0 ? compose : events => Call("test",id,events).Obj(),Pair("duration_frames"),
                        row["lines"]?.Strings(),row["check"] == null ? null :
                        (edit,events) => Check(Call("test",row.I("check"),edit,events),name));
                    break;
                case "property":
                    int budget = row.I("budget",32);
                    Require(budget is >= 1 and <= 4096,name,"choose a positive property budget up to 4096");
                    if (row["domain"] is JsonObject options && options["choices"] is JsonArray values)
                        probes.Sample(name,values.Select(x => x!).ToList(),v => Check(Call("test",id,v),name),budget,
                            row.A("required").Select(x => x!));
                    else
                    {
                        var (low,high) = Pair("domain");
                        probes.Frames(name,low,high,f => Check(At(f),name),budget,row.A("required").Select(Data.Int));
                    }
                    break;
                default: throw new Failure($"Unknown constraint {kind}");
            }
        }
        return registered;
    }
}
