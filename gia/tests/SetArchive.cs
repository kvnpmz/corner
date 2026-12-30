using System.Runtime.InteropServices;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SetArchive
{
    private static string Root => Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
    private static string Reference(string name) => Path.Combine(Root, ".golden", "Set", "reference", name);

    private static void Compare(JsonNode? expected, JsonNode? got, string label)
    {
        if (expected is JsonArray list)
        {
            var output = got.Arr();
            Assert.Equal(list.Count, output.Count);
            for (int j = 0; j < list.Count; j++) Compare(list[j], output[j], $"{label}[{j}]");
        }
        else if (expected is JsonObject obj)
        {
            var output = got.Obj();
            if (label.EndsWith(".controls", StringComparison.Ordinal))
            {
                Assert.Equal(Controls.From(obj), Controls.From(output));
                return;
            }
            Assert.Equal(obj.Keys().Order(), output.Keys().Order());
            foreach (var (name, value) in obj) Compare(value, output[name], $"{label}.{name}");
        }
        else if (expected.IsNumber())
        {
            if (Math.Abs(expected.Num() - got.Num()) > .000001) Assert.Fail($"{label} expected {expected}, got {got}");
        }
        else Assert.True(JsonNode.DeepEquals(expected, got), label);
    }

    private static int Check(string name, JsonObject batches, Mesh mesh)
    {
        var packed = mesh.Pack();
        int vertices = 0;
        Assert.Equal(batches.Keys(), packed.Keys);
        foreach (var (key, count) in batches)
        {
            float[] got = packed[key];
            var bytes = File.ReadAllBytes(Reference($"{name}.{key.Replace('/','_')}.f32"));
            var expected = MemoryMarshal.Cast<byte,float>(bytes);
            Assert.Equal(count.Int() * Packed.Stride, got.Length);
            Assert.Equal(expected.Length, got.Length);
            vertices += count.Int();
            for (int j = 0; j < got.Length; j++)
                if (!float.IsFinite(got[j]) || Math.Abs(got[j] - expected[j]) > .0001)
                    Assert.Fail($"{name} {key} vertex {j/Packed.Stride} field {j%Packed.Stride} expected {expected[j]}, got {got[j]}");
        }
        return vertices;
    }

    [ArchiveFact]
    public void HouseRulesSetsActorsAndMovingPropsFollowTheAuthoredMeshes()
    {
        var ctx = new Context(Root, []) { Episode = 56 };
        using var lua = new FilmLua(ctx.Film, ctx.House);
        var show = Directed.Play(ctx, lua);
        var crew = Performance.Playback(show.Plan, show.Animation, new FilmHooks(lua, show.Plan));
        var cast = Ensemble.Register(show.Plan.Setup.Actors.Keys(), 56);
        var set = new LuaSet(lua, show, crew) { Resolve = k => cast[k] };
        Assert.True(set.HasPose && set.HasCar && set.Shadows);
        Assert.Equal("light.glsl", set.Paint);
        var batches = Files.Load(Reference("batches.json")).Obj();
        int vertices = 0;
        foreach (string name in new[] { "entry","home","board","sofa","close","corridor","bay","sill","street" })
            vertices += Check(name, batches.O(name), set.Build(name));
        Assert.Equal(659922, vertices);
        var records = Files.Load(Reference("records.json")).Arr();
        Assert.Equal(45, records.Count);
        foreach (var record in records)
        {
            var item = record.Obj();
            int frame = item.I("f");
            var p = set.Pose("G", frame);
            Compare(item["P"], Data.Node(p.P), $"{frame}.P");
            Compare(item["R"], Data.Node(p.R), $"{frame}.R");
            Compare(item["grip_error"], p.Items["grip_error"], $"{frame}.grip_error");
            Compare(item["talk"], p.Talk, $"{frame}.talk");
            Compare(item["C"], p.C.ToJson(), $"{frame}.C");
            Compare(item["S"], p.S.ToJson(), $"{frame}.S");
            Compare(item["H"], p.H.ToJson(), $"{frame}.H");
            Compare(item["seat"], p.Seat.ToJson(), $"{frame}.seat");
            Compare(item["origin"], p.Origin.ToJson(), $"{frame}.origin");
            Compare(item["car"], set.Car(frame), $"{frame}.car");
            Compare(item["values"], set.Values(frame), $"{frame}.values");
            Compare(item["extra"], set.Extra(frame), $"{frame}.extra");
            if (frame >= 1724) cast["G"].Draw(new Mesh(), p, frame);
            var details = new Mesh();
            set.Details("G", details, p);
            vertices += Check("details"+frame, batches.O("details"+frame), details);
            var moving = new Mesh();
            set.Moving(moving, frame);
            vertices += Check("moving"+frame, batches.O("moving"+frame), moving);
        }
        Assert.Equal(1083894, vertices);
        var maps = set.Maps();
        Assert.Equal(new[] { "hotel", "marv0", "marv1" }, maps.Keys.Order());
        foreach (var (name, page) in maps)
        {
            var bytes = File.ReadAllBytes(Reference(name + ".rgb"));
            var expected = MemoryMarshal.Cast<byte,float>(bytes);
            Assert.Equal(expected.Length, page.Data.Length);
            double sum = 0;
            for (int i = 0; i < expected.Length; i++) sum += Math.Abs(page.Data[i] - expected[i]);
            Assert.True(sum == 0,$"{name} mean colour error {sum / expected.Length * 255:R}");
        }
    }
}
