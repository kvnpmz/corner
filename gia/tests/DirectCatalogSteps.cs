using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class DirectCatalogSteps : IDisposable
{
    private readonly PlanningProject project = new(18);
    private readonly JsonObject house = SceneSetup.ReadHouse(Path.Combine(Program.Home,"house"));
    private Result? response;
    private JsonObject choices = null!, gestures = null!;
    private int start;
    private string line = "all", caption = "Well, that is all that I did.";
    private JsonObject[] alternatives = [];
    private double[] starts = [0,.5,.7,.8,1.001,1.22,2];
    public void Dispose() => project.Dispose();

    [When(@"^the filmmaker asks for ""corner direct actions""$")]
    [When("an agent requests the action catalogue as JSON")]
    public void Actions()
    {
        response = project.Ok("direct","actions");
        Assert.False(Directory.Exists(project.Film));
        var holds = Assert.IsType<string[]>(response.Data["holds"]);
        Assert.Equal(6,holds.Length);
        Assert.Contains("g_brace",holds[0]);
        Assert.Contains("b_phone",holds[1]);
        Assert.Contains(holds[0],response.Summary);
        Assert.Contains(holds[1],response.Summary);
        choices = Data.Node(response.Data["cues"]).Obj();
        gestures = Data.Node(response.Data["actions"]).Obj();
    }

    [Then("the catalogue lists look, feel, hand, move, walk, place and idle choices")]
    [Then("cues lists the six scene verbs and idle with settings and named choices")]
    public void Choices()
    {
        Assert.Equal(new[] { "look","feel","hand","move","walk","place","idle" },choices!.Keys());
        Assert.Equal(new[] { "sit","stand","seat","over" },choices.O("place").A("settings").Strings());
        Assert.Contains("snap",choices.O("look").A("manner").Strings());
        Assert.Contains("calm",choices.O("idle").A("style").Strings());
        foreach (var (key,row) in choices)
        {
            string line = Assert.Single(response!.Summary,s => s.StartsWith(key+": ",StringComparison.Ordinal));
            foreach (var value in row.Obj().SelectMany(p => p.Value.Strings()))
                Assert.Contains(value,line);
        }
        var scene = JsonNode.Parse("""
            {"version":1,"end":180,"actors":{"M":{"stand":[0,0,0]},"C":{"sit":[0,1.5,180]}},
             "cameras":{"main":[0,1.4,3,0,1,0,40]},"shots":[{"id":"open","at":0,"camera":"main","visible":["M","C"]}],
             "props":{"cup":{"at":[0.1,1,0.4],"solid":{"cylinder":[0.04,0.1]},"spots":{"rim":[0,0.1,0]}}},"actions":[]}
            """).Obj();
        var cues = scene.A("actions");
        void Add(string actor,string action,IEnumerable<string> names,Func<string,JsonObject> fields)
        {
            foreach (var (i,name) in names.Index()) cues.Add(new JsonArray($"c{cues.Count}",actor,action,2+3*i,fields(name)));
        }
        Add("M","look",choices.O("look").A("manner").Strings(),manner => Data.Object(new { to="C",manner }));
        Add("M","feel",choices.O("feel").A("mood").Strings(),mood => Data.Object(new { mood }));
        Add("M","hand",choices.O("hand").A("grip").Strings(),grip => Data.Object(new { side="L",to="cup",grip }));
        Add("M","hand",choices.O("hand").A("pose").Strings(),pose => pose == "point"
            ? Data.Object(new { side="R",pose,to="C" }) : Data.Object(new { side="R",pose }));
        Add("C","look",house.O("body").Keys(),name => Data.Object(new { to="M."+name }));
        var plan = Directions.Resolve(scene,[],house,checkLength:false);
        Assert.Equal(cues.Count,plan.Beats.Count);
        _ = Directions.Animate(plan,Animation.Silence(plan));
    }

    [Then("it also lists the gestures including bend, custom phrase keys and camera choices")]
    [Then("each entry under actions describes gesture controls, rise and fall as named fields")]
    public void Gestures()
    {
        Assert.Contains("bend",gestures!.Keys());
        Assert.Equal(house.O("gestures").Keys(),gestures.Keys());
        foreach (var (key,group) in house.O("gestures"))
        {
            var expected = group.Obj();
            var row = gestures.O(key);
            Assert.True(JsonNode.DeepEquals(expected.O("controls"),row.O("controls")));
            Assert.Equal(expected.I("rise"),row.I("rise"));
            Assert.Equal(expected.I("fall"),row.I("fall"));
            Assert.Contains(response!.Summary,line => line.StartsWith(key+": ",StringComparison.Ordinal));
        }
        Custom();
    }

    [Then("custom and camera identify the additional modes")]
    public void Custom()
    {
        Assert.Equal("phrase",response!.Data["custom"]);
        Assert.Equal(new[] { "cut","ease","linear","lua","with","follow" },Assert.IsType<string[]>(response.Data["camera"]));
        Assert.Contains(response.Summary,line => line.StartsWith("phrase: ",StringComparison.Ordinal));
        Assert.Contains(response.Summary,line => line.StartsWith("camera: ",StringComparison.Ordinal));
    }

    [Then("help can find worked hand cues by intention such as phone at the ear or two hands on a pistol")]
    public void Holds()
    {
        foreach (var (query,cue) in new[] { ("phone ear","b_phone"),("two hands pistol","g_brace"),("open a folder","g_lift"),
            ("carry box","g_cake"),("hand over dish","f_pull"),("pocket phone","m_phone") })
        {
            var result = Help.Run(new Context(Program.Home,["help",query]));
            Assert.Equal(0,result.Code);
            Assert.Contains(result.Summary.Take(3),line => line.Contains(cue,StringComparison.Ordinal) && line.Contains("virtual_crew/",StringComparison.Ordinal));
        }
    }

    [Given(@"^alternatives for ""Well, that is all\."" with and without measured starts$")]
    public void Hook()
    {
        line = "hook";
        caption = "Well, that is all.";
        starts = [0,.5,.7,.8];
    }

    [Given("a selected reading starts at sample 33599")]
    public void Selected() => start = 33599;

    [Given(@"^the second ""that"" starts 1\.001 seconds into the reading$")]
    public void Repeated() => Assert.Equal(1.001,starts[4]);

    private JsonObject[] Read(int? pick,bool silence=false,int samples=96000)
    {
        if (!Directory.Exists(project.Film)) project.Claim();
        string relative = "library/vo/cache/example.wav";
        string path = project.Ctx.PathTo(relative);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        var speech = new Rng(1).Normal(0,.1,samples).Select(v => (float)v).ToArray();
        if (silence) Array.Clear(speech,24000,19200);
        Wave.WriteMono(path,speech);
        Files.Write(project.FileAt("script.md"),$"**M / {line}** {caption}\n");
        var choice = new JsonObject { ["sample"]=start };
        if (pick != null) choice["pick"] = pick;
        var voices = new JsonObject { ["lines"]=new JsonObject { [line]=choice } };
        Files.Write(project.FileAt("voices.lua"),FilmLua.Encode(voices));
        var reading = new { id=line,speaker="M",text=caption,path=relative,start=0,end=(samples+1599)/1600,samples,sha256=Files.Sha(path) };
        var bank = new JsonObject
        {
            [line] = new JsonArray(Data.Node(new { @event=reading,words=starts }),Data.Node(new { @event=reading }))
        };
        Files.Save(Voicebank.Options(project.Ctx),bank);
        response = project.Ok("direct","18","take",line);
        Assert.False(File.Exists(project.FileAt("out/performance.json")));
        return Data.Node(response.Data["takes"]).Obj().A(line).Select(Data.Obj).ToArray();
    }

    [When("the filmmaker inspects the line")]
    public void Inspect() => alternatives = Read(start == 0 ? null : 0);

    [Then("measured starts of 0, 0.5, 0.7 and 0.8 seconds appear at relative frames 0, 15, 21 and 24")]
    public void Measured()
    {
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse("""[[0,"Well,"],[15,"that"],[21,"is"],[24,"all."]]"""),alternatives[0]["words"]));
        Assert.Equal("measured",alternatives[0].S("word_source"));
        Assert.False(alternatives[0].ContainsKey("placed"));
    }

    [Then("the unmeasured alternative can still show estimates with the original word punctuation")]
    public void Estimated()
    {
        Assert.Equal("estimated",alternatives[1].S("word_source"));
        Assert.Equal(new[] { "Well,","that","is","all." },alternatives[1].A("words").Select(row => row![1].Str()));
    }

    [Then(@"^the measured take frame is 30 and the film frame for that\.2 is 51$")]
    public void Different()
    {
        Assert.Equal(new[] { 0,15,21,24,30,36,59 },alternatives[0].A("words").Select(t => t![0].Int()));
        Assert.Equal(new[] { 0,8,17,25,34,42,51 },alternatives[1].A("words").Select(t => t![0].Int()));
        Assert.False(alternatives[1].ContainsKey("placed"));
        Assert.Equal(51,alternatives[0].O("placed").I("that.2"));
        Assert.Equal(80,alternatives[0].O("placed").I("did"));
    }

    private int Peak()
    {
        using var lua = new FilmLua(project.Film,project.Ctx.House);
        var placed = Voicebank.Projected(project.Ctx,lua,Voicebank.Bank(project.Ctx)).Single().Event;
        placed["words"] = Data.Array(Words.Starts(placed,row => Voicebank.Samples(project.Ctx,row)));
        var scene = JsonNode.Parse("""
            {"version":1,"end":180,"actors":{"M":{"stand":[0,0,0]}},"cameras":{"main":[0,1.4,3,0,1,0,40]},
             "shots":[{"id":"open","at":0,"camera":"main","visible":["M"]}],"actions":[["yes","M","nod","word.all.that.2"]]}
            """).Obj();
        var plan = Directions.Resolve(scene,new JsonArray(placed.DeepClone()),house,checkLength:false);
        return plan.Beats.O("yes").I("peak");
    }

    [Then(@"^the scene resolves word\.all\.that\.2 to frame 51$")]
    public void Exact() => Assert.Equal(51,Peak());

    [Then("a reading without measurements uses the same labelled estimate in inspection and the edit")]
    public void EstimatedPeak()
    {
        alternatives = Read(1,true);
        Assert.False(alternatives[0].ContainsKey("placed"));
        Assert.Equal("estimated",alternatives[1].S("word_source"));
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse("[[15,27]]"),alternatives[1]["silent"]));
        Assert.Equal(47,alternatives[1].O("placed").I("that.1"));
        Assert.Equal(Peak(),alternatives[1].O("placed").I("that.2"));
    }

    public void InspectBeforeCompileAndLabelAnAssumedPick()
    {
        line = "one";
        caption = "One.";
        start = 33599;
        starts = [];
        var takes = Read(0,samples:8000);
        Assert.Equal(20,takes[0].O("placed").I("one"));
        Assert.False(takes[1].ContainsKey("placed"));
        Assert.Contains("estimated take frames",response!.Summary[1]);
        Assert.Contains("film frames one=20",response.Summary[2]);
        JsonObject Timing() => Data.Node(project.Ok("direct","18","takes","--timing").Data["timing"]).Obj().A("rows")[0].Obj();
        Assert.True(JsonNode.DeepEquals(Data.Node(new { line,pick=0,start=20,end=26,assumed=false }),Timing()));
        _ = Read(null,samples:8000);
        Assert.True(Timing().B("assumed"));
        Assert.False(File.Exists(project.FileAt("out/performance.json")));
    }
}

public sealed class DirectCatalogTests
{
    [Fact]
    public void PicksBeforeCompile()
    {
        using var example = new DirectCatalogSteps();
        example.InspectBeforeCompileAndLabelAnAssumedPick();
    }
}
