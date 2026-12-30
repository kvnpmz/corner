using System.Text;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class RenderArchive(ITestOutputHelper output)
{
    [ArchiveFact]
    public void PicturesBeforeEncoding()
    {
        foreach (int part in new[] { 31,47,53,56 })
        {
            var ctx = new Context(Program.Home,[]) { Episode = part };
            string source = ctx.PathTo(".golden","Prepare",part.ToString());
            int[] frames = Files.Load(Path.Combine(source,"info.json")).Arr().Select(s => s.Obj().I("frame")).ToArray();
            var show = Directed.Compile(ctx,false);
            var shots = show.Plan.Board.A("shots").Select(Data.Obj).ToArray();
            foreach (var (width,samples) in new[]{(360,0),(720,4)})
            {
                var table = new StringBuilder();
                var stats = new MovieStats();
                var covered = new HashSet<string>();
                long changed = 0;
                double peak = 0;
                int at = 0;
                foreach (var (frame,rgb) in Movie.Studio(ctx,show,frames,width,samples,strict:true,stats:stats))
                {
                    Assert.Equal(frames[at++],frame);
                    string shot = shots.Single(s => s.I("start") <= frame && frame < s.I("end")).S("id");
                    covered.Add(shot);
                    byte[] reference = File.ReadAllBytes(Files.Inside(source,$"frames-{width}-{samples}",$"{frame}.rgb"));
                    Assert.Equal(reference.Length,rgb.Length);
                    long sum = 0;
                    int maximum = 0, count = 0;
                    for (int i = 0; i < rgb.Length; i++)
                    {
                        int d = Math.Abs(rgb[i]-reference[i]);
                        sum += d;
                        if (d != 0) count++;
                        maximum = Math.Max(maximum,d);
                    }
                    double mean = (double)sum/rgb.Length;
                    if (count!=0 && Environment.GetEnvironmentVariable("GIA_KEEP_SAMPLES")=="1")
                    {
                        var dir=Directory.CreateDirectory(Files.Inside(source,$"gia-{width}-{samples}")).FullName;
                        File.WriteAllBytes(Files.Inside(dir,$"{frame}.rgb"),rgb);
                    }
                    changed += count;
                    peak = Math.Max(peak,mean);
                    table.AppendLine(FormattableString.Invariant($"{frame}\t{shot}\t{mean:G10}\t{maximum}\t{count}\t{sum}"));
                    Assert.True(mean < .05,$"Part {part}, {width}, {shot}, frame {frame}, mean {mean:G9} on 255, peak {maximum}");
                }
                Assert.Equal(frames.Length,at);
                Assert.True(frames.Length >= 30);
                Assert.Equal(shots.Length,covered.Count);
                Assert.Equal(3,stats.MeshWorkers);
                Assert.Equal(3,stats.Readbacks);
                Assert.True(stats.NativeRGB && stats.NativeMesh && stats.NativeBatches > 0);
                Files.Write(Files.Inside(source,$"drawn-{width}.tsv"),table.ToString());
                output.WriteLine($"{part} {width} {at} frames {covered.Count} shots {changed} channels max mean {peak:R}");
            }
        }
    }
}
