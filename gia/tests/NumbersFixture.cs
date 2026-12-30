using System.IO.Compression;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class NumbersFixture : IVideoPlatform,IDisposable
{
    public string Project { get; }
    public NumbersStore Store { get; }
    public NumbersScreen Desktop { get; }
    public List<string> Calls { get; }=[];
    public Action<string>? OnRead;
    public string? FirstFailure;
    public int Views=10;
    public Context Context(params string[] args) => new(Program.Home,["numbers","--project",Project,..args]);

    public NumbersFixture()
    {
        Project=Files.Inside(Program.Home,".build","tmp","numbers-"+Path.GetRandomFileName());
        Directory.CreateDirectory(Project);
        Desktop=new NumbersScreen(Files.Inside(Project,"Downloads"));
        Store=new NumbersStore(Context(),Desktop);
    }

    public void Dispose() => Directory.Delete(Project,true);
    public string Folder(string name) => Store.Folder(Store.At(name));
    public void Configure() => Store.Write(Store.At("desktop.json"),
        Data.Object(new {firefox_profile="Fixture",youtube_channel="UC"+new string('x',22)}).ToJsonString());

    public Result Run(params string[] args) => NumbersCommand.Run(Context(args),Desktop,
        NumbersStore.Sites.ToDictionary(site=>site,_=>(IVideoPlatform)this));

    public static void Zip(string path,params (string Member,string Text)[] data)
    {
        using var zip=ZipFile.Open(path,ZipArchiveMode.Create);
        foreach (var (member,body) in data)
        {
            using var writer=new StreamWriter(zip.CreateEntry(member,CompressionLevel.NoCompression).Open(),new UTF8Encoding(true));
            writer.Write(body);
        }
    }

    public string? Collect(NumbersStore store,string folder,DateOnly day)
    {
        string site=Path.GetFileName(folder);
        Calls.Add(site);
        Assert.Equal("running",NumbersStore.State(Path.GetDirectoryName(folder)!).O(site).S("status"));
        OnRead?.Invoke(site);
        if (site==FirstFailure && Calls.Count(s=>s==site)==1) throw new CaptureProblem("No insights");
        var row=Data.Object(new {url="https://www."+site+".com/post/1",date="2027-01-03",caption="unique caption",views=Views});
        switch (site)
        {
            case "youtube":
                store.Table(folder,"profile.csv",[Data.Object(new {subscribers=8})]);
                store.Table(folder,"account.csv",[Data.Object(new {period="90d",Views=40,end_date="2027-01-04"})]);
                store.Table(folder,"posts_90d.csv",[row.Merge(Data.Object(new {duration="1:00"}))]);
                break;
            case "instagram":
                store.Table(folder,"account_30d.csv",[Data.Object(new {views=20,total_followers=6,end_utc="2027-01-05T17:00:00Z"})]);
                store.Table(folder,"reels_90d.csv",[row.Merge(Data.Object(new {shares=0}))]);
                break;
            case "tiktok":
                store.Table(folder,"account_90d.csv",[Data.Object(new {video_views=10,followers_current=2,end="2027-01-04"})]);
                store.Table(folder,"video_metrics_90d.csv",[row.Merge(Data.Object(new {likes=1,shares=0,saves=0,duration_seconds=60}))]);
                Zip(store.At(folder,"overview_90d.zip"),("Overview.csv","Date,Video Views\nJanuary 3,2\nJanuary 4,8\n"));
                break;
            default: throw new InvalidOperationException();
        }
        return null;
    }
}

internal sealed class NumbersScreen(string downloads) : INumbersDesktop,IFirefoxSession
{
    public DateTimeOffset Now { get; set; }=new(2027,1,5,11,0,0,TimeSpan.FromHours(-6));
    public double Seconds { get; private set; }
    public string Downloads => downloads;
    public string? Missing;
    public int Clicks,Reads,Starts,Checks,Closed;
    public List<string> Addresses { get; }=[];
    public Func<string,JsonObject> Reply=_=>Data.Object(new {data=true});
    public CancellationToken Cancel { get; set; }
    public void Pause(double seconds) => Seconds+=seconds;
    public void Advance() => Now=Now.AddMinutes(1);
    public bool Available(string command)
    {
        Assert.Contains(command,new[]{"firefox","geckodriver"});
        Checks++;
        return command!=Missing;
    }
    public IFirefoxSession Launch(string profile)
    {
        Assert.Equal("Fixture",profile);
        Starts++;
        return this;
    }
    public void Navigate(string address) => Addresses.Add(address);
    public JsonObject Execute(string script)
    {
        Assert.Contains("location.origin!==",script);
        Assert.DoesNotContain("clipboard",script);
        Assert.DoesNotContain("copy('reel",script);
        Reads++;
        return Reply(script);
    }
    public void Click(int x,int y)
    {
        Assert.Equal((12,34),(x,y));
        Clicks++;
    }
    public void Dispose() => Closed++;
}
