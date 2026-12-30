using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Encodings.Web;

namespace Gia;

public static partial class Files
{
    public static readonly JsonSerializerOptions Json = new()
    {
        Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
        IncludeFields = true,
        MaxDepth = 256
    };
    public static readonly JsonSerializerOptions Pretty = new(Json) { WriteIndented = true };

    public static JsonNode Load(string path) =>
        JsonNode.Parse(File.ReadAllBytes(path)) ?? throw new Failure($"Missing data in {path}");

    public static string Sha(string path)
    {
        using var file = File.OpenRead(path);
        return Convert.ToHexStringLower(SHA256.HashData(file));
    }

    public static string Digest(string text) => Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(text)));

    /// Replace a record only once its new contents have been written in the same directory.
    public static void Write(string path, string text, bool replace = true)
    {
        var parent = Path.GetDirectoryName(Path.GetFullPath(path))!;
        Directory.CreateDirectory(parent);
        var tmp = Path.Combine(parent, "." + Path.GetRandomFileName());
        try
        {
            File.WriteAllText(tmp, text);
            File.Move(tmp, path, replace);
        }
        finally { File.Delete(tmp); }
    }

    public static void Save(string path, object data, bool replace = true) =>
        Write(path, JsonSerializer.Serialize(data, Pretty) + "\n", replace);

    /// Keep project writes beneath the selected folder and reject linked path components.
    public static string Inside(string root, params string[] parts)
    {
        root = Path.TrimEndingDirectorySeparator(Path.GetFullPath(root));
        var path = Path.GetFullPath(Path.Combine([root, ..parts]));
        if (path == root) return root;
        if (!path.StartsWith(root + Path.DirectorySeparatorChar, StringComparison.Ordinal))
            throw Failure.Refuse($"Path outside the project: {path}");
        for (var item = path; item != root; item = Path.GetDirectoryName(item)!)
            if (new FileInfo(item).LinkTarget != null)
                throw Failure.Refuse($"Linked path: {item}");
        return path;
    }
}
