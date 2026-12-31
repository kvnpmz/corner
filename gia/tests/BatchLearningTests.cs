using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    public void History(int days=5,int start=0,int count=6,bool opposite=false,bool viral=false,bool againstRule=false)
    {
        var first=Now.AddDays(-60);
        int next=Posts.Count;
        for (int day=start;day<start+days;day++)
            for (int slot=0;slot<count;slot++)
            {
                int n=++next;
                Assert.InRange(n,1,56);
                bool quick=slot%2==0;
                var at=first.AddDays(day*2).AddMinutes(slot*10);
                var traits=Told();
                traits["hook_by"]=n%3==0 ? "picture" : "words";
                if (againstRule) traits["premise_clear_at"]=quick ? 20 : 5;
                Film(n,$"Film {n}",$"word{n:D3} story",52+slot,at.AddHours(-8),quick ? 3 : 25,description:traits);
                int wobble=n*7%5-2;
                double early=viral ? n==1 ? 99 : 55+wobble : (quick!=opposite ? 70 : 45)+wobble;
                Post(n,at,$"word{n:D3} video",52+slot,stayed:early,viewed:(againstRule ? quick ? 80 : 50 : 60)+wobble,
                    views:viral && n==1 ? 200000 : 1000+n);
            }
        Capture(first.AddDays((start+days)*2+4));
        Capture(Now);
    }
}

public sealed class BatchLearningTests
{
    const string Early="Let the word goon fall in the first 10 seconds";

    [Fact]
    public void SteadyAdvantageBecomesAdviceAndLearningTwiceIsStable()
    {
        using var w=new BatchWorld(false);
        w.History();
        var (_,first,_,before)=w.Study();
        var entry=first.O("questions").O("early-goon");
        Assert.Equal("fair",entry.S("strength"));
        Assert.Equal("yes",entry.S("side"));
        Assert.Contains(Early,before);
        Assert.Equal(Enumerable.Range(1,30).Where(n=>n%2==1),entry.A("platforms")[0].Obj().A("yes").Select(Data.Int));
        var (_,next,_,after)=w.Study();
        Assert.Equal(before,after);
        Assert.True(JsonNode.DeepEquals(first["questions"],next["questions"]));
        Assert.Single(next.O("questions").O("early-goon").A("history"));
    }

    [Fact]
    public void NewResultsMayReverseEarlierAdviceWithoutErasingIt()
    {
        using var w=new BatchWorld(false);
        w.History(days:3,count:4);
        var before=w.Study().Page;
        w.History(days:3,start:3,count:4,opposite:true);
        var middle=w.Study(w.Place(w.Now.AddDays(1))).Found.O("questions").O("early-goon");
        w.History(days:5,start:6,count:6,opposite:true);
        w.Capture(w.Now.AddDays(2));
        var (_,found,_,after)=w.Study(w.Place(w.Now.AddDays(2)));
        var entry=found.O("questions").O("early-goon");
        Assert.DoesNotContain(middle.S("strength"),BatchPages.Confident);
        Assert.Equal(new string?[]{"yes",null,"no"},entry.A("history").Select(t=>t!["side"]?.Str()));
        Assert.Contains(Early,before);
        Assert.DoesNotContain(Early,after);
        Assert.Contains("Let the situation come first",after);
        Assert.Contains("Verdicts so far",File.ReadAllText(w.Store.PathAt(BatchPages.Learnings)));
    }

    [Fact]
    public void UsingTheSameExampleTwiceMakesRoomForOtherFilms()
    {
        using var w=new BatchWorld(false);
        w.History();
        var before=w.Study().Page;
        int best=int.Parse(Regex.Match(before,@"## Repeat.*?\((\d+)\)",RegexOptions.Singleline).Groups[1].Value);
        foreach (int n in new[]{31,32}) w.Records.Plan(n,Data.Object(new {lane="proven",builds_on=new[]{best},direction="Somewhere new."}));
        var after=w.Study().Page;
        var repeat=after[after.IndexOf("## Repeat",StringComparison.Ordinal)..after.IndexOf("## Vary",StringComparison.Ordinal)];
        Assert.Matches($@"Left out this time.*\({best}\)",repeat);
        Assert.DoesNotContain($"({best}). ",repeat);
    }

    [Fact]
    public void NeitherASinglePopularFilmNorASmallSampleCanSetARule()
    {
        using var tiny=new BatchWorld(false);
        tiny.History(days:1,count:2);
        var (_,found,_,page)=tiny.Study();
        Assert.Equal("too little data",found.O("questions").O("early-goon").S("strength"));
        Assert.Contains("Nothing is certain enough yet",page);
        using var viral=new BatchWorld(false);
        viral.History(viral:true);
        Assert.DoesNotContain(viral.Study().Found.O("questions").O("early-goon").S("strength"),BatchPages.Confident);
    }

    [Fact]
    public void ConflictsWithTheOwnersRulesStayOutOfAllWriterAdvice()
    {
        using var w=new BatchWorld(false);
        w.History(againstRule:true);
        string rules=w.Text("guides/WRITING.md");
        var (_,found,_,page)=w.Study();
        var entry=found.O("questions").O("clear-early");
        Assert.Equal("no",entry.S("side"));
        Assert.Contains(BatchPages.ForTheOwner(found),pair=>pair.Key=="clear-early");
        Assert.DoesNotContain(entry.S("if_no"),page);
        Assert.Contains("only you change that",File.ReadAllText(w.Store.PathAt(BatchPages.Learnings)));
        Assert.Equal(rules,w.Text("guides/WRITING.md"));
    }

    [Fact]
    public void CountOnlyTestsTheFilmActuallyDelivered()
    {
        using var w=new BatchWorld(false);
        w.History();
        void PlanTest(int n) => w.Records.Plan(n,Data.Object(new {lane="proven",test=new {question="early-goon",side="yes"}}));
        PlanTest(25);
        PlanTest(26);
        var entry=w.Study().Found.O("questions").O("early-goon");
        var tests=entry.A("tests").Select(Data.Obj).ToDictionary(t=>t.I("part"),t=>t.B("delivered"));
        Assert.True(tests[25]);
        Assert.False(tests[26]);
        Assert.Equal("fair",entry.S("strength"));
        PlanTest(27);
        PlanTest(29);
        Assert.Equal("strong",w.Study().Found.O("questions").O("early-goon").S("strength"));
    }

    [Fact]
    public void NewQuestionsRequireKnownFieldsAndUseTheSameJudgmentAsBuiltInOnes()
    {
        using var w=new BatchWorld(false);
        w.History();
        string[] Args(string yes) => ["question","short-words","--ask","Do short scripts hold people?",
            "--yes",yes,"--no","words > 12","--yes-is","short ones","--no-is","long ones","--measure","finish",
            "--if-yes","Shorten it","--if-no","Keep the lines","--try-yes","Use twelve words","--try-no","Use more than twelve"];
        var bad=w.Run(Args("wordiness <= 12"));
        Assert.Equal(1,bad.Code);
        Assert.Contains("does not name anything",bad.Stdout);
        Assert.False(File.Exists(w.Store.PathAt(BatchLearn.Extra)));
        string[] good=Args("words <= 12");
        Assert.Contains("Added short-words",w.Ok(good));
        Assert.Contains("already a question",w.Run(good).Stdout);
        var found=w.Study().Found;
        Assert.Equal("finish",found.O("questions").O("short-words").S("measure"));
        var output=w.Ok("ask","words <= 12","words > 12","--measure","finish");
        Assert.StartsWith("Too little data:",output);
        Assert.Contains("- Films: none against",output);
    }

    [Fact]
    public void TheHouseQuestionsAndVocabularyAgree()
    {
        using var w=new BatchWorld(false);
        var questions=new BatchLearn(w.Store).Questions();
        Assert.Equal(16,questions.Count);
        Assert.Equal(100,w.Store.Knobs.O("mix").Sum(k=>k.Value.Int()));
        Assert.All(w.Store.Words.Keys(),name=>Assert.True(BatchPages.Fields.ContainsKey(name)));
        foreach (var (name,q) in questions)
            foreach (string side in new[]{"yes","no"})
                foreach (string piece in q.Obj().S(side).Split(" and "))
                {
                    var m=Regex.Match(piece,@"^([a-z_0-9]+)\s*(<=|>=|!=|<|>|=)\s*(.+?)\s*$");
                    Assert.True(m.Success,name);
                    if (w.Store.Words[m.Groups[1].Value] is JsonObject field)
                        foreach (string value in m.Groups[3].Value.Split(',',StringSplitOptions.TrimEntries))
                            Assert.True(field.O("values").ContainsKey(value),name);
                }
    }

    [Fact]
    public void TheDailyAndFullPagesStayShortWithLongAndVariedHistory()
    {
        using var w=new BatchWorld(false);
        w.History(days:9);
        var vocabulary=w.Store.Words.Select(k=>(Field:k.Key,Values:k.Value.Obj().O("values").Keys().ToArray())).ToArray();
        foreach (var (n,entry) in w.Records.Everything())
        {
            for (int i=0;i<vocabulary.Length;i++)
            {
                var (field,values)=vocabulary[i];
                entry.O("described")[field]=values[(n*7+i)%values.Length];
            }
            entry.O("described")["premise"]="A long story about "+string.Concat(Enumerable.Repeat("many things ",16));
            w.Records.Save(entry);
        }
        var (_,found,saved,page)=w.Study();
        static int Words(string s) => s.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Length;
        Assert.Equal(54,found.A("films").Count);
        Assert.True(Words(page)<=BatchPages.BriefWords);
        Assert.True(Words(new BatchPages(w.Store).Report(found,saved))<4500);
        Assert.Contains("## Worth testing next",page);
    }
}
