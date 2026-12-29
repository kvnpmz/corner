using System.Numerics;
using System.Runtime.CompilerServices;

namespace Gia;

/// Make a private NumPy-compatible PCG64 stream for one film, performer or effect.
public sealed partial class Rng
{
    private static readonly UInt128 Multiplier = new(0x2360ED051FC65DA4, 0x4385DF649FCCF645);
    private readonly UInt128 increment;
    private UInt128 state;
    private bool hasUpper;
    private uint upper;

    public Rng(int seed) : this(seed >= 0 ? (ulong)seed : throw new ArgumentOutOfRangeException(nameof(seed))) { }

    public Rng(ulong seed) : this([(uint)seed, (uint)(seed >> 32)]) { }

    public Rng(BigInteger seed) : this(Words(seed)) { }

    public Rng(ReadOnlySpan<uint> entropy)
    {
        Span<uint> words = stackalloc uint[8];
        SeedSequence(entropy, words);
        var initial = new UInt128(Pair(words, 0), Pair(words, 2));
        increment = (new UInt128(Pair(words, 4), Pair(words, 6)) << 1) | 1;
        state = unchecked((initial + increment) * Multiplier + increment);
    }

    private static ulong Pair(ReadOnlySpan<uint> words, int i) => words[i] | ((ulong)words[i + 1] << 32);

    private static uint[] Words(BigInteger seed)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(seed);
        var words = new uint[(seed.GetByteCount(isUnsigned: true) + 3) / 4];
        for (int i = 0; i < words.Length; i++)
        {
            words[i] = (uint)(seed & uint.MaxValue);
            seed >>= 32;
        }
        return words;
    }

    private static uint Scramble(uint value, ref uint key, uint multiplier)
    {
        value ^= key;
        key = unchecked(key * multiplier);
        value = unchecked(value * key);
        return value ^ (value >> 16);
    }

    private static uint Mix(uint left, uint right)
    {
        uint mixed = unchecked(0xCA01F9DD * left - 0x4973F715 * right);
        return mixed ^ (mixed >> 16);
    }

    private static void SeedSequence(ReadOnlySpan<uint> entropy, Span<uint> words)
    {
        Span<uint> pool = stackalloc uint[4];
        const uint factor = 0x931E8875;
        uint key = 0x43B0D7E5;
        for (int i = 0; i < pool.Length; i++)
            pool[i] = Scramble(i < entropy.Length ? entropy[i] : 0, ref key, factor);
        for (int i = 0; i < pool.Length; i++)
            for (int j = 0; j < pool.Length; j++)
                if (i != j) pool[j] = Mix(pool[j], Scramble(pool[i], ref key, factor));
        for (int i = pool.Length; i < entropy.Length; i++)
            for (int j = 0; j < pool.Length; j++)
                pool[j] = Mix(pool[j], Scramble(entropy[i], ref key, factor));
        key = 0x8B51F9DD;
        for (int i = 0; i < words.Length; i++)
            words[i] = Scramble(pool[i % pool.Length], ref key, 0x58F38DED);
    }

    /// Draw one 64-bit word, leaving any saved half word in place.
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    public ulong Raw()
    {
        state = unchecked(state * Multiplier + increment);
        ulong high = (ulong)(state >> 64);
        return BitOperations.RotateRight(high ^ (ulong)state, (int)(high >> 58));
    }

    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    private uint HalfWord()
    {
        if (hasUpper)
        {
            hasUpper = false;
            return upper;
        }
        ulong word = Raw();
        hasUpper = true;
        upper = (uint)(word >> 32);
        return (uint)word;
    }

    /// Draw a uniform value from zero inclusive to one exclusive.
    public double Random() => (Raw() >> 11) * (1.0 / (1UL << 53));

    public float RandomFloat() => (HalfWord() >> 8) * (1f / (1 << 24));

    private static double Range(double low, double high)
    {
        double span = high - low;
        if (!double.IsFinite(span) || span < 0)
            throw new ArgumentOutOfRangeException(nameof(high), "Expected a nonnegative finite range.");
        return span;
    }

    public double Uniform(double low = 0, double high = 1) => low + Range(low, high) * Random();

    private ulong Bounded(ulong width)
    {
        if (width == 1) return 0;
        if (width <= uint.MaxValue)
        {
            ulong product = HalfWord() * width;
            if ((uint)product < width)
            {
                uint threshold = (uint)((1UL << 32) % width);
                while ((uint)product < threshold) product = HalfWord() * width;
            }
            return product >> 32;
        }
        if (width == 1UL << 32) return HalfWord();
        UInt128 wide = (UInt128)Raw() * width;
        if ((ulong)wide < width)
        {
            ulong threshold = unchecked(0UL - width) % width;
            while ((ulong)wide < threshold) wide = (UInt128)Raw() * width;
        }
        return (ulong)(wide >> 64);
    }

    public int Integers(int high) => Integers(0, high);

    /// Draw a whole number in the half-open interval from low to high.
    public int Integers(int low, int high)
    {
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(high, low);
        return (int)(low + (long)Bounded((ulong)((long)high - low)));
    }

    public long Integers(long low, long high)
    {
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(high, low);
        return unchecked((long)((ulong)low + Bounded((ulong)(high - low))));
    }
}
