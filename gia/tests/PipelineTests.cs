namespace Gia.Tests;

public sealed class PipelineTests
{
    sealed class Owner(Action end) : IDisposable
    {
        public void Dispose() => end();
    }

    [Theory]
    [InlineData(1)]
    [InlineData(3)]
    public void ApartPlacesEachFailureAtItsOwnCall(int workers)
    {
        int main = Environment.CurrentManagedThreadId;
        Func<(int Index, int Thread)> Job(int i) => () => (i, Environment.CurrentManagedThreadId);
        var calls = Enumerable.Range(0, 3).Select(Job).ToArray();
        Assert.Empty(Movie.Apart<int>([]));
        var values = Movie.Apart(calls, workers).ToArray();
        Assert.Equal(new[] { 0, 1, 2 }, values.Select(pair => pair.Index));
        Assert.All(values, pair => Assert.Equal(workers == 1, pair.Thread == main));
        using var iterator = Movie.Apart<int>([() => 10, () => 11, () => throw new Failure("third call"), () => 13], workers)
            .GetEnumerator();
        Assert.True(iterator.MoveNext());
        Assert.Equal(10, iterator.Current);
        Assert.True(iterator.MoveNext());
        Assert.Equal(11, iterator.Current);
        Assert.Equal("third call", Assert.Throws<Failure>(() => iterator.MoveNext()).Message);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(3)]
    public void EarlyExitReleasesEachWorkerOnItsOwnThread(int workers)
    {
        int opened = 0, closed = 0, built = 0, mismatched = 0;
        using (var jobs = new PipelineWorkers<int>(Enumerable.Range(0, 100).ToArray(), workers, () =>
        {
            int owner = Environment.CurrentManagedThreadId;
            Interlocked.Increment(ref opened);
            return (f =>
            {
                if (owner != Environment.CurrentManagedThreadId) Interlocked.Increment(ref mismatched);
                Interlocked.Increment(ref built);
                return f;
            }, new Owner(() =>
            {
                if (owner != Environment.CurrentManagedThreadId) Interlocked.Increment(ref mismatched);
                Interlocked.Increment(ref closed);
            }));
        }))
        {
            Assert.Equal(0, jobs.Read().First());
            Assert.Throws<InvalidOperationException>(() => jobs.Read().First());
        }
        Assert.Equal(Math.Max(1, workers), opened);
        Assert.Equal(opened, closed);
        Assert.Equal(0, mismatched);
        Assert.InRange(built, 1, Math.Max(1, 2 * workers));
    }

    [Fact]
    public void FailedWorkerStartReleasesAllOtherStatesAndKeepsTheCause()
    {
        int opened = 0, closed = 0;
        var error = Assert.Throws<Failure>(() =>
        {
            using var workers = new PipelineWorkers<int>([0, 1, 2], 3, () =>
            {
                if (Interlocked.Increment(ref opened) == 2) throw new Failure("initialization");
                return (f => f, new Owner(() => Interlocked.Increment(ref closed)));
            });
        });
        Assert.Equal("initialization", error.Message);
        Assert.Equal(opened - 1, closed);
    }

    [Fact]
    public void OrderedReadbackRejectsMissingOrMalformedPicturesAndReleasesTheSource()
    {
        var stats = new MovieStats { Width = 1, Height = 1, Readbacks = 2 };
        int released = 0;
        IEnumerable<PreparedFrame<int>> Supply()
        {
            try
            {
                foreach (int f in new[] { 4, 5, 6 }) yield return new(f, f, 1, true, 1);
            }
            finally { released++; }
        }
        void Send(int frame, int slot) { }
        Assert.Throws<Failure>(() => Pipeline.Pictures(Supply(), [4, 6, 5], Send, _ => [1, 2, 3], stats).ToList());
        Assert.Throws<Failure>(() => Pipeline.Pictures(Supply(), [4, 5], Send, _ => [1, 2, 3], stats).ToList());
        Assert.Throws<Failure>(() => Pipeline.Pictures(Supply(), [4, 5, 6, 7], Send, _ => [1, 2, 3], stats).ToList());
        Assert.Throws<Failure>(() => Pipeline.Pictures(Supply(), [4, 5, 6], Send, _ => [1, 2], stats).ToList());
        Assert.Throws<Failure>(() => Pipeline.Pictures(Supply(), [4, 5, 6],
            (_, _) => throw new Failure("GPU failed"), _ => [1, 2, 3], stats).ToList());
        Assert.Equal(4, Pipeline.Pictures(Supply(), [4, 5, 6], Send, _ => [1, 2, 3], stats).First().Frame);
        Assert.Equal(6, released);
    }

    [Fact]
    public void ReadbackLuminanceMatchesNativeOnArbitraryImages()
    {
        var random = new Random(1842);
        foreach (int width in new[] { 1, 3, 11, 511 })
            foreach (int height in new[] { 1, 4, 17 })
            {
                byte[] source = new byte[width * height * 4];
                byte[] a = new byte[width * height * 3], b = new byte[a.Length];
                random.NextBytes(source);
                Assert.Equal(Packed.Rgb24(width, height, source, a), Pipeline.Rgb24(width, height, source, b));
                Assert.Equal(a, b);
                Assert.Throws<ArgumentException>(() => Pipeline.Rgb24(width, height, source, source));
                Assert.Throws<ArgumentOutOfRangeException>(() => Pipeline.Rgb24(width, height, source, a.AsSpan(1)));
            }
    }

    static IEnumerable<(int Frame, byte[] Image)> Supply(CancellationToken token)
    {
        for (int f = 7; f < 42; f++)
        {
            token.ThrowIfCancellationRequested();
            yield return (f, [(byte)f]);
        }
    }

    static void Consume(Func<int, byte[]> take, CancellationToken token)
    {
        for (int f = 7; f < 42; f++) Assert.Equal(f, Assert.Single(take(f)));
    }

    [Fact]
    public void EncoderRejectsWrongIndicesEarlyExitAndExtraPictures()
    {
        Pipeline.Encode(Supply, Consume, 7, 42);
        Assert.Throws<Failure>(() => Pipeline.Encode(_ => [(10, [10])], Consume, 7, 42));
        Assert.Throws<Failure>(() => Pipeline.Encode(Supply, (take, _) => take(10), 7, 42));
        Assert.Throws<Failure>(() => Pipeline.Encode(Supply, (take, _) => take(7), 7, 42));
        Assert.Throws<Failure>(() => Pipeline.Encode(Supply, Consume, 7, 41));
        Assert.Throws<Failure>(() => Pipeline.Encode(Supply, Consume, 7, 43));
        Assert.Throws<Failure>(() => Pipeline.Encode(Supply, (take, stop) =>
        {
            Consume(take, stop);
            take(42);
        }, 7, 42));
    }

    [Fact]
    public void EncoderWaitsForSourceCompletionBeforeReceivingTheLastFrame()
    {
        bool published = false;
        IEnumerable<(int Frame, byte[] Image)> Broken(CancellationToken stop)
        {
            foreach (var image in Supply(stop)) yield return image;
            throw new InvalidDataException("bad frame");
        }
        var error = Assert.Throws<InvalidDataException>(() => Pipeline.Encode(Broken, (take, stop) =>
        {
            Consume(take, stop);
            published = true;
        }, 7, 42));
        Assert.Equal("bad frame", error.Message);
        Assert.False(published);
    }

    [Fact]
    public void CancellationWakesBothSides()
    {
        using var stop = new CancellationTokenSource();
        Assert.ThrowsAny<OperationCanceledException>(() => Pipeline.Encode(Supply, (take, _) =>
        {
            take(7);
            stop.Cancel();
            take(8);
        }, 7, 42, stop.Token));
        Assert.ThrowsAny<OperationCanceledException>(() => Pipeline.Encode(Supply, Consume, 7, 42, stop.Token));
    }
}
