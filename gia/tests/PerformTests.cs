using System.Text;
using System.Text.Json;
using Xunit.Abstractions;

namespace Gia.Tests;

public class PerformTests(ITestOutputHelper log)
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
    static bool Extended => Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1";
    static void Close(Vec actual, Vec expected, double tolerance = 5e-12) =>
        Assert.True((actual - expected).Length <= tolerance, $"{actual} differs from {expected}");

    [Fact]
    public void FittedSkeletonAndFastSpineAgreeOnTheActorsHeadAndShoulders()
    {
        var row = Perform.Row(("x", .1), ("y", .554), ("z", .3), ("bx", 3.1), ("by", 12), ("bz", 4),
            ("pitch", -12), ("yaw", 31), ("roll", -7), ("hips", 25), ("lx", .22), ("ly", .69),
            ("lz", .53), ("rx", -.21), ("ry", .72), ("rz", .68), ("jaw", .72), ("fric", .2),
            ("round", .33), ("lopen", .35), ("rcurl", .47));
        var p = Perform.Pose(row, 24);
        Assert.Equal(163, p.R.Count);
        Assert.Equal(139, Perform.Rig.Names.Length);
        Assert.Equal(.6696, p.Talk, 12);
        Close(p.H, (.12109146773512718, 1.3089070845373472, .4191801332038248));
        Close(p.S, (.09224234639522226, 1.07833179259912, .3324013455656983));
        Close(p.P["foot.L"], (.4013633610204921, .09199999999939557, .6173737932382016));
        Close(p.P["finger3-3.R"], (-.13648936316670648, .6479270624357043, .8144216688991679));
        Close(p.P["jaw"], (.12256176010763976, 1.2757867370532925, .42832649404579726));
        Close(p.P["wrist.L"], (.22, .69, .53));
        var (head, spin) = Perform.Head(row);
        Close(head, p.H);
        Close(Perform.Angles(spin, (0, 0, 0)), (-12, 31, -7));
        Close(Perform.Shoulder(row, "R"), (-.08619708706002957, 1.0384629262302754, .434848973957564));
        Close(Perform.Shoulder(row, "L"), p.P["upperarm01.L"]);
        if (Extended) CompareArchive();
    }

    [Fact]
    public void TheDrawnPinchMeetsItsPointAndASecondSolveLeavesTheOtherArmAlone()
    {
        var p = Perform.Pose(Perform.Row(("x", .1), ("y", .554), ("z", .24), ("pitch", -12), ("hips", 25), ("bx", 9)), 15);
        Vec other = p.P["wrist.R"];
        var arm = Touch("L", "pinch");
        Close(arm.Wrist, (.26846230597945886, .9141906399382633, .6462448920698295));
        Hands.Repose(p, new() { ["L"] = arm }, jaw: .15);
        Close(Hands.Grip(p, "L"), (.3, .84, .72));
        Close(p.P["wrist.R"], other);
        Assert.Equal(.15, p.Talk);
        Close(Hands.SkinOf("L", "pinch")[0], (.02257912307838516, -.05954079153675668, .09752270743183303), 1e-7);
        Assert.Equal(.07695913104623685, Hands.Flesh("L", "pinch", (.4, -.05, .76), (-.06, -1, -.2), -Vec.UnitY, true), 6);
        Assert.Equal(310, Hands.HandData("L").Faces.Length);
        Assert.Equal(167, Hands.HandData("R").Thumb.Length);
        if (Extended) CompareShapes();
    }

    static Arm Touch(string side, string shape) => Hands.Touching(side, (.3, .84, .72), (.35, -.77, -.24),
        (.4, -.05, .76), (-.06, -1, -.2), shape, "pinch");

    [Fact]
    public void ModelArraysRejectAnObjectPayloadOrMismatchedDimensions()
    {
        static Npy Probe(string dtype, string size)
        {
            using var bytes = new MemoryStream();
            using var writer = new BinaryWriter(bytes, Encoding.ASCII, true);
            writer.Write((byte)0x93);
            writer.Write("NUMPY"u8);
            writer.Write((ushort)1);
            byte[] header = Encoding.ASCII.GetBytes($"{{'descr': '{dtype}', 'fortran_order': False, 'shape': ({size},)}}\n");
            writer.Write((ushort)header.Length);
            writer.Write(header);
            writer.Write(14.5);
            bytes.Position = 0;
            return Npy.Read(bytes, bytes.Length);
        }
        Assert.Equal(14.5, Assert.Single(Probe("<f8", "1").Doubles()));
        Assert.Throws<InvalidDataException>(() => Probe("|O", "1"));
        Assert.Throws<InvalidDataException>(() => Probe("<f8", "2"));
        Assert.Throws<InvalidDataException>(() => Probe("<f8", "1").Vectors());
    }

    int comparisons;
    double worst;
    string location = "", current = "";

    void Check(double actual, JsonElement expected, string part)
    {
        double target = expected.GetDouble();
        double error = Math.Abs(actual - target);
        comparisons++;
        if (error > worst || !double.IsFinite(error))
        {
            worst = error;
            location = $"{current} {part} {actual:R} vs {target:R}";
        }
    }

    void Check(Vec actual, JsonElement expected, string part)
    {
        for (int j = 0; j < 3; j++) Check(actual[j], expected[j], part);
    }

    void Check(Mat actual, JsonElement expected, string part)
    {
        for (int j = 0; j < 3; j++) Check(actual.Row(j), expected[j], part);
    }

    void Check(Arm arm, JsonElement expected)
    {
        Check(arm.Wrist, expected.GetProperty("wrist"), "wrist");
        Check(arm.Guide, expected.GetProperty("guide"), "guide");
        Check(arm.Fwd, expected.GetProperty("fwd"), "fwd");
        Check(arm.Palm, expected.GetProperty("palm"), "palm");
        Check(arm.Thumb, expected.GetProperty("thumb"), "thumb");
        Check(arm.Oppose, expected.GetProperty("oppose"), "oppose");
        for (int i = 0; i < 4; i++)
        {
            Check(arm.Curl[i], expected.GetProperty("curl")[i], "curl");
            Check(arm.Spread[i], expected.GetProperty("spread")[i], "spread");
        }
    }

    void CheckBones(Pose p, JsonElement data)
    {
        var wantedP = data.GetProperty("P").EnumerateArray();
        var wantedR = data.GetProperty("R").EnumerateArray();
        foreach (var bone in Perform.Rig.Order)
        {
            if (!wantedP.MoveNext() || !wantedR.MoveNext()) throw new InvalidDataException("Missing reference bone");
            Check(p.P[bone], wantedP.Current, bone);
            Check(p.R[bone], wantedR.Current, bone);
        }
    }

    void CompareArchive()
    {
        int cases = 0;
        foreach (var line in File.ReadLines(Path.Combine(Root, ".golden", "Ground", "pose.jsonl")))
        {
            using var doc = JsonDocument.Parse(line);
            var data = doc.RootElement;
            int frame = data.GetProperty("frame").GetInt32();
            current = $"{data.GetProperty("film")}/{data.GetProperty("actor")}/{frame}";
            var row = data.GetProperty("row").Deserialize<double[]>()!;
            var p = Perform.Pose(row, frame);
            Check(p.H, data.GetProperty("H"), "head");
            Check(p.S, data.GetProperty("S"), "shoulders");
            Check(p.C, data.GetProperty("C"), "chest");
            Check(p.Talk, data.GetProperty("talk"), "talk");
            Check(p.Round, data.GetProperty("round"), "round");
            var (origin, spin) = Perform.Head(row);
            Check(origin, data.GetProperty("origin"), "fast head");
            Check(spin, data.GetProperty("spin"), "fast spin");
            Check(Perform.Angles(spin, new Vec(row.AsSpan(6, 3))), data.GetProperty("angles"), "angles");
            foreach (var (s, side) in Bones.Sides)
            {
                Check(Perform.Shoulder(row, side), data.GetProperty("shoulders")[s > 0 ? 0 : 1], "shoulder");
                Check(Hands.Settled(p, side), data.GetProperty("arm")[s > 0 ? 0 : 1]);
            }
            CheckBones(p, data);
            cases++;
        }
        log.WriteLine($"{cases} poses, {comparisons} values, maximum absolute difference {worst:R} at {location}");
        Assert.Equal(939, cases);
        Assert.True(worst <= 5e-13, location);
    }

    void CompareShapes()
    {
        int cases = 0;
        foreach (var line in File.ReadLines(Path.Combine(Root, ".golden", "Ground", "shapes.jsonl")))
        {
            using var doc = JsonDocument.Parse(line);
            var data = doc.RootElement;
            string side = data.GetProperty("side").GetString()!, name = data.GetProperty("name").GetString()!;
            current = $"{side}/{name}";
            var p = Perform.Pose(Perform.Row(("x", .1), ("y", .554), ("z", .24), ("pitch", -12), ("hips", 25), ("bx", 9)), 15);
            var arm = Touch(side, name);
            Check(arm, data.GetProperty("arm"));
            Hands.Repose(p, new() { [side] = arm }, jaw: .15);
            CheckBones(p, data);
            Check(Hands.Grip(p, side), data.GetProperty("grip"), "grip");
            var (fwd, palm) = Hands.HandAxes(p, side);
            Check(fwd, data.GetProperty("axes")[0], "fwd");
            Check(palm, data.GetProperty("axes")[1], "palm");
            foreach (string point in Hands.Points.Keys)
                Check(Hands.ReachOf(side, name, point), data.GetProperty("points").GetProperty(point), point);
            for (int i = 0; i < 2; i++)
                Check(Hands.Flesh(side, name, (.4, -.05, .76), (-.06, -1, -.2), -Vec.UnitY, i == 1), data.GetProperty("flesh")[i], "flesh");
            var skin = Hands.SkinOf(side, name);
            int k = 0;
            foreach (var expected in data.GetProperty("skin").EnumerateArray()) Check(skin[k++], expected, "skin");
            Assert.Equal(k, skin.Length);
            cases++;
        }
        log.WriteLine($"{cases} hand shapes, {comparisons} values, maximum absolute difference {worst:R} at {location}");
        Assert.Equal(30, cases);
        Assert.True(worst < 1e-7, location);
    }
}
