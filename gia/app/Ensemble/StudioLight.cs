using System.Text.Json.Nodes;

namespace Gia;

public static partial class Studio
{
    public const string Shadows = """

uniform int shadeCount;
uniform vec4 shadeAt[32], shadeShape[32];
float contactShade(vec3 p) {
    float light=1.;
    for (int i=0; i<shadeCount; ++i) {
        vec3 d=p-shadeAt[i].xyz;
        vec4 shape=shadeShape[i];
        vec2 q=mat2(shape.w,shape.z,-shape.z,shape.w)*d.xz;
        float height=smoothstep(-.18,0.,d.y)*(1.-smoothstep(.005,.04,d.y));
        light*=1.-shadeAt[i].w*height*zone(q,vec2(0.),shape.xy);
    }
    return max(.18,light);
}

""";
    public const string Paint = "\nint episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) { return stagePaint(id,c,n,v,loc); }\n";

    /// Resolve a house lighting preset or a film's own light into stage uniforms and a sky colour.
    public static (Dictionary<string, object> Uniforms, Vec Sky) Lit(JsonNode light, JsonObject lights)
    {
        if (light.IsString())
        {
            string name = light.Str();
            light = lights[name] ?? throw new Failure($"Choose a light from {string.Join(", ", lights.Keys())}, not {name}");
        }
        var d = light.Obj();
        var sun = Vec.From(d["sun"]);
        var far = d["far"].Doubles();
        Dictionary<string, object> uniforms = new()
        {
            ["stageCool"] = Vec.From(d["cool"]), ["stageWarm"] = Vec.From(d["warm"]),
            ["stageSun"] = sun / sun.Length, ["stageCar"] = Vec.From(d["car"]),
            ["stageHaze"] = d["haze"].Doubles(), ["stageAir"] = new Vec(far[0], far[1], d["street"].Num())
        };
        return (uniforms, Vec.From(d["sky"]));
    }

    public static Dictionary<string, float[]> Plain(Mesh mesh, int number) => Plain(mesh.Pack(), number);

    /// Give only the unnumbered vertices a material without changing shared layers.
    public static Dictionary<string, float[]> Plain(IReadOnlyDictionary<string, float[]> mesh, int number)
    {
        var result = new Dictionary<string, float[]>(mesh);
        foreach (var (key, vertices) in mesh)
        {
            var rows = vertices;
            for (int i = 11; i < rows.Length; i += Packed.Stride)
                if (rows[i] == 0)
                {
                    if (ReferenceEquals(rows, vertices)) result[key] = rows = (float[])vertices.Clone();
                    rows[i] = number;
                }
        }
        return result;
    }
}
