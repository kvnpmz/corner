namespace Gia;

public sealed partial class Rng
{
    private static T[] Allocate<T>(int size)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(size);
        return GC.AllocateUninitializedArray<T>(size);
    }

    public double[] Random(int size)
    {
        var values = Allocate<double>(size);
        Random(values);
        return values;
    }

    public void Random(Span<double> values)
    {
        for (int i = 0; i < values.Length; i++) values[i] = Random();
    }

    public float[] RandomFloat(int size)
    {
        var values = Allocate<float>(size);
        for (int i = 0; i < size; i++) values[i] = RandomFloat();
        return values;
    }

    public double[] StandardNormal(int size)
    {
        var values = Allocate<double>(size);
        StandardNormal(values);
        return values;
    }

    public void StandardNormal(Span<double> values)
    {
        for (int i = 0; i < values.Length; i++) values[i] = StandardNormal();
    }

    public float[] StandardNormalFloat(int size)
    {
        var values = Allocate<float>(size);
        StandardNormalFloat(values);
        return values;
    }

    public void StandardNormalFloat(Span<float> values)
    {
        for (int i = 0; i < values.Length; i++) values[i] = StandardNormalFloat();
    }

    public double[] Uniform(double low, double high, int size)
    {
        var values = Allocate<double>(size);
        Uniform(low, high, values);
        return values;
    }

    public void Uniform(double low, double high, Span<double> values)
    {
        double span = Range(low, high);
        for (int i = 0; i < values.Length; i++) values[i] = low + span * Random();
    }

    public double[] Uniform(ReadOnlySpan<double> low, ReadOnlySpan<double> high)
    {
        if (low.Length != high.Length) throw new ArgumentException("Expected matching bound vectors.");
        var values = Allocate<double>(low.Length);
        for (int i = 0; i < values.Length; i++) values[i] = Range(low[i], high[i]);
        for (int i = 0; i < values.Length; i++) values[i] = low[i] + values[i] * Random();
        return values;
    }

    public double[] Normal(double loc, double scale, int size)
    {
        var values = Allocate<double>(size);
        Normal(loc, scale, values);
        return values;
    }

    public void Normal(double loc, double scale, Span<double> values)
    {
        if (double.IsNegative(scale)) throw new ArgumentOutOfRangeException(nameof(scale));
        for (int i = 0; i < values.Length; i++) values[i] = loc + scale * StandardNormal();
    }

    public int[] Integers(int low, int high, int size)
    {
        var values = Allocate<int>(size);
        Integers(low, high, values);
        return values;
    }

    public void Integers(int low, int high, Span<int> values)
    {
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(high, low);
        for (int i = 0; i < values.Length; i++) values[i] = Integers(low, high);
    }

    public int[] Integers(ReadOnlySpan<int> low, ReadOnlySpan<int> high)
    {
        if (low.Length != high.Length) throw new ArgumentException("Expected matching bound vectors.");
        for (int i = 0; i < low.Length; i++) ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(high[i], low[i]);
        var values = Allocate<int>(low.Length);
        for (int i = 0; i < values.Length; i++) values[i] = Integers(low[i], high[i]);
        return values;
    }

    public double[] Beta(double a, double b, int size)
    {
        var values = Allocate<double>(size);
        Beta(a, b, values);
        return values;
    }

    public void Beta(double a, double b, Span<double> values)
    {
        if (!(a > 0)) throw new ArgumentOutOfRangeException(nameof(a));
        if (!(b > 0)) throw new ArgumentOutOfRangeException(nameof(b));
        for (int i = 0; i < values.Length; i++) values[i] = Beta(a, b);
    }
}
