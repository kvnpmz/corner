namespace Gia;

public static class Geometry
{
    /// Dress a cast member and measure the mesh for one of the two stages.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("portrait glb", "cast path");
        args.Require(0);
        var key = args.Get("cast") ?? throw Failure.Usage("Choose a cast member with --cast");
        var path = args.Get("path") ?? "ensemble";
        var result = new Result();
        int vertices, triangles, maps;
        string[] textures;
        if (path == "legacy")
        {
            if (key is not ("M" or "G" or "D")) throw Failure.Usage("Choose M, G or D for the earlier stage");
            var (batch, library) = Players.Specimen(key);
            var parts = batch.Pack();
            vertices = parts.Values.Sum(p => p.Vertices.Length / 11);
            triangles = parts.Values.Sum(p => p.Indices.Length / 3);
            textures = parts.Keys.Select(k => k.Texture).Distinct().ToArray();
            maps = library.Count;
            if (args.Has("portrait") || args.Has("glb"))
            {
                string folder = ctx.PathTo(".build","geometry");
                var bundle = new Dictionary<string,byte[]>();
                if (args.Has("portrait"))
                    bundle[key+".png"] = Sheets.Plain(Stage.Portrait(batch,library),288,512).Png;
                if (args.Has("glb")) bundle[key+".glb"] = StageSnapshot.Encode(batch,key,library);
                Directed.Publish(folder,bundle);
                foreach (var name in bundle.Keys)
                {
                    string file = Files.Inside(folder,name);
                    result.Artifacts[Path.GetExtension(file)[1..]] = file;
                    result.Note(file);
                }
            }
        }
        else if (path == "ensemble")
        {
            if (args.Has("portrait") || args.Has("glb"))
                throw Failure.Usage("Use --path legacy to paint or export a figure from the early cast");
            if (key is not ("M" or "G" or "C" or "F")) throw Failure.Usage("Choose M, G, C or F for the ensemble");
            var figure = Figure.Create(key);
            var palette = Ensemble.Materials([figure]);
            var pose = Perform.Pose(Perform.Row(("y",.92), ("lx",.37), ("ly",.59), ("lz",.2), ("rx",-.37), ("ry",.59), ("rz",.2)),0);
            var mesh = new Mesh();
            figure.Draw(mesh,pose,0);
            var parts = mesh.Pack();
            vertices = parts.Values.Sum(p => p.Length / Packed.Stride);
            triangles = vertices / 3;
            textures = parts.Keys.ToArray();
            maps = palette.Plain.Count + palette.Library.Count;
        }
        else throw Failure.Usage("Choose ensemble or legacy for --path");
        result.Note($"{key} on {path} has {vertices} vertices, {triangles} triangles and {maps} available maps");
        result.Data["geometry"] = new { cast = key, path, vertices, triangles, maps, textures };
        return result;
    }
}
