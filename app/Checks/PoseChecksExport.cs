using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class PoseChecks
{
    /// Cover both ends of each appearance, every acting peak and the film's own requests.
    public static Dictionary<string,SortedSet<int>> Samples(Play play, JsonObject? extra = null)
    {
        var result = play.Show.Animation.Actors.Keys.ToDictionary(k => k, _ => new SortedSet<int>());
        foreach (var shot in play.Shots)
            foreach (var key in shot.A("visible").Strings())
            {
                Require(result.TryGetValue(key, out var frames),key,"unknown pose ID");
                frames.Add(shot.I("start"));
                frames.Add(shot.I("end")-1);
            }
        foreach (var (_,item) in play.Show.Plan.Beats)
        {
            var beat = item.Obj();
            if (result.TryGetValue(beat.S("actor"), out var frames)) frames.Add(beat["peak"].Int());
        }
        foreach (var (key,values) in extra ?? play.Checks.O("poses"))
        {
            Require(result.TryGetValue(key, out var frames),key,"unknown pose ID");
            foreach (var f in values.Arr())
            {
                Require(f.IsInt(), key,"out of range pose");
                frames.Add(f.Int());
            }
        }
        foreach (var (key,frames) in result)
        {
            if (frames.Count == 0) frames.Add(0);
            Require(frames.Min >= 0 && frames.Max < play.Frames,key,"out of range pose");
        }
        return result;
    }

    /// Write the live dressed triangles in their actual pose with independent accessors for each material.
    public static JsonObject Export(Play play, string key, int frame, string dest)
    {
        Require(Directions.Identifier(key) && (uint)frame < play.Frames,key,"invalid posed mesh request");
        string path = Files.Inside(play.Context.Out,dest,$"{key}-{frame:D3}.glb");
        var (_,mesh) = play.Person(key,frame);
        var writer = new GlbWriter();
        List<GlbPrimitive> parts = [];
        double[] low = [double.PositiveInfinity,double.PositiveInfinity,double.PositiveInfinity];
        double[] high = [double.NegativeInfinity,double.NegativeInfinity,double.NegativeInfinity];
        foreach (var (name,v) in mesh.Pack())
        {
            Require(v.Length > 0 && v.Length % (3*Packed.Stride) == 0 && v.All(float.IsFinite),
                $"{key}, frame {frame}, {name}","invalid triangle mesh");
            int n = v.Length/Packed.Stride;
            Vec[] points = new Vec[n], normals = new Vec[n];
            UV[] uv = new UV[n];
            Face[] faces = new Face[n/3];
            for (int i = 0, p = 0; i < n; i++, p += Packed.Stride)
            {
                points[i] = new(v[p],v[p+1],v[p+2]);
                for (int j = 0; j < 3; j++)
                {
                    low[j] = Math.Min(low[j],v[p+j]);
                    high[j] = Math.Max(high[j],v[p+j]);
                }
                float x = v[p+3], y = v[p+4], z = v[p+5];
                float size = Math.Max(1e-10f,MathF.Sqrt(x*x+y*y+z*z));
                x /= size;
                y /= size;
                z /= size;
                normals[i] = MathF.Sqrt(x*x+y*y+z*z) < .8f ? Vec.UnitY : new(x,y,z);
                uv[i] = new(v[p+6],v[p+7]);
                if (i%3 == 0) faces[i/3] = new(i,i+1,i+2);
            }
            int material = writer.Material(name,[.68,.64,.56,1]);
            parts.Add(new(points,normals,faces,material,uv));
        }
        Require(parts.Count > 0,key,"empty posed mesh");
        writer.Mesh(key,parts);
        var doc = writer.Document;
        doc["nodes"] = new JsonArray(Object(new { name = key, mesh = 0 }));
        doc.A("scenes")[0].Obj()["nodes"] = new JsonArray(0);
        foreach (string field in new[] {"skins","animations","samplers","images","textures"}) doc.Remove(field);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        writer.Save(path);
        var read = Glb.Read(path).Document;
        int triangles = read.A("meshes")[0].Obj().A("primitives").Sum(p => read.A("accessors")[p.Obj().I("indices")].Obj().I("count")/3);
        Require(triangles > 0,$"{key}, frame {frame}","empty posed mesh");
        return Object(new { name = Path.GetFileName(path), sha256 = Files.Sha(path), triangles, bounds = new[] {low,high} });
    }
}
