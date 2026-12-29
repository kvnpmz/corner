using System.Text.Json.Serialization;

namespace Gia;

public readonly record struct Foot(Vec Ankle, Mat Toe, Mat? Pole = null);

/// Wrist, elbow guide, palm and finger settings for one hand.
public sealed record Arm
{
    public Vec Wrist { get; set; }
    public Vec Guide { get; set; }
    public Vec Fwd { get; set; }
    public Vec Palm { get; set; }
    public Vec[] Curl { get; set; } = [];
    public double[] Spread { get; set; } = [];
    public Vec Thumb { get; set; }
    public double Oppose { get; set; }

    public static Arm Lerp(Arm a, Arm b, double t)
    {
        var curl = new Vec[a.Curl.Length];
        for (int i = 0; i < curl.Length; i++) curl[i] = Motion.Mix(a.Curl[i], b.Curl[i], t);
        return new()
        {
            Wrist = Motion.Mix(a.Wrist, b.Wrist, t), Guide = Motion.Mix(a.Guide, b.Guide, t),
            Fwd = Motion.Mix(a.Fwd, b.Fwd, t), Palm = Motion.Mix(a.Palm, b.Palm, t),
            Curl = curl, Spread = Motion.Mix(a.Spread, b.Spread, t),
            Thumb = Motion.Mix(a.Thumb, b.Thumb, t), Oppose = Motion.Mix(a.Oppose, b.Oppose, t)
        };
    }
}

/// The fitted pose and any constraints installed by this set.
public sealed partial record Pose
{
    public double T { get; set; }
    public int Frame { get; set; }
    public double[] Row { get; set; } = [];
    public Dictionary<string, Mat> R { get; set; } = new();
    public Dictionary<string, Vec> P { get; set; } = new();
    public Vec S { get; set; }
    public Mat C { get; set; }
    public Vec H { get; set; }
    public double Turn { get; set; }
    public bool Rail { get; set; }
    public double Sit { get; set; }
    public double Blink { get; set; }
    public double Smile { get; set; }
    public double Brow { get; set; }
    public double Gaze { get; set; }
    public double Look { get; set; }
    public double Talk { get; set; }
    public double Round { get; set; }
    public double Wide { get; set; }
    public Vec Origin { get; set; }
    public Mat Seat { get; set; }
    public Dictionary<string, Vec> Swing { get; set; } = new();
    [JsonIgnore] public Action<string, Vec[]>? Touch { get; set; }
    [JsonIgnore] public Action<Vec[]>? Press { get; set; }
    [JsonIgnore] public Action<Vec[], Face[]>? PressCoat { get; set; }
}
