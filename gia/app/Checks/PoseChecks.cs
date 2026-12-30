using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class PoseChecks
{
    /// Include the exact packed vertex bytes and every binding, camera and draw instruction in the repeat check.
    public static string Digest(PictureFrame frame, JsonObject shot)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        void Put(object item) => hash.AppendData(Directed.Encode(item));
        Put(new { frame.Frame, frame.Set, frame.Camera, frame.Car, frame.Values, shot });
        foreach (var layer in frame.Layers)
        {
            Put(new { layer.Bind, layer.Uniforms, count = layer.Mesh?.Count });
            if (layer.Mesh == null) continue;
            foreach (var (name, vertices) in layer.Mesh)
            {
                Put(new { name, count = vertices.Length });
                hash.AppendData(MemoryMarshal.AsBytes(vertices.AsSpan()));
            }
        }
        return Convert.ToHexStringLower(hash.GetHashAndReset());
    }

    /// Seek to the middle and back. Driver jitter is allowed only en route to a bit-exact repeat.
    public static JsonObject RandomAccess(Play play, Renderer? scope = null)
    {
        using var own = scope == null ? new Renderer(play, 720, 4) : null;
        var render = scope ?? own!;
        (string Digest, byte[] Pixels) Frame(int f)
        {
            var prepared = play.Prepare(f);
            return (Digest(prepared, play.Cut[f]), render.Render(prepared));
        }
        return Repeat(play.Frames, Frame);
    }

    public static JsonObject Repeat(int frames, Func<int,(string Digest,byte[] Pixels)> render)
    {
        var (digest, first) = render(0);
        List<int> jitter = [];
        for (int i = 0; i < 6; i++)
        {
            render(frames / 2);
            var (again, image) = render(0);
            Require(again == digest, "frame 0", "random access changed the geometry or camera");
            Require(image.Length == first.Length && image.Length % 3 == 0, "frame 0", "random access changed the resolution");
            if (first.AsSpan().SequenceEqual(image)) return Object(new { inputSHA = digest, exact = true, retryPixels = jitter });
            int count = 0, largest = 0;
            for (int p = 0; p < image.Length; p += 3)
            {
                int diff = 0;
                for (int k = p; k < p+3; k++) diff = Math.Max(diff, Math.Abs(first[k]-image[k]));
                if (diff > 0) count++;
                largest = Math.Max(largest, diff);
            }
            Require(largest == 1 && count <= 2, "frame 0", "random access changed the image");
            jitter.Add(count);
            first = image;
        }
        throw new Failure("frame 0 never repeated exactly across a seek");
    }

    public static JsonObject Smoke(Play play, Renderer scope)
    {
        var repeat = RandomAccess(play, scope);
        var ctx = play.Context;
        var assembly = typeof(Play).Assembly;
        Type[] live = [typeof(Look), typeof(Model), typeof(Ensemble), typeof(Sound), typeof(Directed)];
        Require(live.All(type => type.Assembly == assembly) &&
            AppDomain.CurrentDomain.GetAssemblies().Count(a => a.GetName().Name == assembly.GetName().Name) == 1,
            "imports", "use a single live film module");
        var loaded = new Dictionary<string, string>(StringComparer.Ordinal);
        void Add(string name, string file)
        {
            string path = Files.Inside(ctx.Home, file);
            Require(File.Exists(path) && !path.Contains("/archive/corner/") && !path.Contains("/discard/") &&
                !loaded.ContainsValue(path), "imports", "use only live modules");
            loaded.Add(name, path);
        }
        Add("engine", assembly.Location);
        foreach (string folder in new[] { ctx.Film, ctx.House })
            foreach (string path in Directory.EnumerateFiles(folder, "*.lua").Order())
            {
                string module = (folder == ctx.House ? "house." : "") + Path.GetFileNameWithoutExtension(path);
                if (play.Lua.Present(module)) Add(module, path);
            }
        var paths = loaded.ToDictionary(pair => pair.Key, pair => Path.GetRelativePath(ctx.Home, pair.Value));
        return Object(new { paths, randomAccess = repeat, gpu = scope.Device });
    }
}
