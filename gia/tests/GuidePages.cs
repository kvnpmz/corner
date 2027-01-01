using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed partial class GuideCommands
{
    static IEnumerable<string> Pages() =>
        Directory.EnumerateFiles(Files.Inside(Root,"guides"),"*.md",SearchOption.AllDirectories)
            .Prepend(Files.Inside(Root,"README.md"));

    static string Prose(string path) => Regex.Replace(File.ReadAllText(path),@"(?ms)^```.*?^```[ \t]*\r?$","");

    static IEnumerable<string> Anchors(string path)
    {
        foreach (Match header in Regex.Matches(Prose(path),@"(?m)^#+ +(.+?)\s*$"))
            yield return Regex.Replace(header.Groups[1].Value.ToLowerInvariant(),@"[^\w\- ]","").Replace(' ','-');
    }

    [Fact]
    public void GuideLinksAndNamedSectionsCanBeFollowed()
    {
        int links=0,sections=0;
        foreach (string path in Pages())
        foreach (Match link in Regex.Matches(Prose(path),@"\]\(([^)\s]+)\)"))
        {
            string target=link.Groups[1].Value;
            if (Regex.IsMatch(target,@"^[a-z]+:")) continue;
            string[] parts=target.Split('#',2);
            string file=parts[0]=="" ? path : Path.GetFullPath(parts[0],Path.GetDirectoryName(path)!);
            Assert.StartsWith(Root+"/",file);
            if (file.EndsWith(".mp4") && !Directory.Exists(Path.Combine(Root,"masters"))) continue;
            Assert.True(Path.Exists(file),path+" links to "+target);
            links++;
            if (parts.Length==2)
            {
                Assert.True(Anchors(file).Contains(parts[1]),path+" names a missing heading in "+target);
                sections++;
            }
        }
        Assert.True(links>100);
        Assert.True(sections>20);
    }

    [Fact]
    public void AbsolutePathsLeadToTheNamedPlace()
    {
        int checkedPaths=0;
        foreach (string file in Pages())
        foreach (Match match in Regex.Matches(File.ReadAllText(file),@"(?<![\w./:-])/workspace/[\w./+-]*\w"))
        {
            string path=match.Value;
            if (Regex.IsMatch(path,@"partN\b")) continue;
            const string studio="/workspace/gia";
            if (path.StartsWith(studio)) path=Root+path[studio.Length..];
            if (!path.StartsWith(Root) && Environment.GetEnvironmentVariable("GIA_ARCHIVES")!="1") continue;
            Assert.True(Path.Exists(path),file+" names "+path);
            checkedPaths++;
        }
        Assert.True(checkedPaths>=10);
    }

    static IEnumerable<string> Instructions(string markdown)
    {
        foreach (Match match in Regex.Matches(markdown,@"(?ms)^```sh\r?\n(.*?)^```|`([^`\n]+)`"))
        foreach (string raw in (match.Groups[1].Success ? match.Groups[1].Value : match.Groups[2].Value).Split('\n'))
        {
            string line=raw.Trim().Replace("{{N}}","N").Replace("{RANGE}","42-46");
            if (!Regex.IsMatch(line,@"^(?:\./)?gia\s")) continue;
            yield return Regex.Replace(line,@"\b(N|PART|FILE|MOVIE|SHA|PARTS|ID)\b",m=>m.Value switch
            {
                "N" or "PART"=>"26","FILE"=>"film.md","MOVIE"=>"old.mp4","SHA"=>new string('a',64),"PARTS"=>"42-46",_=>"hook"
            });
        }
    }

    [Fact]
    public void ReadEveryPrintedCommandWithoutRunningIt()
    {
        var known=new HashSet<string>();
        int count=0;
        foreach (string file in Pages())
        {
            string text=File.ReadAllText(file);
            Assert.DoesNotMatch(Retired,text);
            foreach (string line in Instructions(text))
            {
                if (line=="gia listen") continue;
                count++;
                if (!known.Add(line)) continue;
                try { Parse(line); }
                catch (Failure e) { throw new Exception(file+" has "+line+" • "+e.Message,e); }
            }
        }
        Assert.True(count>300);
        Assert.True(known.Count>200);
    }

    [Fact]
    public void APrintedCommandWithABadFlagFailsAsItDoesInTheTerminal()
    {
        var lines=Instructions("Try `gia prompt keep N`.\n```sh\n./gia verify N --mistake\n```\n").ToArray();
        Assert.Equal(["gia prompt keep 26","./gia verify 26 --mistake"],lines);
        Parse(lines[0]);
        Assert.Equal(2,Assert.Throws<Failure>(()=>Parse(lines[1])).Code);
    }

    [Fact]
    public void DirectingChaptersStayAvailableByHeadingWithoutFilmExamples()
    {
        var ctx=new Context(Root,["help","directing","--no-films"]);
        string index=string.Join('\n',Catalog.LookUp(ctx,"directing",false));
        var chapters=Directory.GetFiles(Files.Inside(Root,"guides"),"Directing-*.md");
        Assert.NotEmpty(chapters);
        foreach (string file in chapters)
        {
            string name=Path.GetFileName(file);
            Assert.Contains("("+name+")",Read("guides/DIRECTING.md"));
            foreach (Match heading in Regex.Matches(Prose(file),@"(?m)^## (.+)$"))
            {
                string title=heading.Groups[1].Value.Trim();
                Assert.Contains(title,index);
                string[] answer=Catalog.LookUp(ctx,title,false);
                Assert.StartsWith(name+" ",answer[0]);
                Assert.Equal(answer,Catalog.LookUp(ctx,"DIRECTING.md#"+title,false));
            }
        }
    }

    [Fact]
    public void PrintedMessagesAndTimingStayInStepWithTheStudio()
    {
        var directing=Read("guides/Directing-Review.md");
        var code=string.Join("\n",Directory.EnumerateFiles(Files.Inside(Root,"app"),"*.cs",SearchOption.AllDirectories).Select(File.ReadAllText));
        foreach (string words in new[]{"no audible difference","inconclusive","cannot tell","identical samples","Listening unavailable","What the listener said"})
        {
            Assert.Contains(words,directing);
            Assert.Contains(words,code);
        }
        foreach (string path in new[]{"guides/FILMMAKING.md","guides/CONTRACT.md"})
        {
            string text=Read(path);
            Assert.Contains("50–60 seconds",text);
            Assert.Contains("1,500–1,800 frames",text);
        }
        Assert.InRange(new FileInfo(Files.Inside(Root,"guides/PLAN_NEXT.md")).Length,1,4096);
        Assert.InRange(new FileInfo(Files.Inside(Root,"guides/FILMMAKING.md")).Length,1,28000);
    }

    [Theory]
    [InlineData("write","guides/WRITING.md")]
    [InlineData("plan","guides/PLAN_NEXT.md")]
    [InlineData("produce","films/26/brief.md")]
    [InlineData("iterate","guides/CONTRACT.md")]
    [InlineData("release","guides/CONTRACT.md")]
    [InlineData("audit","guides/AUDITING.md")]
    public void FreshChatsStartFromTheRightPage(string job,string page)
    {
        string sha=new('a',64);
        var ctx=new Context(Root,["prompt",job]) { Episode=26 };
        string text=Prompt.Fill(ctx,job,"Let him wait.",sha,"Parts 26 to 28");
        Assert.DoesNotMatch(@"\{[A-Z]+\}",text);
        Assert.Contains(Files.Inside(Root,page),text);
        if (job!="produce") Assert.True(File.Exists(Files.Inside(Root,page)));
        if (job=="release") Assert.Contains(sha,text);
        if (job=="audit") Assert.Contains("Parts 26 to 28",text);
        if (job=="iterate")
        {
            Assert.Contains("Let him wait.",text);
            Parse(Regex.Match(text,@"gia status [\d]+ --resume --brief").Value);
        }
    }
}
