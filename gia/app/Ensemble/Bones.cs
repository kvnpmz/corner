namespace Gia;

public static class Bones
{
    public static readonly (int Sign, string Side)[] Sides = [(1, "L"), (-1, "R")];
    public static string Cast => Path.Combine(Environment.GetEnvironmentVariable("GIA_ROOT") ?? Environment.CurrentDirectory, "library", "cast");
    public static int Sign(string side) => side switch
    {
        "L" => 1, "R" => -1, _ => throw new ArgumentException("Choose the L or R side.")
    };
    public static double Gauss(double x) => Math.Exp(-x * x);
    public static Mat RotBetween(Vec a, Vec b) => Rotation.Between(a, b);
    public static Mat AxisAngle(Vec axis, double angle) => Rotation.AxisAngle(axis, angle);
    public static Mat Frame(Vec x, Vec y) => Rotation.Frame(x, y);
    public static Mat Slerp(Mat a, Mat b, double u) => Rotation.Slerp(a, b, u);
    public static double TwistAbout(Mat q, Vec axis) => Rotation.TwistAbout(q, axis);
}

/// A sparse sequence of weighted bone indices, in the order in which the skeleton stores them.
public sealed class RigWeights
{
    internal int[] Start { get; }
    internal int[] Bone { get; }
    internal float[] Amount { get; }
    public int Rows => Start.Length - 1;
    public int Columns { get; }

    public RigWeights(ReadOnlySpan<float> weights, int columns)
    {
        if (columns < 1 || weights.Length % columns != 0)
            throw new ArgumentException("A skin weight row needs one entry per weighted bone.");
        Columns = columns;
        Start = new int[weights.Length / columns + 1];
        List<int> bone = [];
        List<float> amount = [];
        for (int i = 0; i < Rows; i++)
        {
            Start[i] = bone.Count;
            for (int j = 0; j < columns; j++)
            {
                float w = weights[i * columns + j];
                if (w == 0) continue;
                bone.Add(j);
                amount.Add(w);
            }
        }
        Start[^1] = bone.Count;
        Bone = [.. bone];
        Amount = [.. amount];
    }
}
