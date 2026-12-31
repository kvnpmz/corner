namespace Gia.Tests;

public sealed class CandidateSidecarTests
{
    [Theory]
    [InlineData("")]
    [InlineData("  candidate.mp4\n")]
    public void OldReviewRecordsStillRequireMatchingMovieBytes(string suffix)
    {
        using var p=new ReviewProject();
        p.Prepare();
        Files.Write(p.Local("candidate.sha256"),p.Sha+suffix);
        Assert.Equal(p.Sha,new BatchFilm(p.Ctx,26).Fingerprint());
        Assert.Equal(0,p.Review("--overview").Code);
        Files.Write(p.Movie,"a different film");
        Assert.Null(new BatchFilm(p.Ctx,26).Fingerprint());
        Assert.Throws<Failure>(()=>p.Review("--overview"));
    }

    [Theory]
    [InlineData("  films/26/out/candidate.mp4\n",true)]
    [InlineData("  films/26/out/candidate.mp4",true)]
    [InlineData("  films/26/out/candidate.mp4\n\n",false)]
    [InlineData("  films/26/out/candidate.mp4\r\n",false)]
    [InlineData("  films/26/out/candidate.mp4 ",false)]
    [InlineData(" films/26/out/candidate.mp4",false)]
    [InlineData("  films/25/out/candidate.mp4",false)]
    [InlineData("  candidate.mp4",false)]
    [InlineData("",false)]
    public void ProductionReadersAgreeOnOneRecord(string suffix,bool valid)
    {
        using var p=new ReviewProject();
        p.Prepare();
        p.PacketData();
        File.AppendAllText(p.NotesPath,"Watch the lettering and listen for the bell before the bus.\n");
        Files.Write(p.Local("candidate.sha256"),p.Sha+suffix);
        var findings=Preflight.Run(p.Ctx,26,p.Sha,["candidate"]).A("findings");
        Assert.Equal(valid,!findings.Any(f=>f.Obj().S("key")=="sidecar-format"));
        var status=Status.Run(p.Command("status","26","--brief"));
        Assert.Equal(valid,Data.Object(status.Data).O("candidate").B("sidecar_ok"));
        Result Check()=>Gate.Run(p.Command("gate","26","--sha",p.Sha),
            (ctx,n,sha)=>Preflight.Run(ctx,n,sha,["candidate","review"]),Packet.Insist);
        if (valid)
        {
            Assert.Equal(0,Check().Code);
            Ratchet.CandidateRecord(p.Ctx,26);
        }
        else
        {
            Assert.Equal(3,Assert.Throws<Failure>(Check).Code);
            Assert.Equal(3,Assert.Throws<Failure>(()=>Ratchet.CandidateRecord(p.Ctx,26)).Code);
        }
    }
}
