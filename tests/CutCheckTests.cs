namespace Gia.Tests;

public sealed class CutCheckTests
{
    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void FailureCancelsAndJoinsTheSibling(bool first)
    {
        using var started = new ManualResetEventSlim(false);
        bool done = false;
        void Wait(CancellationToken token)
        {
            started.Set();
            done = token.WaitHandle.WaitOne(TimeSpan.FromSeconds(10));
            token.ThrowIfCancellationRequested();
        }
        void Fail(CancellationToken token)
        {
            Assert.True(started.Wait(TimeSpan.FromSeconds(10)));
            throw new Failure("review failed");
        }
        var error = Assert.Throws<Failure>(() => RenderCut.RunChecks(first ? Fail : Wait,first ? Wait : Fail));
        Assert.True(done);
        Assert.Equal("review failed",error.Message);
    }
}
