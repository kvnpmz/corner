namespace Gia.Tests;

public sealed class NumbersDateTests
{
    [Theory]
    [InlineData("20261228","2026-12-28")]
    [InlineData("2026-W53","2026-12-28")]
    [InlineData("2026-W53-1","2026-12-28")]
    [InlineData("2026W537","2027-01-03")]
    [InlineData("2026W01","2025-12-29")]
    [InlineData("2020-W53-5","2021-01-01")]
    [InlineData("2024-02-29","2024-02-29")]
    [InlineData("0001-W01","0001-01-01")]
    public void AcceptedDatesSelectTheCanonicalDay(string text,string day)
    {
        Assert.Equal(day,NumbersStore.Date(NumbersStore.Day(text)));
        using var sample=new BatchWorld(false);
        var root=sample.At("realkevbase_analytics","snapshots",day,"140000");
        Files.Save(Files.Inside(root,"status.json"),new {});
        var ctx=new Context(sample.Root,["numbers","path","--date",text]);
        Assert.Equal(root,NumbersCommand.Run(ctx).Data["path"]);
    }

    [Theory]
    [InlineData("20260229")]
    [InlineData("2026-W531")]
    [InlineData("2026W53-1")]
    [InlineData("2026-W54-4")]
    [InlineData("2025-W53")]
    [InlineData("2026-W00")]
    [InlineData("2026-W01-8")]
    [InlineData("2026-365")]
    [InlineData("2026-01-01 ")]
    [InlineData("2026-01-01T00:00:00")]
    [InlineData("0000-W01-1")]
    [InlineData("9999-W52-7")]
    public void BadDatesCannotSelectAnotherFolder(string text) =>
        Assert.Equal(2,Assert.Throws<Failure>(()=>NumbersStore.Day(text)).Code);
}
