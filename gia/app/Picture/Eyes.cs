using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed record FaceMarks(Vec Centre, Vec Ray, Vec Left, Vec Right, Vec Mouth, double Talk, double Blink);

public sealed record EyeSample(int Frame, double Blink, int Red, int Blue, double Contrast, int Left, int Right)
{
    public double[] Values => [Red, Blue, Contrast, Left, Right];
}

/// Screen positions and colours measured on the same faces as the final movie.
public static partial class Eyes
{
    /// Project a point onto the finished picture, rejecting points outside the lens.
    public static int[]? Project(CameraRow lens, Vec point)
    {
        var (x,y,z,w) = Look.View(lens,9/16d).Project(point);
        if (!(w > 0 && Math.Abs(z/w) < 1 && Math.Abs(x/w) < 1 && Math.Abs(y/w) < 1)) return null;
        return [(int)Math.Round((1+x/w)*360),(int)Math.Round((1-y/w)*640)];
    }

    public static FaceMarks Landmarks(Figure actor, Pose pose)
    {
        var e = actor.Eye;
        var head = pose.R["head"];
        var centre = pose.H + head * (1.055*new Vec(0,e.Y-.0014,e.Z+.0001));
        var ray = head * Model.Ry(pose.Gaze) * Model.Rx(-pose.Look).Col(2);
        Vec Eye(int side) => centre + head * new Vec(side*1.052*e.X*1.055,0,.015);
        return new(centre,ray,Eye(-1),Eye(1),pose.H + head * new Vec(0,-.076,.101),pose.Talk,pose.Blink);
    }

    internal static bool Custom(Play play, string name) => play.Lua.Present("checks") && play.Lua.Has("checks",name);

    internal static HashSet<string> Keys(JsonObject checks, string name) => checks[name] switch
    {
        JsonArray a => [..a.Strings()], JsonObject obj => [..obj.Keys()], null => [],
        _ => throw new Failure($"checks.{name} needs a table of shot IDs")
    };

    public static FaceMarks Face(Play play, string key, int frame, Pose? pose = null)
    {
        pose ??= play.Pose(key,frame);
        if (!Custom(play,"landmarks")) return Landmarks(play.Actor(key),pose);
        var row = play.Staging.CallPose("checks","landmarks",key,pose).Obj();
        var eyes = row.A("eyes");
        Require(eyes.Count == 2,key,"return both eyes from checks.landmarks");
        return new(Vec.From(row["centre"]),Vec.From(row["ray"]),Vec.From(eyes[0]),Vec.From(eyes[1]),
                   Vec.From(row["mouth"]),row["talk"].Num(),row["blink"].Num());
    }

    /// Angular miss of the gaze in degrees.
    public static double Sightline(FaceMarks face, Vec target)
    {
        Vec v = target-face.Centre;
        double cosine = face.Ray.Dot(v)/(v.Length*face.Ray.Length);
        Require(double.IsFinite(cosine),"sightline","invalid target or ray");
        return Math.Acos(Math.Clamp(cosine,-1,1))*(180/Math.PI);
    }

    public static SubtitleBox[] Sockets(CameraRow lens, FaceMarks face)
    {
        SubtitleBox Eye(Vec point)
        {
            var xy = Project(lens,point) ?? throw new Failure($"{point}: face outside view");
            return new(xy[0]-40,xy[1]-22,xy[0]+40,xy[1]+22);
        }
        return [Eye(face.Left),Eye(face.Right)];
    }

    /// Read two 80 by 44 patches with black beyond the image edges.
    public static (byte[] Patch, EyeSample Sample) Measure(byte[] rgb, CameraRow lens, FaceMarks face, int frame)
    {
        Require(rgb.Length == 720*1280*3,"eyes","supply a delivery-size RGB frame");
        var boxes = Sockets(lens,face);
        var patch = new byte[160*44*3];
        int red = 0, blue = 0;
        int[] vivid = [0,0];
        long green = 0, squared = 0;
        for (int side = 0; side < 2; side++)
        {
            var box = boxes[side];
            for (int j = 0; j < 44; j++)
                for (int i = 0; i < 80; i++)
                {
                    int x = box.Left+i, y = box.Top+j;
                    if ((uint)x >= 720 || (uint)y >= 1280) continue;
                    int p = (y*720+x)*3;
                    int r = rgb[p], g = rgb[p+1], b = rgb[p+2];
                    rgb.AsSpan(p,3).CopyTo(patch.AsSpan((j*160+i+80*side)*3));
                    green += g;
                    squared += g*g;
                    if (r > 120 && r-g > 65 && b > g-14 && b > 55)
                    {
                        red++;
                        if (r-Math.Max(g,b) > 90) vivid[side]++;
                    }
                    if (b > 85 && b > r+12 && b > g+5) blue++;
                }
        }
        double mean = green/(160d*44);
        double contrast = Math.Sqrt(squared/(160d*44)-mean*mean);
        return (patch,new(frame,face.Blink,red,blue,contrast,vivid[0],vivid[1]));
    }

    private static double Quantile(IEnumerable<double> values, double p = .5)
    {
        var sorted = values.Order().ToArray();
        double position = p*(sorted.Length-1);
        int i = (int)position;
        return sorted[i]+(position-i)*(sorted[(int)Math.Ceiling(position)]-sorted[i]);
    }

    /// Check the open frames of each shot, including film-specific iris and contrast rules.
    public static JsonObject Stats(IReadOnlyDictionary<string,List<EyeSample>> samples, JsonObject checks,
                                   Action<string,double[][]>? custom = null, bool complete = true)
    {
        var summary = new JsonObject();
        var contrast = Keys(checks,"contrast");
        var blue = Keys(checks,"blue");
        foreach (var (key,rows) in samples)
        {
            var opened = rows.Where(row => row.Blink < .15).Select(row => row.Values).ToArray();
            Require(opened.Length >= (custom != null ? 1 : 6) && opened.All(row => row.All(double.IsFinite)),
                key,"insufficient open-eye coverage");
            double Median(int index) => Quantile(opened.Select(row => row[index]));
            double redMedian = Median(0), blueMedian = Median(1), greenContrast = Median(2);
            double[] redPerEye = [Median(3),Median(4)];
            if (contrast.Contains(key))
                Require(greenContrast > 20 && Quantile(opened.Select(row => row[2]),.1) > 16,key,"low eye contrast");
            if (blue.Contains(key)) Require(blueMedian > 4,key,"lost iris colour");
            if (custom != null) custom(key,opened);
            else Require(redMedian > 2 && redPerEye.Min() > 15,key,"check series colour in each eye");
            summary[key] = Node(new { openFrames = opened.Length,redMedian,blueMedian,greenContrast,redPerEye });
        }
        Require(!complete || !contrast.Union(blue).Except(summary.Keys()).Any(),"eyes","missing required shots");
        return summary;
    }

    public static JsonObject Stats(Play play, IReadOnlyDictionary<string,List<EyeSample>> samples, bool complete = true)
    {
        void Check(string key, double[][] opened)
        {
            var result = play.Staging.Call("checks","check_eyes",key,Node(opened));
            if (result.IsString()) throw new Failure($"{key}: {result.Str()}");
            if (result is JsonValue flag && flag.TryGetValue<bool>(out bool ok))
                Require(ok,key,"check eye colour");
        }
        return Stats(samples,play.Checks,Custom(play,"check_eyes") ? Check : null,complete);
    }

    /// Locate open eyes at even intervals, checking every speaking mouth on the way.
    public static (string? Actor, int[] Frames) Opened(Play play, JsonObject shot)
    {
        string key = shot.S("id");
        var cast = shot.A("visible").Strings();
        var principal = play.Checks.O("principal")[key]?.Str() ?? (cast.Length == 1 ? cast[0] : null);
        if (principal != null) Require(cast.Contains(principal),key,"principal not visible");
        var lines = play.Show.Plan.Events.Select(Data.Obj).Where(e => cast.Contains(e.S("speaker")) &&
            e.I("start") < shot.I("end") && shot.I("start") < e.I("end")).ToArray();
        var lost = new Dictionary<string,(int First,int Last)>();
        var found = new List<int>();
        for (int f = shot.I("start"); f < shot.I("end"); f++)
        {
            void Missing(string label) => lost[label] = (lost.TryGetValue(label,out var span) ? span.First : f,f);
            var lens = play.Show.Cameras[f];
            var main = principal == null ? null : Face(play,principal,f);
            if (main != null)
            {
                if (Project(lens,main.Left) == null || Project(lens,main.Right) == null) Missing($"{principal}'s eyes");
                else if (main.Blink < .15) found.Add(f);
            }
            foreach (var line in lines)
            {
                if (f < line.I("start") || f >= line.I("end")) continue;
                string actor = line.S("speaker");
                var face = actor == principal ? main! : Face(play,actor,f);
                if (Project(lens,face.Mouth) == null) Missing($"{actor}'s mouth in {line.S("id")}");
            }
        }
        Require(lost.Count == 0,key,string.Join("; ",lost.Select(p =>
            $"{p.Key} outside the picture on frames {p.Value.First} to {p.Value.Last}")));
        if (principal == null) return (null,[]);
        Require(found.Count >= (Custom(play,"check_eyes") ? 1 : 6),key,"insufficient open-eye coverage");
        int n = Math.Min(9,found.Count);
        return (principal,Enumerable.Range(0,n).Select(i => found[i*(found.Count-1)/Math.Max(1,n-1)]).ToArray());
    }
}
