using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class LookCommandTests : IDisposable
{
    readonly ReviewProject p=new();
    public void Dispose()=>p.Dispose();

    [Fact]
    public void AReplacementDuringTheLookGetsNoRecord()
    {
        p.MovieFile();
        var viewer=new ViewerDouble {Swapped=true};
        var error=Assert.Throws<Failure>(()=>viewer.Run(p));
        Assert.Equal(4,error.Code);
        Assert.Contains("was replaced while",error.Message);
        Assert.False(File.Exists(p.Check(Viewing.Name)));
    }

    [Fact]
    public void AnOverdueProcessAndItsChildStopBeforeTheNextViewer()
    {
        if (!OperatingSystem.IsLinux()) return;
        p.MovieFile();
        string blocked=p.Ctx.PathTo("blocked"),reply=p.Ctx.PathTo("reply"),child=p.Ctx.PathTo("child");
        Files.Write(blocked,"#!/bin/sh\ncat >/dev/null\nsleep 45 &\nprintf '%s\\n' $! > '"+child+"'\nwait\n");
        var answer=Data.Object(new {pictures=Enumerable.Range(1,4).Select(i=>new {picture=i,seen="hands"}),faults=new JsonArray()});
        Files.Write(reply,"#!/bin/sh\ncat >/dev/null\nwhile [ \"$1\" != -o ]; do shift; done\n"+
            "printf '%s\\n' '"+answer.ToJsonString()+"' > \"$2\"\n");
        foreach (string command in new[] {blocked,reply})
            File.SetUnixFileMode(command,UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute);
        File.AppendAllText(p.Ctx.PathTo("gia.toml"),$"[look]\nclaude = \"{blocked}\"\ncodex = \"{reply}\"\n");
        var ctx=p.Command("look","26");
        Assert.Equal(blocked,ctx.Settings.Text("look.claude"));
        Assert.Equal(reply,ctx.Settings.Text("look.codex"));
        using var text=new StringWriter();
        var result=LookCommand.Run(ctx,new ViewingServices(notice:text,share:2,home:p.Ctx.Root));
        Assert.Equal(0,result.Code);
        var record=Data.Object(result.Data).O("look");
        Assert.Equal(Viewing.By[1],record.S("by"));
        Assert.Equal("Claude: no answer within 2 seconds",Assert.Single(record.A("missed")).Str());
        Assert.True(File.Exists(child));
        int id=int.Parse(File.ReadAllText(child).Trim());
        bool Exit()
        {
            try
            {
                using var job=Process.GetProcessById(id);
                return job.HasExited || File.ReadAllText($"/proc/{id}/stat").Split(' ')[2]=="Z";
            }
            catch (Exception e) when (e is ArgumentException or IOException) { return true; }
        }
        Assert.True(SpinWait.SpinUntil(Exit,2000));
        Assert.Empty(Directory.GetDirectories(p.Ctx.PathTo(".build","viewer")));
    }

    [Fact]
    public void AnOldFailedLookCannotObscureACompletedOne()
    {
        p.MovieFile();
        var viewer=new ViewerDouble {Arm=[2,3]};
        Assert.Equal(1,viewer.Run(p).Code);
        File.AppendAllText(p.Check(Viewing.Name),Data.Object(new {sha256=p.Sha,by=(string?)null,missed=new[] {"busy"}}).ToJsonString()+"\n{");
        var result=viewer.Run(p,"--tell");
        Assert.Contains("Still broken",Assert.Single(result.Summary));
        Assert.Equal(0,viewer.Run(p,"--fine","1","The glove is on the table.").Code);
        Assert.Contains("glove is on the table",Assert.Single(viewer.Run(p,"--tell").Summary));
        Assert.Single(viewer.Calls);
    }
}
