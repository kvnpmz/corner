using System.Text.Json.Nodes;

namespace Gia;

public sealed class SceneSetup(JsonObject scene, JsonObject house)
{
    public JsonObject Scene { get; } = scene;
    public JsonObject House { get; } = house;
    public JsonObject Actors { get; } = scene["actors"].Obj();
    public JsonObject Marks { get; } = scene.O("marks");
    public JsonObject Own { get; set; } = new();
    public JsonObject Here { get; set; } = new();
    public JsonObject Props { get; set; } = new();
    public HashSet<string> Known { get; } = [..scene["actors"].Obj().Keys(), ..scene.O("marks").Keys()];
    public JsonObject? Stage { get; set; }

    /// Read the house tables anew for each film, independently of its own hooks.
    public static JsonObject ReadHouse(string folder)
    {
        using var lua = new FilmLua(folder, folder);
        var tables = new JsonObject();
        foreach (var module in new[] { "gestures", "acting", "business", "footwork" })
            foreach (var (key, row) in lua.Read(module).Obj())
                tables.Add(key, row?.DeepClone());
        return tables;
    }
}

public sealed record ScenePlan(SceneSetup Setup, JsonArray Events, JsonObject Board, JsonObject Beats, JsonObject Specs, string[] Columns)
{
    public int Frames => Board["frames"].Int();
}

public interface IFilmHooks
{
    JsonNode? Base(string actor, int frame, double[] speech);
    double[] Camera(int frame, JsonObject shot);
    (Vec, Mat) Prop(string name, int frame);
}
