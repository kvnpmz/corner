using System.Runtime.InteropServices;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public class GeometryArchive
{
    static string Folder => Path.Combine(Program.Home, ".golden", "Prepare");

    sealed class Errors
    {
        public long Count { get; private set; }
        public double[] Max { get; } = new double[5];
        public string First { get; private set; } = "";
        public void Compare(string where, ReadOnlySpan<float> expected, ReadOnlySpan<float> actual)
        {
            if (expected.Length != actual.Length) throw new InvalidDataException($"{where} expected {expected.Length}, got {actual.Length}");
            Count += expected.Length/Packed.Stride;
            for (int i = 0; i < expected.Length; i++)
            {
                if (actual[i] == expected[i]) continue;
                int column = i%Packed.Stride;
                int group = column switch { <3 => 0, <6 => 1, <8 => 2, <11 => 3, _ => 4 };
                double delta = Math.Abs((double)actual[i]-expected[i]);
                Max[group] = Math.Max(Max[group],delta);
                if (!(delta <= .0001) && First.Length == 0)
                    First = $"{where} vertex {i/Packed.Stride} column {column} expected {expected[i]:R} got {actual[i]:R}";
            }
        }
        public override string ToString() => $"{Count} {string.Join(" ",Max.Select(x => x.ToString("G6")))} {First}".TrimEnd();
    }

    static T[] Read<T>(BinaryReader b, int count) where T : unmanaged
    {
        T[] a = GC.AllocateUninitializedArray<T>(count);
        b.BaseStream.ReadExactly(MemoryMarshal.AsBytes(a.AsSpan()));
        return a;
    }

    [ArchiveFact]
    public void RebuildIndexedMeshSubmissionsCapturedDuringPrepare()
    {
        var reports = new List<string>();
        var failed = new List<string>();
        foreach (int part in Enumerable.Range(18,39))
        {
            string root = Path.Combine(Folder,part.ToString());
            int frames = Files.Load(Path.Combine(root,"info.json")).Arr().Count;
            Assert.True(frames >= 30);
            var errors = new Errors();
            using var stream = File.OpenRead(Path.Combine(root,"raw.bin"));
            using var b = new BinaryReader(stream);
            long calls = 0;
            while (stream.Position < stream.Length)
            {
                int frame = b.ReadInt32(), points = b.ReadInt32(), faces = b.ReadInt32(), sides = b.ReadInt32();
                int map = b.ReadInt32(), colors = b.ReadInt32(), tags = b.ReadInt32(), normals = b.ReadInt32();
                int output = b.ReadInt32(), uvd = b.ReadInt32(), dims = b.ReadInt32();
                double soft = b.ReadDouble();
                var pos = new Vec(Read<double>(b,3));
                var rot = new Mat(Read<double>(b,9));
                var p = Read<Vec>(b,points);
                var f = Read<long>(b,faces*sides);
                var uv = Read<UV>(b,map);
                var c = Read<Vec>(b,colors);
                var s = Read<double>(b,tags);
                var n = Read<Vec>(b,normals);
                var reference = Read<float>(b,output*Packed.Stride);
                Paint paint = dims%10 == 1 ? c[0] : dims%10 == 3 ? Paint.Corners(c) : c;
                Tags spec = tags == 1 ? s[0] : s;
                var m = new Mesh();
                using (m.At(pos,rot))
                {
                    if (sides == 3) m.Add(p,MemoryMarshal.Cast<long,Face>(f.AsSpan()),uv,paint,"test",soft,spec,n,uvd == 3,dims/10 == 3);
                    else if (sides == 4) m.Add(p,MemoryMarshal.Cast<long,Quad>(f.AsSpan()),uv,paint,"test",soft,spec,n,uvd == 3,dims/10 == 3);
                    else throw new InvalidDataException("Invalid face width");
                }
                errors.Compare($"{part} f{frame} call {calls}",reference,m.Batches.TryGetValue("test",out var blocks)
                    ? blocks.Single() : []);
                calls++;
            }
            Assert.True(calls > 0 && errors.Count > 0);
            if (errors.First.Length != 0) failed.Add(errors.First);
            reports.Add($"{part} {frames} {calls} {errors}");
        }
        File.WriteAllLines(Path.Combine(Folder,"raw.txt"),reports);
        Assert.True(failed.Count == 0,string.Join("\n",failed));
    }

    [ArchiveFact]
    public void WholePreparedLayersIncludingActingAndMovingProps()
    {
        int[] films = [31,47,53,56];
        foreach (int part in films) CheckLayers(part);
    }

    public static void CheckLayers(int part)
    {
        var ctx = new Context(Program.Home,["direct",part.ToString(),"compile"]) { Episode = part };
        using var play = new Play(ctx,Directed.Compile(ctx,false));
        string root = Path.Combine(Folder,part.ToString());
        using var stream = File.OpenRead(Path.Combine(root,"layers.bin"));
        using var reader = new BinaryReader(stream);
        var lines = new List<string>();
        var failed = new List<string>();
        foreach (var item in Files.Load(Path.Combine(root,"info.json")).Arr())
        {
            var sample = item.Obj();
            int frame = sample.I("frame");
            var layers = sample.A("layers");
            var picture = play.Prepare(frame);
            Assert.Equal(sample.S("shot"),picture.Camera.Shot);
            Assert.Equal(layers.Count,picture.Layers.Length);
            var errors = new Errors();
            for (int i = 0; i < layers.Count; i++)
            {
                var expected = layers[i].Obj();
                var mesh = expected.O("mesh");
                var found = picture.Layers[i];
                var current = found.Mesh ?? [];
                Assert.True(mesh.Keys().SequenceEqual(current.Keys),
                    $"{part} f{frame} layer {i} expected {string.Join(",",mesh.Keys())} got {string.Join(",",current.Keys)}");
                foreach (var (key,count) in mesh)
                    errors.Compare($"{part} f{frame} layer {i} {key}",Read<float>(reader,count.Int()),current[key]);
                if (expected["bind"] is JsonObject bind)
                    Assert.True(JsonNode.DeepEquals(bind,Data.Node(found.Bind)),$"{frame} actor textures {bind} {Data.Node(found.Bind)}");
                if (expected["uniforms"] is JsonObject uniforms)
                    foreach (var (k,v) in uniforms)
                        CompareUniform(v,Data.Node(found.Uniforms![k]),$"{frame} {k}");
            }
            lines.Add($"{frame} {sample.S("shot")} {errors}");
            if (errors.First != "") failed.Add(errors.First);
        }
        Assert.Equal(stream.Length,stream.Position);
        File.WriteAllLines(Path.Combine(root,"layers.txt"),lines);
        Assert.True(lines.Count >= 30);
        Assert.True(failed.Count == 0,string.Join("\n",failed.Take(5)));
    }

    static void CompareUniform(JsonNode? expected, JsonNode? actual, string key)
    {
        if (expected is JsonArray values)
        {
            var other = actual.Arr();
            Assert.Equal(values.Count,other.Count);
            for (int i = 0; i < values.Count; i++) CompareUniform(values[i],other[i],key);
        }
        else if (expected.IsNumber()) Assert.True(Math.Abs(expected.Num()-actual.Num()) < .0001,$"{key}: {expected} {actual}");
        else Assert.True(JsonNode.DeepEquals(expected,actual),key);
    }
}
