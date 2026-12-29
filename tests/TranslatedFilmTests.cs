using System.Text;
using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class TranslatedFilmTests(ITestOutputHelper output)
{
    static void Same(JsonNode? expected,JsonNode? actual,string where,double tolerance,ref int count,ref double maximum)
    {
        if (expected is JsonObject a && actual is JsonObject b)
        {
            Assert.Equal(a.Keys().Order(),b.Keys().Order());
            foreach (var (key,value) in a) Same(value,b[key],where+"."+key,tolerance,ref count,ref maximum);
        }
        else if (expected is JsonArray c && actual is JsonArray d)
        {
            Assert.Equal(c.Count,d.Count);
            for (int i=0;i<c.Count;i++) Same(c[i],d[i],$"{where}[{i}]",tolerance,ref count,ref maximum);
        }
        else if (expected.IsNumber() && actual.IsNumber())
        {
            var difference=Math.Abs(expected.Num()-actual.Num());
            if (!(difference<=tolerance))
                Assert.Fail($"{where} expected {expected}, got {actual}");
            count++;
            maximum=Math.Max(difference,maximum);
        }
        else if (!JsonNode.DeepEquals(expected,actual))
            Assert.Fail($"{where} expected {expected}, got {actual}");
    }

    [ArchiveFact]
    public void RebuildAllFourTranslatedScenesWithoutRecordedHooks()
    {
        foreach (int n in new[]{31,47,53,56})
        {
            var ctx=new Context(Program.Home,[]) { Episode=n };
            string source=Files.Inside(ctx.Settings.Text("paths.archive"),"part"+n);
            string Original(string name)=>Files.Inside(source,name);
            JsonNode Read(string key)=>Files.Load(Original(key+".json"));
            var show=Directed.Compile(ctx,false);
            var log=new StringBuilder();
            void Compare(string name,JsonNode? expected,JsonNode? got,double tolerance=0)
            {
                int count=0;
                double maximum=0;
                Same(expected,got,$"{n}/{name}",tolerance,ref count,ref maximum);
                log.AppendLine($"{name} {count} numbers, maximum {maximum:R}");
            }
            Assert.Equal(Files.Sha(Original("SCRIPT.md")),Files.Sha(Files.Inside(ctx.Film,"script.md")));
            Assert.Equal(Briefs.Split(File.ReadAllText(Original("PROMPT.md")),"original").Film,
                Briefs.Split(File.ReadAllText(Files.Inside(ctx.Film,"brief.md")),"translation").Film);
            foreach (string file in Directory.EnumerateFiles(ctx.Film,"*.glsl"))
                Assert.Equal(Files.Sha(Original(Path.GetFileName(file))),Files.Sha(file));
            Assert.Empty(Briefs.Problems(ctx,File.ReadAllText(Files.Inside(ctx.Film,"brief.md")),n));
            Assert.Equal(Files.Sha(Original("candidate.srt")),Files.Digest(show.Sidecar));
            Compare("voices",Read("voices"),show.Voices);
            Compare("performance",Read("performance"),show.Plan.Events);
            var board=Read("shots").Obj();
            var cues=Read("cues").Obj();
            string[] props=n switch {47=>["tray","pistol","sheet","doorframe"],53=>["pistol"],_=>[]};
            foreach (string prop in props)
                foreach (var scope in new[]{board.O("stage"),cues})
                {
                    var at=scope.O("props").O(prop);
                    Assert.Equal("python",at.S("at"));
                    at["at"]="lua";
                }
            string[] lenses=n switch {53=>["open","pair","drive"],56=>["ride"],_=>[]};
            foreach (string key in lenses)
            {
                Assert.Equal("python",cues.O("cameras").S(key));
                cues.O("cameras")[key]="lua";
            }
            Compare("cues",cues,show.Plan.Setup.Scene);
            Compare("shots",board,show.Plan.Board);
            Compare("beats",Read("direction")["beats"],show.Plan.Beats);
            Compare("cameras",Read("cameras")["frames"],Data.Node(show.Cameras.Select(c=>c.Json())),1e-12);
            Compare("animation",Read("animation"),Data.Node(show.Animation),1e-6);
            Compare("articulation",Read("articulation"),Data.Node(show.Articulation),1e-6);
            using var audio=new FilmLua(ctx.Film,ctx.House);
            using var work=new MixFixture();
            var (session,gain)=Mixer.Render(show.Plan,audio,row=>Voicebank.Samples(ctx,row),name=>Sound.Raw(Mixer.Recording(ctx,name)));
            Sound.Master(work.Folder,session.Stems,gain);
            var tracks=Mixer.Verify(work.Folder,show.Plan,audio);
            Assert.Equal(6,tracks.Count);
            Mixer.Isolated(show.Plan.Events,tracks,audio.Read("checks").Obj());
            foreach (string name in Mixer.Layers)
            {
                var old=Wave.ReadLayer(Original("audio/"+name+".wav"),show.Plan.Frames*Sound.Spf,name=="mix");
                var (correlation,level,peak)=MixArchive.Difference(old,tracks[name]);
                Assert.True(correlation>.999 && Math.Abs(level)<.1,$"{n} {name} correlation {correlation:R}, dB {level:R}");
                log.AppendLine($"{name} r {correlation:R}, dB {level:R}, peak {peak:R}");
            }
            using var play=new Play(ctx,show);
            Production.Story(play);
            string result=$"Part {n} {show.Plan.Frames} frames, {show.Plan.Events.Count} lines, {show.Plan.Board.A("shots").Count} shots\n"+log;
            output.WriteLine(result);
            Files.Write(ctx.PathTo(".golden","Prepare",n.ToString(),"translated.txt"),result);
        }
    }
}
