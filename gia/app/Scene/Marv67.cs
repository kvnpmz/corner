using System.Text.Json.Nodes;
using static System.Math;

namespace Gia;

/// Fit one role at staging time, keeping its camera marks, portrait and moving mesh together.
internal interface IRoleFit
{
    string Key { get; }
    Figure Cast(Figure stock);
    Vec HeadOffset(Pose pose, string mark);
    Pose Fit(Pose pose);
    string Portrait { get; }
}

sealed partial class Marv67 : IRoleFit
{
    public string Key => "M";

    public static IRoleFit? Select(Context ctx, ScenePlan plan, JsonObject cast)
    {
        if (ctx.Episode is null or < 67 || !plan.Setup.Actors.ContainsKey("M")) return null;
        var role = cast["M"];
        if (role is JsonObject options)
        {
            if (options.ContainsKey("module") || options.B("dress")) return null;
            role = options["adapter"];
        }
        return role == null || role.Str() == "shirt" ? new Marv67() : null;
    }

    public Figure Cast(Figure stock)
    {
        var design = stock.Design with { Rest = FigureDesign.MarvHead };
        var actor = new Figure(stock.Key, design, stock.Adapter);
        if (actor.Base.Length != 1650) throw new Failure("Marv’s fit needs the series head.");
        foreach (var (i, z) in Nose) actor.Base[i] = actor.Base[i] with { Z = z };
        actor.FinishExpression = ShapeFace;
        actor.FaceOverride = (mesh, pose) =>
        {
            int start = mesh.Batches.GetValueOrDefault(design.HairMap)?.Count ?? 0;
            actor.Face(mesh, pose);
            var locks = mesh.Batches[design.HairMap];
            for (int i = start; i < locks.Count; i++) FitHair(locks[i], pose);
        };
        return actor;
    }

    static double Forehead(double y) => 8 * Clamp((y - 27.5) / 30, 0, 1);

    static double Smooth(double lo, double hi, double value)
    {
        double t = Clamp((value - lo) / (hi - lo), 0, 1);
        return t * t * (3 - 2 * t);
    }

    /// Shape the moving face in millimetres after the head's 1.055 scale.
    static void ShapeFace(Pose pose, Vec[] vertices)
    {
        for (int i = 0; i < vertices.Length; i++)
        {
            var (x, y, z) = vertices[i] * 1055;
            double chin = 4 * Smooth(86, 110, -y) * Smooth(61, 15, Abs(x)) * Smooth(14, 40, z);
            double down = Forehead(y) + chin;
            if (down > 0) vertices[i] = vertices[i] with { Y = vertices[i].Y - down / 1055 };
        }
    }

    /// Lower the scalp and animated locks together and correct normals through the compressed band.
    static void FitHair(float[] vertices, Pose pose)
    {
        var up = pose.R["head"] * Vec.UnitY;
        Vec Get(int i) => new(vertices[i], vertices[i + 1], vertices[i + 2]);
        void Put(int i, Vec v)
        {
            vertices[i] = (float)v.X;
            vertices[i + 1] = (float)v.Y;
            vertices[i + 2] = (float)v.Z;
        }
        for (int i = 0; i < vertices.Length; i += Packed.Stride)
        {
            var point = Get(i);
            double down = Forehead(up.Dot(point - pose.H) * 1000);
            if (down <= 0) continue;
            Put(i, point - up * (down / 1000));
            if (down >= 8) continue;
            var n = Get(i + 3);
            const double stretch = 1 - 8.0 / 30;
            var normal = n + up * ((1 / stretch - 1) * up.Dot(n));
            Put(i + 3, normal.Unit * n.Length);
        }
    }

    static Vec Shift(Pose pose)
    {
        var forward = pose.C * Vec.UnitZ;
        return -.022 * new Vec(forward.X, 0, forward.Z).Unit;
    }

    public Vec HeadOffset(Pose pose, string mark) => Shift(pose) + pose.R["head"] * (mark switch
    {
        "nose" => .009 * Vec.UnitZ,
        "chin" => -.004 * Vec.UnitY,
        _ => Vec.Zero
    });

    public Pose Fit(Pose source)
    {
        var shift = Shift(source);
        var p = source with { H = source.H + shift, P = new(source.P) };
        p.P["head"] += shift;
        p.P["jaw"] += shift;
        var inward = p.C * Vec.UnitZ;
        p.Press ??= _ => { };
        p.PressCoat = (world, faces) =>
        {
            if (source.PressCoat != null) source.PressCoat(world, faces);
            else source.Press?.Invoke(world);
            if (world.Length != 743) throw new Failure("Marv’s fit needs the series shirt.");
            foreach (var (i, weight) in UpperBack) world[i] += inward * (.025 * weight);
        };
        return p;
    }

    /// Blend the opposite temple over the painted forelock only on Marv's portrait.
    public string Portrait => """
        vec3 fitPortrait(vec3 art,vec2 coord,float u,float v) {
            if(artist!=0) return art;
            float farEdge=263.-.70*max(0.,v-119.)-.60*max(0.,v-144.);
            float nearEdge=170.-.32*(v-90.);
            float forelock=smoothstep(nearEdge-7.,nearEdge+12.,u)*(1.-smoothstep(farEdge-3.,farEdge+19.,u))
                          *smoothstep(74.,96.,v)*(1.-smoothstep(165.,179.,v));
            float otherU=438.-.83*(u-195.)+.15*(v-133.);
            vec3 temple=mapAt(portrait,vec2(otherU/627.,coord.y));
            return mix(art,temple,forelock);
        }
        """;
}
