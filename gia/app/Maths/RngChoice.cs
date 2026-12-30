namespace Gia;

public sealed partial class Rng
{
    public T Choice<T>(IReadOnlyList<T> values) => values[Integers(values.Count)];

    public int Choice(int population) => Integers(population);

    public T[] Choice<T>(IReadOnlyList<T> values, int size, bool replace = true, bool shuffle = true)
    {
        int[] indices = Choice(values.Count, size, replace, shuffle);
        return Array.ConvertAll(indices, i => values[i]);
    }

    /// Sample with replacement, or draw unique indices using NumPy's small and large sample paths.
    public int[] Choice(int population, int size, bool replace = true, bool shuffle = true)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(size);
        ArgumentOutOfRangeException.ThrowIfNegative(population);
        if (size == 0) return [];
        ArgumentOutOfRangeException.ThrowIfZero(population);
        if (replace) return Integers(0, population, size);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(size, population);
        if (population > 10000 && size > population / (shuffle ? 50 : 20))
        {
            var all = Enumerable.Range(0, population).ToArray();
            Shuffle(all, Math.Max(population - size, 1));
            return all[^size..];
        }
        var selected = new HashSet<int>(size);
        var indices = new int[size];
        for (int i = 0; i < size; i++)
        {
            int top = population - size + i;
            int draw = Integers(top + 1);
            if (!selected.Add(draw))
            {
                draw = top;
                selected.Add(draw);
            }
            indices[i] = draw;
        }
        if (shuffle) Shuffle(indices, 1);
        return indices;
    }

    private void Shuffle(Span<int> values, int through)
    {
        for (int i = values.Length - 1; i >= through; i--)
        {
            int swap = Integers(i + 1);
            (values[i], values[swap]) = (values[swap], values[i]);
        }
    }
}
