using CsCheck;

namespace Gia.Tests;

public sealed class WorkerTests
{
    [Fact]
    public void QuotaBoundsWorkers() =>
        Gen.Select(Gen.Int[1, 100_000_000], Gen.Int[1, 1_000_000]).Sample((amount, period) =>
        {
            Assert.Equal(Math.Max(1, amount / period), Capacity.Quota($"{amount} {period}"));
            Assert.Null(Capacity.Quota($"max {period}"));
            Assert.Null(Capacity.Quota($"{amount} 0"));
        }, threads: 1);

    [Fact]
    public void AResourceCeilingCannotIncreaseAWorkerCount() =>
        Gen.Select(Gen.Int[1, 256], Gen.Int[1, 256], Gen.Int[1, 256], Gen.Int[1, 80], Gen.Int[0, 6])
           .Sample((visible, allowed, ceiling, useful, requested) =>
        {
            var bound = Capacity.Bound(visible, [allowed], ceiling);
            var full = Capacity.Bound(visible, [allowed]);
            Assert.InRange(bound.Budget, 1, Math.Min(ceiling, full.Budget));
            foreach (string mode in new[] { "current", "quota" })
            {
                int count = bound.Workers(mode, requested, useful);
                Assert.InRange(count, 1, Math.Min(6, Math.Min(useful, bound.Budget)));
                Assert.True(count <= full.Workers(mode, requested, useful));
            }
        }, threads: 1);

    [Fact]
    public void CapacityRespectsAffinityAndNestedCgroups()
    {
        var c = Capacity.Bound(12, [Capacity.Quota("800000 100000"), Capacity.Cpus("0-3,5-11")]);
        Assert.Equal(new Capacity(12, 8), c);
        Assert.Equal(4, c.Workers("quota"));
        Assert.Equal(6, c.Workers("current"));
        Assert.Equal(1, Capacity.Bound(null, [null]).Budget);
        Assert.Equal(2, Capacity.Bound(12, [8, 2, 5], 7).Budget);
        Assert.Equal(11, Capacity.Cpus("0-3,5-11"));
        Assert.Equal(1, Capacity.Quota("1 99999999999999999999"));
        foreach (string text in new[] { "0 0", "-1 2", "1 -2", "max", "", "10 x", "2 3 4", "3_0 2", "+2 1" })
            Assert.Null(Capacity.Quota(text));
        foreach (string text in new[] { "0,", "1-0", "x", "2,2", "", "0,2-2,2", "０", "0 - 2" })
            Assert.Null(Capacity.Cpus(text));
        const string mounts = @"33 1 0:10 /team /c rw - cgroup2 cgroup rw
34 1 0:10 /other /skipped rw - cgroup2 cgroup rw
35 1 0:10 /team/group /also\040here rw - cgroup2 cgroup rw";
        Assert.Equal(new[] { "/c/group/a", "/c/group", "/c", "/also here/a", "/also here" },
                     Capacity.Cgroups("0::/team/group/a", mounts));
        Assert.Empty(Capacity.Cgroups("0::/team/../other", mounts));
    }

    [Fact]
    public void InvalidOverridesFailBeforeStartingWork()
    {
        Assert.Equal(1, Capacity.Detect(1).Budget);
        Assert.Equal(2, Assert.Throws<Failure>(() => Capacity.Detect(4097)).Code);
        Assert.Equal(2, Assert.Throws<Failure>(() => new Capacity(4, 2).Workers("absent")).Code);
        Assert.Equal(2, Assert.Throws<Failure>(() => new Capacity(4, 2).Workers("current", requested: 7)).Code);
    }
}
