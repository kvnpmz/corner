using System.Text.Json.Nodes;
using System.Text.Json.Serialization;

namespace Gia;

public sealed partial record Pose
{
    public IReadOnlyDictionary<string, double> Channels { get; set; } = new Dictionary<string, double>();
    public JsonObject Items { get; set; } = [];
    public double Chew { get; set; }
    public double Nose { get; set; }
    public double Arch { get; set; }
    public double Flare { get; set; }
    [JsonIgnore] public Vec[] Coat { get; set; } = [];
    [JsonIgnore] public Face[] CoatFaces { get; set; } = [];
    [JsonIgnore] public Face[] ChestFaces { get; set; } = [];
}
