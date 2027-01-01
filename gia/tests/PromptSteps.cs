using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Let an operator or assistant act on reliable local state")]
public sealed class PromptSteps : IDisposable
{
    readonly PlanningProject project = new(11);
    string? sha;
    Result? answer;
    const string Note = "  Keep {N} and {SHA}.\nChange only the opening.  ";

    public void Dispose() => project.Dispose();

    [Given("an unapproved candidate, a brief and review notes")]
    public void Cut()
    {
        Files.Write(project.Draft,"## This film\n### Story\nA missing bus.\n### Fixed\nKeep the ending.\n### References\nUse the blue sign.\n");
        project.Begin();
        project.Claim();
        Files.Write(project.FileAt("out/candidate_11.mp4"),"private candidate bytes");
        sha = Files.Sha(project.FileAt("out/candidate_11.mp4"));
        Files.Write(project.FileAt("out/candidate.sha256"),sha+"  films/11/out/candidate_11.mp4\n");
        Files.Write(project.FileAt("notes.md"),$"## Candidate {sha}\nPrivate to this cut. Check the last word.\n");
    }

    [When("the owner requests an iteration prompt with a new note")]
    public void Iterate() => answer = project.Ok("prompt","iterate","11","--notes",Note);

    [Then("the prompt carries the owner's words, current movie hash, story, fixed choices, references and recent notes")]
    public void PromptText()
    {
        string text = Assert.IsType<string>(answer!.Data["prompt"]);
        foreach (var line in new[] { Note,sha!,"Keep the ending.","A missing bus.","Use the blue sign.","Check the last word.",
                                      "CONTRACT.md","Do not release it.","films/11" })
            Assert.Contains(line,text);
        var resume = Data.Node(answer.Data["resume"]).Obj();
        Assert.False(resume.ContainsKey("shots"));
        Assert.Equal(sha,resume.S("candidate_sha256"));
        string notes = project.Ctx.PathTo("feedback.txt");
        Files.Write(notes,"Tighten the {opening} in next/early.\n");
        var reply = project.Ok("prompt","iterate","11","--notes","@"+notes);
        Assert.Contains(File.ReadAllText(notes),Assert.IsType<string>(reply.Data["prompt"]));
    }

    [Then("no approval is recorded")]
    public void NoApproval()
    {
        Assert.False(Directory.Exists(project.FileAt("out/checks/release")));
        Assert.False(Directory.Exists(project.FileAt("out/release")));
        Assert.Equal(3,project.Run("prompt","release","11","--sha",sha!).Code);
        Assert.False(Directory.Exists(project.FileAt("out/checks/release")));
    }

    [Then("a frozen movie refuses an iteration prompt")]
    public void Frozen()
    {
        Files.Save(project.FileAt("out/checks/release/approval.json"),new { sha });
        Assert.Equal(3,project.Run("prompt","iterate","11","--notes",Note).Code);
    }
}
