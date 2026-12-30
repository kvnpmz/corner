using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Let an operator or assistant act on reliable local state")]
public sealed class CatalogSteps : IDisposable
{
    readonly string root=Directory.CreateTempSubdirectory("catalog-").FullName;
    Result? lookup,definition;
    public void Dispose() => Directory.Delete(root,true);

    internal void Put(string file,string text) => Files.Write(Files.Inside(root,file),text);
    internal Context ContextFor(params string[] args) => new(root,args);
    internal Result InspectSource(params string[] args) => Inspect.Run(ContextFor(["inspect",..args]));
    internal string Content(params string[] args) => Assert.IsType<string>(InspectSource([..args,"--json"]).Data["content"]);
    internal string[] Topic(string query) => Help.Run(ContextFor("help",query)).Summary.ToArray();

    [Given("an operator needs to find an existing capability")]
    public void Sources()
    {
        Put("gia.toml",$"[paths]\narchive = \"{root}/archive/corner\"\n");
        Put("DIRECTING.md","""
            # Directing

            Read this first.

            ## Props

            A tray needs two hands. Glasses slide when it tips.

            | Piece | How to use it |
            |---|---|
            | **Trays** | `serving.tray` keeps its load level |

            ```sh
            # not a heading
            gia build N prep
            ```

            ## Sound

            Doors creak.
            """);
        Put("engine/sound.py","\"\"\"Sounds.\"\"\"\n");
        Put("engine/ensemble/hands.py","\"\"\"Named hand poses.\"\"\"\nSHAPES = {\"flat\": 1, \"fist\": 2}\n\n\n"+
            "def touching(side, target):\n    \"\"\"Aim a fingertip at a point.\"\"\"\n    return side, target\n\n\n"+
            "def _hidden(x):\n    return x\n\n\nclass Grip:\n    \"\"\"A closed hand.\"\"\"\n\n"+
            "    def hold(self, handle):\n        \"\"\"Close around a handle.\"\"\"\n        return handle\n\n\n"+
            "def long(x):\n    \"\"\"Many steps.\"\"\"\n"+string.Concat(Enumerable.Range(0,60).Select(i=>$"    x += {i}\n"))+"    return x\n");
        Put("engine/serving.py","\"\"\"Waiters at work.\"\"\"\n\n\ndef tray(mesh, load):\n    \"\"\"Carry a loaded tray level.\"\"\"\n\n\n"+
            "def hold(mesh):\n    \"\"\"Hold a menu.\"\"\"\n");
        Put("archive/corner/part27/props.py","\"\"\"Silver plates and a tray.\"\"\"\nfrom ensemble import hands\n\n\ndef silver_tray(m):\n    return hands.touching(\"L\", m)\n");
        Put("archive/corner/part12/props.py","def old_tray(m):\n    pass\n");
        Put("scene.py","\"\"\"An example.\"\"\"\nimport math\nclass Rig:\n    @staticmethod\n    def pose(value):\n"+
            "        return math.floor(value)\nraise Exception(\"do not import\")\n");
    }

    [When("the operator searches help and inspects a Python definition")]
    public void Lookup()
    {
        lookup=Help.Run(ContextFor("help","carrying","trays"));
        definition=InspectSource("scene.py","--symbol","Rig.pose");
    }

    [Then("the operator can find guides, functions and earlier examples")]
    public void Search()
    {
        string text=string.Join('\n',lookup!.Summary);
        Assert.Contains("serving.tray(mesh, load) • Carry a loaded tray level.",text);
        Assert.Contains("DIRECTING.md \"Props\" • **Trays** | `serving.tray` keeps its load level",text);
        Assert.Contains("../archive/corner/part27/props.py:5 silver_tray",text);
        Assert.DoesNotContain("old_tray",text);
        Assert.DoesNotContain("Doors",text);
        Assert.Equal(new[] { "../archive/corner/part27/props.py • Silver plates and a tray.", "../archive/corner/part27/props.py:5 silver_tray" },
            Topic("silver plates").TakeLast(2));
        Assert.Equal(2,Assert.Throws<Failure>(()=>Topic("zeppelin")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>Topic("how do I")).Code);
    }

    [Then("inspect paginated source or changes without executing the episode")]
    public void InspectPages()
    {
        Assert.Contains("4     @staticmethod",definition!.Summary);
        Assert.DoesNotContain(definition.Summary,line=>line.Contains("raise Exception",StringComparison.Ordinal));
        Assert.Contains("An example.",Content("scene.py","--summary"));
        Assert.Contains("Rig.pose(value)",Content("scene.py","--outline"));
        Assert.Contains("import math",Content("scene.py","--imports"));
        Assert.Contains("6 Rig.pose",Content("scene.py","--callers","floor"));
        var unchanged=InspectSource("scene.py","--if-sha",Files.Sha(Path.Combine(root,"scene.py"))[..12]);
        Assert.True(Assert.IsType<bool>(unchanged.Data["unchanged"]));
        Assert.DoesNotContain("content",unchanged.Data.Keys);
        File.Copy(Path.Combine(root,"scene.py"),Path.Combine(root,"old.py"));
        Put("scene.py","def new():\n"+string.Concat(Enumerable.Repeat("    pass\n",24)));
        Assert.Contains("+def new()",Content("scene.py","--changed","--base","old.py"));
        var page=InspectSource("scene.py","--symbol","new","--budget","64","--page","2","--json");
        Assert.Equal(2,page.Data["page"]);
        string chunk=Assert.IsType<string>(page.Data["content"]);
        Assert.True(chunk.Length<=192);
        Assert.Contains("25     pass",chunk);
        var plain=InspectSource("scene.py","--symbol","new","--page","2");
        Assert.Contains("13     pass",plain.Summary);
        Assert.True(plain.Summary.Count<=14);
        Assert.Equal(2,Assert.Throws<Failure>(()=>InspectSource("scene.py","--budget","0")).Code);
        Assert.Equal(3,Assert.Throws<Failure>(()=>InspectSource("../fake_check.py")).Code);
    }

    [Then("generating an episode map does not scan sibling episodes")]
    public void Map()
    {
        var ctx=ContextFor("inspect","--map");
        string shared=RepoMap.Build(ctx).Text;
        Put("films/7/set.lua","local s = {}\nfunction s.older() return true end\nreturn s\n");
        Put("films/7/out/set.lua","this is not Lua\n");
        Put("films/8/set.lua","this is not Lua either\n");
        Put("films/9/brief.md","A film that is still being planned.\n");
        var (text,tokens,slot)=RepoMap.Build(ctx,7);
        Assert.Equal("films/7/",slot);
        Assert.Contains("films/7/set.lua: 2 s.older()",text);
        Assert.DoesNotContain("films/8",text);
        Assert.DoesNotContain("films/9",text);
        Assert.DoesNotContain("out/set.lua",text);
        Assert.DoesNotContain(root,text);
        Assert.InRange(tokens,1,RepoMap.Budget);
        Assert.Contains("films/7/set.lua",Content("--map","7","--budget","4000"));
        Assert.Equal(shared,RepoMap.Build(ctx).Text);
        Assert.Throws<Failure>(()=>RepoMap.Build(ctx,8));
        Assert.Throws<Failure>(()=>RepoMap.Build(ctx,9));
    }

    [Then(@"^""corner help helpers"" lists common staging signatures and choices from current engine source$")]
    public void Helpers()
    {
        var response=Help.Run(new Context(Program.Home,["help","helpers"]));
        string text=string.Join('\n',response.Summary);
        Assert.True(text.Length<2500);
        Assert.Contains("spec(wrist, guide, fwd, palm, shape)",text);
        Assert.Contains("Spec(wrist, guide, fwd, palm, shape=\"rest\")",text);
        Assert.Contains("GRIPS: touch",text);
        Assert.Contains("Box(center, size, c,",text);
        Assert.Contains("ease(f, a, b)",text);
        Assert.Contains("fx(name, options)",text);
        Assert.Contains("When(plan, anchor)",text);
        var house=SceneSetup.ReadHouse(Path.Combine(Program.Home,"house"));
        foreach(string field in new[] { "grips","poses","body","manners","moods","idles" })
            Assert.Contains(field.ToUpperInvariant()+": "+string.Join(' ',house.O(field).Keys()),text);
        Assert.Contains("SHAPES: "+string.Join(' ',Hands.Shapes.Keys),text);
    }
}
