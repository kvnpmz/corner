using System.Text;
using System.Text.Json;

namespace Gia.Tests;

public sealed class CatalogTests
{
    [Fact]
    public void NamesGuidesAndInflections()
    {
        using var project=new CatalogSteps();
        project.Sources();
        string[] card=project.Topic("hands");
        Assert.Equal(card,project.Topic("engine/ensemble/hands.py"));
        Assert.Equal(new[] { "ensemble.hands is engine/ensemble/hands.py","Named hand poses.","SHAPES: flat fist" },card[..3]);
        Assert.Contains("Grip.hold(handle) • Close around a handle.",card);
        Assert.DoesNotContain(card,s=>s.Contains("_hidden",StringComparison.Ordinal));
        var found=project.Topic("hands.touching");
        Assert.Equal("ensemble.hands.touching is engine/ensemble/hands.py:5-7",found[0]);
        Assert.Contains("    return side, target",found);
        Assert.Equal("Used in ../archive/corner/part27/props.py:6 return hands.touching(\"L\", m)",found[^1]);
        Assert.Contains("def _hidden(x):",project.Topic("hands._hidden"));
        var shortened=project.Topic("hands.long");
        Assert.True(shortened.Length<6);
        Assert.Contains("gia inspect engine/ensemble/hands.py --symbol long",shortened[^1]);
        Assert.Contains("Props",string.Join(' ',project.Topic("directing")));
        Assert.Contains("# not a heading",project.Topic("props"));
        Assert.DoesNotContain("Doors creak.",project.Topic("props"));
        Assert.Contains("gia help engine/sound.py",project.Topic("Sound")[^1]);
        Assert.Equal("sound is engine/sound.py",project.Topic("sound.py")[0]);
        foreach(string group in new[] { "walk walks walking walked walker","carry carries carried carrying","lens lenses","glass glasses",
            "shoe shoes","rotate rotation rotating","sit sits sitting","face faces facing" })
            Assert.Single(group.Split(' ').Select(Catalog.Stem).Distinct());
        Assert.Equal(6,"car card shoe show phone phonon".Split(' ').Select(Catalog.Stem).Distinct().Count());
    }

    [Fact]
    public void AFirstAttemptCanUseTheStudioWithoutLookingUpOtherFilms()
    {
        using var project=new CatalogSteps();
        project.Sources();
        project.Put("guides/Listening.md","# Earlier dialogue\nA tray with a heliotrope.\n");
        project.Put("masters/part26.mp4","Example");
        project.Put("films/26/scene.lua","--- A rare prop.\nfunction heliotrope() return 12 end\n");
        string[] Fresh(string key)
        {
            var reply=Help.Run(project.ContextFor("help",key,"--no-films","--json"));
            Assert.Equal(reply.Summary,Assert.IsType<string[]>(reply.Data["found"]));
            return reply.Summary.ToArray();
        }
        Assert.Contains(project.Topic("hands.touching"),line=>line.Contains("Used in ../archive/"));
        Assert.Equal(project.Topic("hands.touching")[..^1],Fresh("hands.touching"));
        Assert.Contains(project.Topic("trays"),line=>line.Contains("part27"));
        var trays=Fresh("trays");
        Assert.Contains(trays,line=>line.Contains("serving.tray("));
        Assert.Contains(trays,line=>line.Contains("DIRECTING.md"));
        Assert.DoesNotContain(trays,line=>line.Contains("part27") || line.Contains("Listening.md"));
        Assert.Contains(project.Topic("heliotrope"),line=>line.Contains("films/26/scene.lua"));
        Assert.Contains(project.Topic("heliotrope"),line=>line.Contains("Listening.md"));
        Assert.Equal(2,Assert.Throws<Failure>(()=>Fresh("heliotrope")).Code);
        Assert.Equal(project.Topic("props"),Fresh("props"));
    }

    [Fact]
    public void CSharpAndLuaDeclarationsUseLiveTextOnly()
    {
        using var project=new CatalogSteps();
        project.Sources();
        project.Put("app/Scene/Rig.cs","""
            using System;
            public class Rig
            {
                /// Give the actor a direction.
                [Obsolete]
                public static void Perform(
                    int frame,
                    string direction="left")
                {
                    throw new Exception("reading this must never execute it");
                }
            }
            """);
        string rig=project.Content("app/Scene/Rig.cs","--symbol","Rig.Perform");
        Assert.StartsWith("5     [Obsolete]",rig);
        Assert.EndsWith("11     }",rig);
        Assert.Contains("1 using System",project.Content("app/Scene/Rig.cs","--imports"));
        Assert.Contains("Perform(frame, direction=\"left\") • Give the actor a direction.",project.Topic("rig"));
        project.Put("films/7/set.lua","""
            local s = {}
            local editor = require("boards")
            local dummy = [=[function fake() end]=]
            --- Apply a pose to the actor.
            function s.pose(key, frame)
                if frame < 2 then
                    local function turn() return "end" end
                    return turn()
                end
                for k = 1,2 do editor.preview(k) end
                return 0
            end
            error("never evaluate")
            return s
            """);
        project.Put("films/7/boards.lua","local b = {}\nfunction b.preview(f) return f end\nreturn b\n");
        project.Put("films/8/set.lua","require('boards').preview(3)\n");
        string pose=project.Content("films/7/set.lua","--symbol","pose");
        Assert.StartsWith("5 function s.pose",pose);
        Assert.EndsWith("12 end",pose);
        Assert.DoesNotContain("never evaluate",pose);
        Assert.Contains("2 local editor = require",project.Content("films/7/set.lua","--imports"));
        string all=project.Content("films/7/set.lua","--outline");
        Assert.Contains("7 s.pose.turn()",all);
        Assert.DoesNotContain("fake",all);
        string callers=project.Content("films/7/boards.lua","--callers","preview");
        Assert.Contains("films/7/set.lua:10 s.pose",callers);
        Assert.DoesNotContain("films/8/",callers);
        project.Put("app/Scene/Show.cs","public class Show { public void Enter() => Rig.Perform(20); }");
        Assert.Contains("app/Scene/Show.cs:1 Show.Enter",project.Content("app/Scene/Rig.cs","--callers","Rig.Perform"));
        project.Put("films/7/broken.lua","return {");
        Assert.Equal(2,Assert.Throws<Failure>(()=>project.InspectSource("films/7/broken.lua")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>project.InspectSource("films/7/set.lua","--symbol","fake")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>project.InspectSource("films/7/set.lua","--summary","--imports")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>project.InspectSource("films/7/set.lua","--if-sha","abcd")).Code);
    }

    [Fact]
    public void HelpAndInspectionFindEveryConstantInTheDeclaration()
    {
        using var project=new CatalogSteps();
        project.Sources();
        const string path="app/Model/Panel.cs";
        project.Put(path,"""
            public static class Panel
            {
                public const double Tilt = 23, Radius = .174,
                    Floor = .203;
                public static readonly int First = 1, Next = First + 1, Last = 7;
                private const int Top = 5, Bottom = 9;
                public static int X = 3, Y = 10;
            }
            """);
        var card=project.Topic("Model.Panel");
        foreach (string signature in new[] {"Tilt = 23","Radius = .174","Floor = .203","First = 1","Next","Last = 7"})
            Assert.Single(card,line=>line==signature);
        Assert.Equal(9,card.Length);
        Assert.Contains("Panel.Radius is "+path+":3-4",project.Topic("panel.radius")[0]);
        Assert.Contains("Floor = .203;",string.Join('\n',project.Topic("Model.Panel.Floor")));
        string source=project.Content(path,"--symbol","Panel.Floor");
        Assert.Contains("Tilt = 23",source);
        Assert.Contains("Radius = .174",source);
        Assert.Contains("Floor = .203;",source);
        Assert.DoesNotContain("First",source);
        Assert.Contains("Panel.Bottom = 9",project.Content(path,"--outline"));
    }

    [Fact]
    public void QualifiedHelpKeepsParentsInDifferentlyNamedFiles()
    {
        using var project=new CatalogSteps();
        project.Sources();
        project.Put("app/Scene/Motion.cs","""
            public class Company<T>
            {
                public class Grip : Company<int>
                {
                    public void Reach()
                    {
                        void Stretch() {}
                        Stretch();
                    }
                }
            }
            """);
        project.Put("app/Scene/More.cs","public class Other { public void Reach() {} }");
        Assert.Contains("public void Reach()",string.Join('\n',project.Topic("Grip.Reach")));
        Assert.Contains("void Stretch() {}",string.Join('\n',project.Topic("reach.stretch")));
        Assert.Contains("public class Grip",string.Join('\n',project.Topic("company.Grip")));
        Assert.Contains("More.cs",project.Topic("More.Reach")[0]);
        Assert.Contains("Motion.cs",project.Topic("motion.reach")[0]);
        project.Put("app/Scene/Elsewhere.cs",@"public class H\u0061nd { public void Lift() {} }");
        Assert.Contains("Elsewhere.cs",project.Topic("hand.lift")[0]);
    }

    [Fact]
    public void CrossModuleCallsRespectAliasesWildcardsAndReceiverScope()
    {
        using var project=new CatalogSteps();
        project.Sources();
        project.Put("engine/ledger.py","def tally(k):\n    return k\n\n\nclass Book:\n    def page(self):\n        return self.tip()\n\n    def tip(self):\n        return 1\n\n\nTOTAL = tally(0)\n");
        project.Put("engine/stage.py","import ledger\nledger.tally(1)\nledger.Book().tip()\n");
        project.Put("engine/alias.py","import ledger as books\n\n\ndef count():\n    return books.tally(2)\n");
        project.Put("engine/direct.py","from ledger import tally as total\ntotal(3)\n");
        project.Put("engine/hub.py","from ledger import *\n");
        project.Put("engine/leaf.py","from hub import *\ntally(4)\n");
        project.Put("engine/dyn.py","import ledger\ngetattr(ledger, \"tally\")(5)\n");
        project.Put("engine/other.py","import ledger\n\n\ndef tally(k):\n    return k\n\n\ntally(9)\n");
        project.Put("engine/third.py","import other\nother.tally(9)\nother.Book().tip()\n");
        project.Put("engine/sound.py","def render(mix):\n    return mix.balance(1)\n");
        project.Put("episodes/part18/staging.py","import ledger\nledger.tally(6)\n");
        project.Put("episodes/part18/work/snap.py","import ledger\nledger.tally(0)\n");
        project.Put("tests/test_probe.py","import ledger\nledger.tally(7)\n");
        foreach(int n in new[] { 18,19 })
        {
            project.Put($"episodes/part{n}/mix.py","def balance(session):\n    return session\n");
            project.Put($"episodes/part{n}/play.py",$"import mix\nmix.balance({n-16})\n");
        }
        string[] Calls(string file,string name) => project.Content(file,"--callers",name,"--budget","4000").Split('\n');
        string[] tally=Calls("engine/ledger.py","tally");
        Assert.Equal("8 calls in 8 files: 6 engine, 1 episodes/part18, 1 tests",tally[0]);
        Assert.Equal("engine/ledger.py:13 <module>: TOTAL = tally(0)",tally[1]);
        Assert.Contains("engine/alias.py:5 count: return books.tally(2)",tally);
        Assert.Contains("engine/direct.py:2 <module>: total(3)",tally);
        Assert.Contains("engine/dyn.py:2 <module>: getattr(ledger, \"tally\")(5)",tally);
        Assert.Contains("engine/leaf.py:2 <module>: tally(4)",tally);
        Assert.Contains("engine/stage.py:2 <module>: ledger.tally(1)",tally);
        Assert.Contains("episodes/part18/staging.py:2 <module>: ledger.tally(6)",tally);
        Assert.Contains("tests/test_probe.py:2 <module>: ledger.tally(7)",tally);
        Assert.Equal(tally,Calls("engine/direct.py","total")[1..]);
        Assert.Equal(tally,Calls("engine/leaf.py","tally")[1..]);
        const string guess="~ marks a call matched by name alone, its receiver unresolved";
        Assert.Equal(new[] { "2 calls in 2 files: 2 engine",guess,"engine/ledger.py:7 Book.page: return self.tip()",
            "~engine/stage.py:3 <module>: ledger.Book().tip()" },Calls("engine/ledger.py","Book.tip"));
        Assert.Equal(new[] { "2 calls in 2 files: 1 engine, 1 episodes/part18",guess,
            "~engine/sound.py:2 render: return mix.balance(1)","episodes/part18/play.py:2 <module>: mix.balance(2)" },
            Calls("episodes/part18/mix.py","balance"));
    }

    [Fact]
    public void RegistryAndOutputContractFitOnOnePage()
    {
        using var json=new StringWriter();
        Assert.Equal(0,Program.Dispatch(Program.Home,["help","--json"],json));
        string raw=json.ToString();
        Assert.InRange(Encoding.UTF8.GetByteCount(raw),1,2048);
        using var doc=JsonDocument.Parse(raw);
        var root=doc.RootElement;
        Assert.Equal(Parts.Commands.Keys.Order(StringComparer.Ordinal),root.GetProperty("commands").EnumerateArray()
            .Select(entry=>entry.GetProperty("name").GetString()));
        Assert.Contains("RESULT",root.GetProperty("output_contract").GetString());
        Assert.Equal("running",root.GetProperty("exit_codes").GetProperty("5").GetString());
        using var text=new StringWriter();
        Assert.Equal(0,Program.Dispatch(Program.Home,["help"],text));
        string page=text.ToString().TrimEnd();
        Assert.InRange(page.Split('\n').Length,1,15);
        foreach(var (name,entry) in Parts.Commands)
        {
            Assert.Contains(name,page);
            var answer=Help.Describe(name);
            Assert.Equal(name,answer.Data["command"]);
            Assert.StartsWith("usage: gia "+name,Assert.IsType<string>(answer.Data["usage"]));
            Assert.NotEmpty(entry.Examples);
            foreach(string cmd in entry.Examples) Assert.Contains(answer.Summary,line=>line.Contains(cmd,StringComparison.Ordinal));
        }
    }

    [Fact]
    public void SharedMapKeepsEngineFunctionsAndFitsTheOriginalBudget()
    {
        var context=new Context(Program.Home,["inspect","--map"]);
        var (text,tokens,slot)=RepoMap.Build(context);
        Assert.Null(slot);
        Assert.InRange(tokens,1,4000);
        Assert.Contains("Touching",text);
        Assert.Contains("Optional film hooks",text);
        Assert.DoesNotContain("films/",text);
        Assert.DoesNotContain("Only filenames fit",text);
    }
}
