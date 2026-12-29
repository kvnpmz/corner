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

internal sealed class NumbersScreen(string downloads) : INumbersDesktop
{
    public DateTimeOffset Now { get; set; }=new(2027,1,5,11,0,0,TimeSpan.FromHours(-6));
    public double Seconds { get; private set; }
    public string Downloads => downloads;
    public string Current="terminal";
    public string Title="Studio";
    public string Host="";
    public string Held="";
    public string? Missing;
    public bool Open,ConsoleOpen,Swap,Clear,Close;
    public int Clicks,Returns,Starts,Checks;
    public Action<NumbersScreen>? BeforePaste;
    public Action<NumbersScreen>? AfterAnswer;
    public Func<string,JsonObject> Reply=_=>Data.Object(new {data=true});
    public CancellationToken Cancel { get; set; }

    public void Pause(double seconds) => Seconds+=seconds;
    public void Advance() => Now=Now.AddMinutes(1);
    public bool Available(string command)
    {
        Checks++;
        return command!=Missing;
    }
    public void Launch(string profile,string address)
    {
        if (profile!="Fixture") throw new InvalidOperationException();
        Starts++;
        Open=true;
        ConsoleOpen=false;
        Current="main";
        Host=new Uri(address).Host;
    }

    string Windows()
    {
        var list=new JsonArray();
        void Add(string id,string type,string title) => list.Add(Data.Object(new {id,app_id=type,title,focused=id==Current}));
        Add("terminal","fixture","Shell");
        if (Open) Add("main","firefox",Title);
        if (ConsoleOpen) Add("console","firefox","Developer Tools — https://"+Host+"/");
        return list.ToJsonString();
    }

    public string Run(string command,string[] args,string? input=null)
    {
        switch (command)
        {
            case "argenctl" when args[1]=="list": return Windows();
            case "argenctl" when args[1]=="focus": Current=args[2]; break;
            case "wtype" when args.Contains("shift"):
                ConsoleOpen=true;
                Current="console";
                break;
            case "wtype" when args.Contains("v"):
                BeforePaste?.Invoke(this);
                if (Swap) Held="someone else's clipboard";
                break;
            case "wtype" when args.Contains("Return"):
                Returns++;
                if (Current!="console" || !Held.StartsWith("copy('reel",StringComparison.Ordinal)) throw new InvalidOperationException();
                string marker=Held[6..Held.IndexOf('\'',6)];
                Held=marker+Uri.EscapeDataString(Reply(Held).ToJsonString(Files.Json));
                break;
            case "wtype" when args.Contains("w"):
                Open=ConsoleOpen=false;
                Close=true;
                break;
            case "wl-paste":
                var current=Held;
                if (current.StartsWith("reel",StringComparison.Ordinal)) AfterAnswer?.Invoke(this);
                return current;
            case "wl-copy" when args.Contains("--clear"):
                Held="";
                Clear=true;
                break;
            case "wl-copy" when args.Contains("--sensitive"): Held=input!; break;
            case "wlrctl" when args[1]=="move": break;
            case "wlrctl" when args[1]=="click": Clicks++; break;
            default: throw new InvalidOperationException("Unexpected simulated action");
        }
        return "";
    }
}
