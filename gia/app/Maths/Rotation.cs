namespace Gia;

public static class Rotation
{
    public static Mat Euler(double x = 0, double y = 0, double z = 0) => Model.Rz(z) * Model.Ry(y) * Model.Rx(x);

    /// Convert an XYZW quaternion from a model track to a matrix.
    public static Mat FromQuaternion(double x, double y, double z, double w)
    {
        double len = Math.Sqrt(x * x + y * y + z * z + w * w);
        if (len == 0) throw new ArgumentException("A rotation quaternion cannot be zero.");
        x /= len; y /= len; z /= len; w /= len;
        return new(
            x*x - y*y - z*z + w*w, 2*(x*y - z*w), 2*(x*z + y*w),
            2*(x*y + z*w), -x*x + y*y - z*z + w*w, 2*(y*z - x*w),
            2*(x*z - y*w), 2*(y*z + x*w), -x*x - y*y + z*z + w*w);
    }

    /// Take a onto b by the shortest turn, choosing a perpendicular pole at a half turn.
    public static Mat Between(Vec a, Vec b)
    {
        a /= a.Length;
        b /= b.Length;
        Vec v = a.Cross(b);
        double c = a.Dot(b);
        if (c < -.999999)
        {
            Vec axis = a.Cross(Vec.UnitX);
            if (axis.Length < 1e-6) axis = a.Cross(Vec.UnitY);
            return AxisAngle(axis / axis.Length, Math.PI);
        }
        var k = CrossMatrix(v);
        return Mat.Identity + k + k * k / (1 + c);
    }

    static Mat CrossMatrix(Vec v) => new(0, -v.Z, v.Y, v.Z, 0, -v.X, -v.Y, v.X, 0);
    static Vec Antisymmetric(Mat q) => new(q[2, 1] - q[1, 2], q[0, 2] - q[2, 0], q[1, 0] - q[0, 1]);
    public static Mat Skew(Vec axis) => CrossMatrix(axis / axis.Length);
    public static Mat AxisAngle(Vec axis, double angle) => Turn(Skew(axis), angle);
    public static Mat Turn(Mat skew, double angle) =>
        Mat.Identity + Math.Sin(angle) * skew + (1 - Math.Cos(angle)) * skew * skew;

    /// Build an orthonormal frame preserving Y and moving X as little as possible.
    public static Mat Frame(Vec x, Vec y)
    {
        y /= y.Length;
        x -= x.Dot(y) * y;
        x /= x.Length;
        return Mat.Columns(x, y, x.Cross(y));
    }

    static (Mat Skew, double Angle) Relative(Mat r0, Mat r1)
    {
        var r = r0.T * r1;
        double angle = Math.Acos(Math.Clamp((r.Trace - 1) / 2, -1, 1));
        if (angle < 1e-6) return (default, 0);
        var axis = Antisymmetric(r) / (2 * Math.Sin(angle));
        return (Skew(axis), angle);
    }

    /// Interpolate two rotations using the fitted skeleton's axis-angle convention.
    public static Mat Slerp(Mat r0, Mat r1, double u)
    {
        var (skew, angle) = Relative(r0, r1);
        return angle == 0 ? r0 : r0 * Turn(skew, angle * u);
    }

    public static Mat[] Slerp(Mat r0, Mat r1, ReadOnlySpan<double> fractions)
    {
        var (skew, angle) = Relative(r0, r1);
        var turns = new Mat[fractions.Length];
        for (int i = 0; i < turns.Length; i++)
            turns[i] = angle == 0 ? r0 : r0 * Turn(skew, angle * fractions[i]);
        return turns;
    }

    /// Interpolate a film's keyframes along the shortest rotation, including exact half turns.
    public static Mat Spherical(Mat a, Mat b, double u)
    {
        if (!(u >= 0 && u <= 1)) throw new ArgumentOutOfRangeException(nameof(u));
        var (av, aw) = Quaternion(a);
        var (bv, bw) = Quaternion(b);
        Vec v = aw * bv - bw * av - av.Cross(bv);
        double w = aw * bw + av.Dot(bv);
        if (w < 0 || (w == 0 && (v.X != 0 ? v.X : v.Y != 0 ? v.Y : v.Z) < 0))
        {
            w = -w;
            v = -v;
        }
        var start = FromQuaternion(av.X, av.Y, av.Z, aw);
        if (v.Length == 0) return start;
        return start * AxisAngle(v, 2 * Math.Atan2(v.Length, w) * u);
    }

    static (Vec V, double W) Quaternion(Mat m)
    {
        for (int i = 0; i < 64; i++)
        {
            Vec x = m.R1.Cross(m.R2), y = m.R2.Cross(m.R0), z = m.R0.Cross(m.R1);
            double det = m.R0.Dot(x);
            if (!(det > 0) || !double.IsFinite(det)) throw new ArgumentException("Rotation must be right-handed.");
            Mat next = (m + new Mat(x, y, z) / det) * .5;
            var change = next - m;
            m = next;
            if (change.R0.LengthSquared + change.R1.LengthSquared + change.R2.LengthSquared < 1e-30) break;
            if (i == 63) throw new ArgumentException("Unable to orthogonalise the rotation.");
        }
        int k = m[1, 1] > m[0, 0] ? 1 : 0;
        if (m[2, 2] > m[k, k]) k = 2;
        Vec v;
        double w;
        if (m.Trace > m[k, k])
        {
            v = Antisymmetric(m);
            w = 1 + m.Trace;
        }
        else
        {
            int j = (k + 1) % 3, l = (k + 2) % 3;
            Span<double> xyz = stackalloc double[3];
            xyz[k] = 1 - m.Trace + 2 * m[k, k];
            xyz[j] = m[j, k] + m[k, j];
            xyz[l] = m[l, k] + m[k, l];
            v = new Vec(xyz);
            w = m[l, j] - m[j, l];
        }
        double norm = Math.Sqrt(v.LengthSquared + w * w);
        return (v / norm, w / norm);
    }

    /// Return the angle in radians of the twist around a unit axis.
    public static double TwistAbout(Mat q, Vec axis)
    {
        double w = Math.Sqrt(Math.Max(0, 1 + q.Trace)) / 2;
        if (w < 1e-6) return Math.PI;
        var v = Antisymmetric(q) / (4 * w);
        return 2 * Math.Atan2(v.Dot(axis), w);
    }
}
