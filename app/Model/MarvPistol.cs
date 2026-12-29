using static Gia.Model;

namespace Gia;

/// The painted close-up, rigid prop and flash. Local frames start at zero and +X points forward.
public static partial class MarvPistol
{
    public const string Folder = "library/props/marv_pistol";
    public const string Take = Folder + "/marv_pistol.glb";
    public const string Prop = Folder + "/pistol_400_painted.glb";
    public const string Flash = Folder + "/muzzle_flash.glb";
    public const string Sound = Folder + "/sync.wav";
    public const string Prefix = "marv_pistol/";
    public const int Frames = 84, Peak = 31;
    public static readonly Vec Muzzle = new(.108, .1197, 0);
    public static string[] Inputs() => [Take, Prop, Flash, Sound, "app/Model/Glb.cs"];

    static readonly Lazy<Clip> take = new(() => Load(Take, Frames, 30));
    static readonly Lazy<Clip> prop = new(() => Load(Prop, 1, 30));
    static readonly Lazy<Clip> flash = new(() => Load(Flash, 21, 120));

    /// Load the six embedded paintings from the approved take.
    public static Dictionary<string, PaintMap> Maps()
    {
        var glb = Glb.Read(Path.Combine(Program.Home, Take));
        Dictionary<string, PaintMap> maps = [];
        foreach (var node in glb.Document.A("images"))
        {
            var image = node.Obj();
            maps.Add(Prefix + image.S("name"), Art.Decode(glb.Bytes(image["bufferView"].Int())));
        }
        return maps;
    }

    /// Return the take's muzzle transform. The first column follows the barrel.
    public static (Vec Position, Mat Linear) MuzzleAt(int frame)
    {
        if ((uint)frame >= Frames) throw new ArgumentOutOfRangeException(nameof(frame), "Frame outside the pistol take.");
        var transform = take.Value.Muzzle[frame];
        return (transform.Position, transform.Linear);
    }

    /// Draw a local 30 fps frame under the current placement. The rigid prop remains visible at every frame.
    public static void Draw(Mesh m, int frame = 0, string asset = Take)
    {
        if (asset == Take && (uint)frame >= Frames || asset == Flash && (uint)frame >= 5) return;
        var clip = asset switch
        {
            Take => take.Value, Prop => prop.Value, Flash => flash.Value,
            _ => throw new ArgumentException("Unknown pistol asset.", nameof(asset))
        };
        int t = asset == Prop ? 0 : asset == Flash ? frame * 4 : frame;
        double pulse = asset != Take ? 0 : t switch { Peak => 1, Peak + 1 => .19, _ => 0 };
        Vec light = pulse == 0 ? default : clip.Muzzle[t].Position + clip.Muzzle[t].Linear.Col(0) * .023;
        foreach (var part in clip.Parts)
        {
            var (origin, linear) = part.Transforms[t];
            if (linear == default) continue;
            int k = part.Points.Length == 1 ? 0 : t;
            var points = part.Points[k];
            var normals = part.Normals[k];
            var normalMatrix = InverseTranspose(linear);
            bool bounce = pulse != 0 && part.Tag > 0;
            var tint = part.Tag == 5 || bounce ? new Vec[points.Length] : null;
            using var positions = new MeshBuffer<Vec>(points.Length);
            using var directions = new MeshBuffer<Vec>(points.Length);
            for (int i = 0; i < points.Length; i++)
            {
                Vec p = positions.Span[i] = linear.TransformRow(points[i]) + origin;
                Vec n = normalMatrix.TransformRow(normals[i]);
                directions.Span[i] = n /= Math.Max(n.Length, 1e-10);
                if (tint == null) continue;
                Vec c = part.Tag == 5 ? part.Tint * (.94 + .24 * n.Y) : part.Tint;
                if (bounce)
                {
                    Vec toLight = light - p;
                    double distance = toLight.Length;
                    double facing = toLight.Dot(n) / Math.Max(distance, 1e-6);
                    double amount = pulse * .0211 * (.109 + Math.Max(0, facing)) / (.00165 + distance * distance);
                    c += amount * new Vec(1, .39, .089);
                }
                tint[i] = c;
            }
            Paint colour = tint == null ? part.Tint : tint;
            m.Add(positions.Span, part.Faces, part.Map, colour, part.Texture, spec: part.Tag, n: directions.Span);
        }
    }

    static Mat InverseTranspose(Mat linear)
    {
        var (a, b, c) = linear;
        var cofactor = new Mat(b.Cross(c), c.Cross(a), a.Cross(b));
        double determinant = a.Dot(cofactor.R0);
        if (determinant == 0) throw new InvalidDataException("Singular pistol transform.");
        return cofactor / determinant;
    }

    /// Draw the prop and each shot's flash at its resolved frame.
    public static void Show(Mesh m, int frame, IEnumerable<int> shots, double flash = 1)
    {
        Draw(m, asset: Prop);
        foreach (int shot in shots)
        {
            using var at = m.At(Muzzle, flash * Mat.Identity);
            Draw(m, frame - shot, Flash);
        }
    }
}
