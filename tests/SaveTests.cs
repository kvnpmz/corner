using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SaveTests
{
    private static string Initialize(PlanningProject project)
    {
        var ctx = project.Ctx;
        var env = new Dictionary<string,string?>
        {
            ["GIT_CEILING_DIRECTORIES"]=Path.GetDirectoryName(project.Root),
            ["GIT_CONFIG_NOSYSTEM"]="1",["GIT_CONFIG_GLOBAL"]="/dev/null",["GIT_CONFIG_PARAMETERS"]=null,
            ["GIT_CONFIG_COUNT"]="0",["GIT_DIR"]=null,["GIT_WORK_TREE"]=null,["GIT_INDEX_FILE"]=null,
            ["GIT_COMMON_DIR"]=null,["GIT_OBJECT_DIRECTORY"]=null,["GIT_ALTERNATE_OBJECT_DIRECTORIES"]=null,
            ["GIT_ALLOW_PROTOCOL"]="",["GIT_TERMINAL_PROMPT"]="0"
        };
        Assert.False(Directory.Exists(ctx.PathTo(".git")));
        _ = ProcessTool.Run("git",["init","-q","-b","main"],project.Root,env:env).Require("git init");
        string Git(params string[] args) => Repository.Git(ctx,args);
        Assert.Equal(project.Root,Git("rev-parse","--show-toplevel"));
        Git("config","user.name","Milestone test");
        Git("config","user.email","example@invalid");
        Git("add","gia.toml");
        Git("commit","-q","-m","Base");
        Git("add","draft.md");
        return Git("rev-parse","HEAD");
    }

    [Fact]
    public void LocalHistoryKeepsTheIndexAndUsesVerifiedBlobs()
    {
        using var project = new PlanningProject(19);
        string head = Initialize(project);
        project.Claim();
        var ctx = project.Ctx;
        string Git(params string[] args) => Repository.Git(ctx,args);
        var index = Files.Sha(ctx.PathTo(".git","index"));
        Files.Write(project.FileAt("set.lua"),"return {}\n");
        Files.Write(project.FileAt("out/scratch"),"scratch\n");
        Files.Save(project.FileAt("out/approved.json"),new { line=new[] { "A","take.wav","digest" } });
        Files.Save(project.FileAt("out/take-decisions.json"),new { choices=new { line=0 } });
        Files.Save(project.FileAt("out/saved-times.json"),new[] { new { id="line",start=12,end=20 } });
        string media = project.FileAt("media/door.wav");
        Files.Write(media,"local door sound");
        string sha = Files.Sha(media);
        Assert.Equal(3,Assert.Throws<Failure>(() => Saves.Save(ctx,19,"prep")).Code);
        string commit = Saves.Save(ctx,19,"approve");
        string root = commit+":films/19/";
        string blob = project.FileAt("out/checks/direction-inputs/"+sha);
        Assert.Equal(sha,Files.Sha(blob));
        Assert.Equal("return {}",Git("show",root+"set.lua"));
        var metadata = JsonNode.Parse(Git("show",root+".recovery.json")).Obj();
        Assert.True(JsonNode.DeepEquals(Contracts.Identity(19),metadata["stamp"]));
        Assert.Equal("approve",metadata.S("step"));
        Assert.Equal("git",metadata.O("files").O("set.lua").S("source"));
        Assert.Equal("out/checks/direction-inputs/"+sha,metadata.O("files").O("media/door.wav").S("source"));
        Assert.Equal(new[] { ".recovery.json","card.md","out/approved.json","out/saved-times.json","out/take-decisions.json","set.lua" },Git("ls-tree","-r","--name-only",root.TrimEnd('/')).Split('\n'));
        Assert.Equal(commit,Saves.Save(ctx,19,"approve"));
        Files.Write(project.FileAt("set.lua"),"return {changed=true}\n");
        var next = Saves.Save(ctx,19,"approve");
        Assert.NotEqual(commit,next);
        Assert.Equal(commit,Git("rev-parse",next+"^"));
        Assert.Equal(next,Git("rev-parse","refs/gia/part19/approve"));
        Assert.False(File.Exists(project.FileAt(".recovery.json")));
        Assert.Equal(head,Git("rev-parse","HEAD"));
        Assert.Equal(index,Files.Sha(ctx.PathTo(".git","index")));
        Files.Write(blob,"changed");
        Assert.Equal(3,Assert.Throws<Failure>(() => Saves.Save(ctx,19,"prep")).Code);
    }

    [Fact]
    public void RetryBindsTheProjectAndSpecificFailedStep()
    {
        using var project = new PlanningProject(19);
        _ = Initialize(project);
        project.Claim();
        var ctx = project.Ctx;
        var path = Jobs.PathFor(ctx,19);
        Assert.Equal(3,project.Run("save","19","prep").Code);
        Assert.Equal(2,project.Run("save","19","verify").Code);
        Files.Save(path,new { save_error="failed",mode="prep",cwd=project.Film });
        Assert.Equal(3,project.Run("save","19","prep").Code);
        Files.Save(path,new { save_error="failed",mode="prep",cwd=project.Root });
        Assert.Equal(3,project.Run("save","19","candidate").Code);
        var saved = project.Ok("save","19","prep");
        Assert.Equal(Repository.Git(ctx,"rev-parse","refs/gia/part19/prep"),saved.Data["milestone"]);
    }

    [Fact]
    public void NoImplicitParentCheckout()
    {
        using var project = new PlanningProject(19);
        project.Claim();
        Assert.Equal(3,Assert.Throws<Failure>(() => Saves.Save(project.Ctx,19,"workprint")).Code);
        Assert.False(Directory.Exists(project.Ctx.PathTo(".git")));
    }

    [Fact]
    public void CompareAgainstOnlyTheSelectedProjectHead()
    {
        using var project=new PlanningProject(19);
        var ctx=new Context(Program.Home,["--project",project.Root,"inspect","films/19/set.lua","--changed","--json"]);
        Files.Write(project.FileAt("set.lua"),"local a = {}\nfunction a.open() return 0 end\nreturn a\n");
        Assert.Equal(2,Assert.Throws<Failure>(()=>Inspect.Run(ctx)).Code);
        _=Initialize(project);
        _=Repository.Git(ctx,"add","films/19/set.lua");
        _=Repository.Git(ctx,"commit","-q","-m","Set");
        Assert.Equal("No line changes",Inspect.Run(ctx).Data["content"]);
        Files.Write(project.FileAt("set.lua"),"local a = {}\nfunction a.open() return 1 end\nreturn a\n");
        string diff=Assert.IsType<string>(Inspect.Run(ctx).Data["content"]);
        Assert.Equal("--- HEAD\n+++ films/19/set.lua\n@@ -1,3 +1,3 @@\n local a = {}\n-function a.open() return 0 end\n+function a.open() return 1 end\n return a",diff);
    }
}
