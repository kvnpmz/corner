using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class RatchetSteps
{
    JsonObject checks = [], render = [];
    readonly List<JsonObject> corrupt = [];

    [Given("three distinct valid sync windows")]
    [Given("a report labelled pass")]
    public void Sample()
    {
        (checks,render) = RatchetTests.Sample();
        Assert.Empty(Ratchet.Measure(checks,render,16).Failures);
    }

    [When(@"^integrated loudness is ([-.\d]+), true peak is ([-.\d]+), maximum absolute lag is (\d+) and minimum correlation is ([.\d]+)$")]
    public void Levels(double loudness,double peak,int lag,double correlation)
    {
        checks["integrated_LUFS"] = loudness;
        checks["true_peak_dBTP"] = peak;
        checks.A("sync_windows")[1]!["delay_samples"] = -lag;
        checks.A("sync_windows")[2]!["correlation"] = correlation;
    }

    [Then("^sound evidence (passes|fails)$")]
    public void Verdict(string result) => Assert.Equal(result == "passes",Ratchet.Measure(checks,render,16).Failures.Length == 0);

    [When("its clock is inconsistent, a sync window is missing or a measurement is nonfinite")]
    public void Change()
    {
        foreach (var edit in new Action<JsonObject>[]
        {
            c => c["camera_frames"] = 4, c => c["mix_samples_per_channel"] = 4700,
            c => c.A("sync_windows").RemoveAt(1), c => c["true_peak_dBTP"] = double.NaN,
            c => c["integrated_LUFS"] = double.NegativeInfinity,
            c => c.A("sync_windows")[1]!["correlation"] = double.PositiveInfinity
        })
        {
            var copy = checks.DeepClone().AsObject();
            edit(copy);
            corrupt.Add(copy);
        }
    }

    [Then("the report is not accepted as passing evidence")]
    public void Reject()
    {
        Assert.Equal(6,corrupt.Count);
        foreach (var report in corrupt)
        {
            Assert.Equal("pass",report.S("status"));
            Assert.Equal(3,Assert.Throws<Failure>(() => Ratchet.Measure(report,render,16)).Code);
        }
    }
}
