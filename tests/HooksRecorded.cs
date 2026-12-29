using System.Text.Json.Nodes;

namespace Gia.Tests;

/// Author-written functions from untranslated films, sampled without reading compiled movement or cameras.
public sealed class RecordedHooks : IFilmHooks
{
    private readonly JsonObject bases;
    private readonly JsonObject cameras;
    private readonly JsonObject props;
    public string[] Columns { get; }

    public RecordedHooks(string directory)
    {
        var source = JsonNode.Parse(File.ReadAllBytes(Path.Combine(directory, "hooks.json"))).Obj();
        Columns = source["columns"].Strings();
        bases = source["base"].Obj();
        cameras = source["camera"].Obj();
        props = source["prop"].Obj();
    }

    public JsonNode? Base(string actor, int frame, double[] speech) =>
        bases.Count == 0 ? null : bases[actor].Arr()[frame]?.DeepClone();

    public double[] Camera(int frame, JsonObject shot) =>
        cameras[shot["id"].Str()].Arr()[frame - shot["start"].Int()].Doubles();

    public (Vec, Mat) Prop(string name, int frame)
    {
        var result = props[name].Arr()[frame].Arr();
        return (Vec.From(result[0]), Mat.From(result[1]));
    }
}
