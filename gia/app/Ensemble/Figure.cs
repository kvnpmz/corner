using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Model;

namespace Gia;

public static partial class Ensemble
{
    /// Number of inputs for each operation in the character contract, including its rig or adapter.
    public static JsonObject Operations => Data.Object(new { paint=1, cast=2, pose=2, build=3, dress=3 });

    public static Dictionary<string, Figure> Register(IEnumerable<string> actors, int part, JsonObject? custom = null)
    {
        var keys = actors.ToArray();
        var result = new Dictionary<string, Figure>(StringComparer.Ordinal);
        if (custom != null && custom.Any(x => !keys.Contains(x.Key))) throw new Failure("cast: unlisted character override");
        foreach (string key in keys)
        {
            if (!Directions.Identifier(key))
                throw new Failure($"{key}: give this character an identifier");
            var item = custom?[key];
            string? adapter = item is JsonObject arg ? arg["adapter"]?.Str() : item?.Str();
            if (!result.TryAdd(key, Figure.Create(key, part, adapter, item as JsonObject))) throw new Failure($"{key}: duplicate character");
        }
        return result;
    }
}

public sealed record FigureDesign
{
    public const string MarvHead = "marv.npz";
    public int? Seed { get; init; }
    public Vec? LocksTint { get; init; }
    public string? Cloth { get; init; }
    public double[]? Print { get; init; }
    public string Words { get; init; } = Shirts.Words;
    public bool CustomDress { get; init; }
    public string Head { get; init; } = MarvHead;
    public string? Rest { get; init; }
    public int Face { get; init; } = 1;
    public int Coat { get; init; } = 7;
    public bool Ring { get; init; } = true;
    public string HeadMap { get; init; } = "head";
    public string HairMap { get; init; } = "locks";
    public string SkinMap { get; init; } = "flesh";
    public string BandMap { get; init; } = "rib";
    public string CoatMap { get; init; } = "shell";
    public string LegsMap { get; init; } = "twill";
    public string ShoesMap { get; init; } = "elm";
    public string? EyeMap { get; init; }
    public string Hand { get; init; } = "bb774b";
    public string Band { get; init; } = "312d39";
    public double[] Tones { get; init; } = [.54, .97, 1.04, .80, .67];
    public string Seat { get; init; } = "353544";
    public string Legs { get; init; } = "424454";
    public UV SeatTile { get; init; } = (2.6, .65);
    public UV LegsTile { get; init; } = (1.9, 3.8);
    public string[] Shoes { get; init; } = ["211b23", "201d26", "41302c", "805139", "663d2e", "55322a", "3d2929", "32212a"];
    public string Hair { get; init; } = "study";
    public string Fit { get; init; } = "study";
    public bool FitBack { get; init; }
    public string? Cuffs { get; init; }
    public string? Tie { get; init; }
    public bool Crown { get; init; }
    public bool Shirt { get; init; }
    public bool Dress { get; init; }
    public double Lean { get; init; } = 1;
    public Vec CrownCentre { get; init; } = (-3, 93, -6);
    public Mat CrownTilt { get; init; } = Rz(-9) * Rx(-7);

    internal FigureDesign FitFor(string key, JsonObject fit)
    {
        Data.Fields(fit, "adapter seed band cuffs hand tie ring crown locks_tint cloth print words dress", key);
        string? Choice(string field, string? original)
        {
            if (!fit.TryGetPropertyValue(field, out var node)) return original;
            if (node == null || !node.IsString() && !node.Bool()) return null;
            return node.Str();
        }
        string Colour(string value)
        {
            Data.Require(Regex.IsMatch(value, @"\A[A-Fa-f0-9]{6}\z"), key, "supply six hex digits for a colour");
            return value;
        }
        int? seed = fit["seed"]?.Int();
        Data.Require(seed == null || seed is >= 0 and <= int.MaxValue-100, key, "use a nonnegative seed");
        string? tie = Choice("tie", Tie), cuffs = Choice("cuffs", Cuffs), cloth = fit["cloth"]?.Str();
        Data.Require(tie is null or "tie" or "bow", key, "choose tie, bow or false");
        Data.Require(cloth == null || cloth.Length is > 0 and <= 256, key, "give the cloth a short texture name");
        Vec? tint = fit["locks_tint"] == null ? null : Vec.From(fit["locks_tint"]);
        if (tint is Vec t)
            Data.Require(t.X is >= 0 and <= 100 && t.Y is >= 0 and <= 100 && t.Z is >= 0 and <= 100,
                key, "use a nonnegative RGB multiplier for the locks");
        double[]? print = fit["print"]?.Doubles();
        Data.Require(print == null || print is [>0, _], key, "give a print width and offset");
        if (fit.ContainsKey("words"))
        {
            Data.Require(key is "M" or "G" && (Shirt || print != null), key, "put the words on a series shirt or a printed top");
            Data.Require(fit["words"].IsString() && !string.IsNullOrWhiteSpace(fit.S("words")), key, "give the words for the print");
        }
        return this with
        {
            Seed = seed, Band = Colour(fit.S("band", Band)), Cuffs = cuffs == null ? null : Colour(cuffs),
            Hand = Colour(fit.S("hand", Hand)), Tie = tie, Ring = fit.B("ring", Ring), Crown = fit.B("crown", Crown),
            Cloth = cloth, Print = print, Words = fit.S("words",Words), LocksTint = tint, CustomDress = fit.B("dress")
        };
    }

    internal static FigureDesign Series(string key, string adapter)
    {
        bool women = adapter == "women", gus = women || key == "G" || adapter == "gus";
        bool shirt = adapter == "shirt", dinner = key == "M" && adapter is "formal" or "tux";
        bool regalia = adapter is "marv" or "gus";
        return new()
        {
            Head = gus ? "gus.npz" : MarvHead, Rest = gus ? MarvHead : null,
            Face = gus ? 11 : 1, Coat = 17, Ring = false, Hair = women ? "women" : gus ? "gus" : "study",
            Fit = women ? key == "C" ? "shape" : "bob" : "study", FitBack = true,
            HeadMap = gus ? key + "head" : "head", HairMap = gus ? key + "locks" : "locks",
            BandMap = "cloth", CoatMap = key + "front", LegsMap = key + "weave", EyeMap = "eye" + key,
            Hand = women ? key == "C" ? "b26f54" : "844530" : gus ? "844d2a" : "bb774b",
            Band = shirt ? gus ? "f3ecde" : "262231" : dinner ? "fff4de" : "d9ccb0",
            Tones = [.70, .97, 1.04, .94, .84], Seat = "c9c9c9", Legs = "ffffff",
            SeatTile = (3, .65), LegsTile = (2, 3.8),
            Shoes = gus ? ["16130f", "17130f", "2b1d16", "4f3020", "44291c", "3a231a", "2b1b17", "241612"]
                : ["060817", "0e0e14", "181617", "252128", "17181c", "12121a", "211c21", "121112"],
            Cuffs = shirt ? gus ? "f8eee2" : "20202c" : adapter == "tux" ? "fbebd5" : "d9ccb0",
            Crown = regalia, Tie = regalia ? "tie" : dinner ? "bow" : null,
            Shirt = shirt, Dress = women, Lean = gus && !women ? -1 : 1,
            CrownCentre = gus ? (2, 112, -8) : (-3, 93, -6),
            CrownTilt = gus ? Rz(10) * Rx(-5) : Rz(-9) * Rx(-7)
        };
    }
}

/// A fitted character. Make one per drawing worker to keep the cloth and seated-pose caches local.
public sealed partial class Figure
{
    public string Key { get; }
    public string Adapter { get; }
    public FigureDesign Design { get; }
    public Dictionary<string, string> Bind { get; }
    public Vec Eye { get; }
    internal Guest? Guest { get; set; }
    internal Action<Mesh, Pose>? DrawOverride { get; set; }
    public Action<Mesh, Pose>? FaceOverride { get; set; }
    public Action<Mesh, Pose>? DressOverride { get; set; }
    public Action<Pose, Vec[]>? FinishExpression { get; set; }
    public Action<Mesh, Pose>? Details { get; set; }
    public static Rig Rig => Perform.Rig;
    public Vec[] Base { get; }
    public Vec[] Rest { get; }
    readonly Vec[] close, smile, brow, inner, squint;
    readonly int[] edge;
    readonly Neck neck;
    readonly HairStyle hair;
    readonly Rigid upper, tongue, band;
    readonly Npz pattern;

    public static Figure Create(string key, int part = 56, string? adapter = null, JsonObject? fit = null)
    {
        var (name,design) = Style(key,part,adapter,fit);
        return new(key,design,name);
    }

    internal static (string Name, FigureDesign Design) Style(string key, int part, string? adapter, JsonObject? fit)
    {
        adapter ??= key switch
        {
            "M" or "G" when part >= Shirts.Since => "shirt",
            "M" => "marv", "G" => "gus", "C" or "F" => "women",
            _ => throw new Failure($"{key}: add a cast adapter")
        };
        if (adapter is "marv" or "tux" && key != "M" || adapter == "gus" && key != "G" ||
            adapter == "shirt" && key is not ("M" or "G")) throw new Failure($"{key}: adapter ID differs");
        if (adapter is not ("marv" or "gus" or "shirt" or "women" or "tux" or "formal" or "bare" or "study"))
            throw new Failure($"{key}: unknown cast adapter {adapter}");
        var design = adapter == "study" ? new FigureDesign() : FigureDesign.Series(key, adapter);
        if (fit != null) design = design.FitFor(key, fit);
        return (adapter, design);
    }

    public Figure(string key, FigureDesign design, string adapter = "study", string? folder = null)
    {
        folder ??= Bones.Cast;
        Key = key;
        Adapter = adapter;
        Design = design;
        Bind = new()
        {
            ["portrait"] = design.Face == 11 ? key + "paint" : "paint",
            ["cloth"] = design.Cloth ?? design.LegsMap, ["skin"] = design.SkinMap, ["key"] = adapter == "study" ? "flat" : key + "key"
        };
        Npz Read(string name) => new(Path.Combine(folder, name));
        var face = Read(design.Head);
        Base = face["base"].Vectors();
        Rest = design.Rest == null ? Base : Read(design.Rest)["base"].Vectors();
        Eye = face["eye"].Vectors()[0];
        edge = face["edge"].Integers();
        if (edge.Length != N || Rest.Length != Base.Length) throw new InvalidDataException("Head and neck sizes differ.");
        close = face["close"].Vectors();
        smile = face["smile"].Vectors();
        brow = face["brow"].Vectors();
        inner = face["inner"].Vectors();
        squint = face["squint"].Vectors();
        neck = MakeNeck(face);
        (upper, tongue) = MakeMouth(face.ContainsKey("mouth") ? face["mouth"].Vectors()[0] : O);
        hair = new(design, Read("hair.npz"));
        pattern = Read("coat.npz");
        band = MakeBand();
    }

    public void Draw(Mesh m, Pose p, int frame)
    {
        p.Frame = frame;
        if (DrawOverride != null) DrawOverride(m, p);
        else
        {
            Build(m, p);
            if (DressOverride != null) DressOverride(m, p);
            else Dress(m, p);
        }
        Details?.Invoke(m, p);
    }

    public void Build(Mesh m, Pose p)
    {
        using (m.At(p.H, p.R["head"] * 1.055))
        {
            if (FaceOverride != null) FaceOverride(m, p);
            else Face(m, p);
        }
        DrawHands(m, p);
    }

    public void Face(Mesh m, Pose p)
    {
        Throat(m, Expression(p), p.S, p.C);
        Mouth(m, p);
        Hair(m, p.T);
        Eyes(m, p);
    }

    public void Hair(Mesh m, double t) => hair.Draw(m, t);

    public void Band(Mesh m) => band.Draw(m);

    internal static void Surface(Mesh m, Vec[] points, int cols, UV[] uv, Paint colour, string tex,
        double tag = 0, double smooth = .48)
    {
        int rows = points.Length / cols, index = 0;
        var faces = new Quad[(rows - 1) * (cols - 1)];
        for (int i = 0; i < points.Length - cols; i++)
            if ((i + 1) % cols != 0) faces[index++] = new(i, i + 1, i + 1 + cols, i + cols);
        m.Add(points, faces, uv, colour, tex, smooth, tag);
    }

    internal static Mat Inverse(Mat m)
    {
        var x = m.R1.Cross(m.R2);
        return Mat.Columns(x, m.R2.Cross(m.R0), m.R0.Cross(m.R1)) / m.R0.Dot(x);
    }
}
