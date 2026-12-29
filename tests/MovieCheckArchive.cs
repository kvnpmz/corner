using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class MovieCheckFactAttribute : FactAttribute
{
    public MovieCheckFactAttribute()
    {
        if (Environment.GetEnvironmentVariable("GIA_QUALITY_CHECK") != "1")
            Skip = "Set GIA_QUALITY_CHECK=1 to verify the archived Part 56 and four earlier Part 53 movies";
    }
}

public sealed class MovieCheckArchive(ITestOutputHelper output)
{
    [MovieCheckFact]
    public void BindTheReleasedPictureToItsExactEditAndFinalMix()
    {
        var project = Directory.CreateTempSubdirectory();
        try
        {
            var ctx = new Context(Program.Home,["--project",project.FullName]);
            string corner = ctx.Settings.Text("paths.corner");
            string archive = Copy(56);
            string path = Path.Combine(ctx.Out,"candidate.mp4");
            File.Copy(Files.Inside(corner,"films","part56.mp4"),path);
            var result = MovieCheck.Verify(ctx,path,log:output.WriteLine);
            var delivered = Files.Load(Path.Combine(archive,"checks/checks.json")).Obj();
            Assert.Equal("pass",result.S("status"));
            Assert.Equal("films/56/out/candidate.mp4",result.S("file"));
            Assert.True(JsonNode.DeepEquals(result,Files.Load(Path.Combine(ctx.Out,"checks/checks.json"))));
            foreach (string field in new[] { "frames","shots","voices","sha256","bytes","duration_seconds","integrated_LUFS",
                    "true_peak_dBTP","track_seconds","pcm_to_aac_delay_samples","zero_motion_noncut_frames","still_ranges",
                    "near_freeze_ranges","duplicate_frames","unexpected_duplicates","suspect_exposure","large_changes" })
                Assert.True(JsonNode.DeepEquals(delivered[field],result[field]),field);
            Assert.Equal(File.ReadAllText(Path.Combine(archive,"checks/speech.csv")),File.ReadAllText(Path.Combine(ctx.Out,"checks/speech.csv")));
            Assert.True(File.Exists(Path.Combine(ctx.Out,"checks/contact_sheet.jpg")));
            archive = Copy(53);
            var expected = new Dictionary<string,(int Delay,double Correlation)>
            {
                ["069c1cd3"] = (0,.1311657451191403), ["287dca8f"] = (-739,.06746656216991806),
                ["6c325eea"] = (-739,.06753482729907352), ["90a2f751"] = (0,.1313102882590782)
            };
            foreach (string original in Directory.EnumerateFiles(Path.Combine(archive,"versions"),"*.mp4").Order())
            {
                string name = Path.GetFileNameWithoutExtension(original);
                Assert.True(expected.Remove(name[..8],out var disagreement));
                Assert.Equal(name,Files.Sha(original));
                string movie = Path.Combine(ctx.Out,name+".mp4");
                File.Copy(original,movie);
                var log = new List<string>();
                var error = Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,movie,log:log.Add));
                Assert.Contains("Inspect",error.Message);
                var record = Files.Load(Path.Combine(ctx.Out,"checks/checks.json")).Obj();
                Assert.Equal("fail",record.S("status"));
                Assert.Equal(name,record.S("sha256"));
                Assert.Equal("PCM to AAC synchronization",Assert.Single(record.A("failures")).Str());
                Assert.Contains(log,x => x.StartsWith("FAIL PCM to AAC synchronization"));
                var windows = record.A("sync_windows").Select(Data.Obj).ToArray();
                Assert.Equal([745024,1529408,2169792],windows.Select(w => w.I("start_sample")));
                Assert.Equal([0,0,disagreement.Delay],windows.Select(w => w.I("delay_samples")));
                Assert.Equal(disagreement.Correlation,windows[2].N("correlation"),12);
                output.WriteLine($"{name} refused at {windows[2].I("start_sample")} samples, r={windows[2].N("correlation"):R}");
            }
            Assert.Empty(expected);

            string Copy(int n)
            {
                ctx.Episode = n;
                string source = Files.Inside(ctx.Settings.Text("paths.archive"),$"part{n}");
                Directory.CreateDirectory(Path.Combine(ctx.Out,"audio"));
                foreach (string file in new[] { "animation.json","articulation.json","cameras.json","approved.json",
                                                "shots.json","performance.json","candidate.srt","audio/mix.wav" })
                    File.Copy(Files.Inside(source,file),Path.Combine(ctx.Out,file));
                return source;
            }
        }
        finally { project.Delete(true); }
    }
}
