namespace Gia.Tests;

public sealed class AuditParityTests
{
    [Fact]
    public void LongAndShortIntervalsContributeAtFullPrecision()
    {
        Assert.Equal(0,Audit.Duration([]));
        Assert.Equal(1,Audit.Duration([1e16,1,-1e16]));
        Assert.Equal(1,Audit.Duration([1,-1e16,1e16]));
        Assert.Equal(10000000000000002d,Audit.Duration([1e16,1,1]));
        Assert.Equal(1,Audit.Duration(Enumerable.Repeat(0.1,10)));
        Assert.Equal(1,Audit.Duration(Enumerable.Repeat(0.0001,10000)));
    }

    [Theory]
    [InlineData("Use a first-rate manual",14,"Use a first- …")]
    [InlineData("One 🚕 long journey with two",12,"One 🚕 long …")]
    [InlineData("Thin  spaces\t and new\nlines",12,"Thin …")]
    [InlineData("Alpha--omega comes later",11,"Alpha-- …")]
    [InlineData("a----------another word",3,"a …")]
    [InlineData("run [1,2,3,-4,5,6,-7,8,9,-10,11,12]",18,"run [1,2,3,- …")]
    [InlineData("123456789",5,"…")]
    [InlineData("one-two",7,"one-two")]
    [InlineData("a-b-c-d-e-f",9,"a-b-c- …")]
    [InlineData("a→b 🦊 hats jackets",9,"a→b 🦊 …")]
    [InlineData("a|b <turn-context>hidden",30,"a/b")]
    public void EvidenceUsesWordBoundariesAndCountsCharacters(string text,int width,string expected)
    {
        Assert.Equal(expected,AuditReport.Cut(text,width));
    }

    [Fact]
    public void AFinishedEarlierReportIsVisibleAndCannotBeReplacedByADraft()
    {
        using var project=new AuditProject();
        string old=project.PathTo("corner/benchmarks/AUDIT-26.md");
        Files.Write(old,"Complete.\n");
        var stamp=project.Snapshot();
        var result=project.Run(0,"metrics","--audit","26","--draft");
        Assert.Equal("kept",result.S("report"));
        Assert.Equal(old,result.O("artifacts").S("report"));
        Assert.Equal(0,result.I("open"));
        Assert.Equal(["gia prompt audit 26"],result.A("next").Strings());
        Assert.DoesNotContain(result.A("summary").Strings(),line=>line.StartsWith("NEXT ",StringComparison.Ordinal));
        var prompt=project.Run(0,"prompt","audit","26");
        Assert.Equal(old,prompt.S("report"));
        Assert.Equal(0,prompt.I("open"));
        Assert.False(File.Exists(project.Draft));
        Assert.Equal(stamp,project.Snapshot());
        Files.Write(project.Draft,"WRITE a local comment");
        Assert.Equal(project.Draft,project.Run(0,"prompt","audit","26").S("report"));
        Assert.Equal("Complete.\n",File.ReadAllText(old));
    }

    [Fact]
    public void AHistoricalWorkInProgressOrALocalMasterKeepsTheTargetInsideTheProject()
    {
        using var project=new AuditProject();
        string old=project.PathTo("corner/benchmarks/AUDIT-26.md");
        Files.Write(old,"WRITE an earlier comment.\n");
        Assert.Equal(project.Draft,AuditBatches.Report(project.Ctx,[26]));
        var result=project.Run(0,"metrics","--audit","26","--draft");
        Assert.Equal("started",result.S("report"));
        Assert.Equal(project.Draft,result.O("artifacts").S("report"));
        Assert.Equal("WRITE an earlier comment.\n",File.ReadAllText(old));
        File.Delete(project.Draft);
        Files.Write(old,"Finished\n");
        Assert.Equal(old,AuditBatches.Report(project.Ctx,[26]));
        Files.Write(project.PathTo("masters/part26.md"),"A new local report is needed.\n");
        Assert.Equal(project.Draft,AuditBatches.Report(project.Ctx,[26]));
    }
}
