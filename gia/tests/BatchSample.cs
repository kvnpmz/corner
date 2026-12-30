using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    static readonly string[] Sites=["youtube","tiktok","instagram"];
    public readonly SortedDictionary<int,Publication> Posts=[];
    public sealed record Publication(DateTimeOffset At,string Caption,double Seconds,string[] Sites,JsonObject Numbers,
        string? Youtube=null,string? Tiktok=null,string? Instagram=null)
    {
        public string Title(string site) => (site switch { "youtube"=>Youtube,"tiktok"=>Tiktok,_=>Instagram }) ?? Caption;
    }

    public static JsonObject Told(string family="called out",string place="agency") => Data.Object(new
    {
        premise="Two men argue about something small.",caption="Men argue",opening_picture="Two men in an office.",
        at_stake="Nothing much.",conflict="One wants it, one does not.",setting="An office.",escalation="a, b, c",
        family,hook="accusation",hook_by="words",stakes="everyday",time_pressure="none",place,
        goon_role="mentioned",ending="rhyme",last_laugh="Marv",silent_story="some",music="none",premise_clear_at=6,
        turns=new[]{5,20},twists=Array.Empty<string>(),recurring=Array.Empty<string>(),rhyme="I came, I saw, I goon by law."
    });

    public void Film(int n,string title="",string story="",double seconds=55,DateTimeOffset? finished=null,
        double goon=8,bool described=true,string mix="",JsonObject? description=null)
    {
        var date=finished ?? Now.AddDays(-20);
        var path=$"history/films/part{n}";
        Set(path+".mp4","movie "+n);
        File.SetLastWriteTimeUtc(At(path+".mp4"),date.UtcDateTime);
        int frames=(int)Math.Round(seconds*30);
        string home=$"archive/part{n}";
        static object Line(string speaker,string text,double a,double b) => new {speaker,text,start=Math.Round(a*30),end=Math.Round(b*30)};
        Files.Save(At(home,"performance.json"),new[]
        {
            Line("G","Why are you late?",.5,2),Line("M","I was gooning.",goon,goon+1),
            Line("M","I came, I saw, I goon by law.",seconds-4,seconds-1)
        });
        Files.Save(At(home,"shots.json"),new {frames,shots=new[]{new {start=0,end=frames/2,set="office"},new {start=frames/2,end=frames,set="street"}}});
        Set(home+"/mix.py",mix);
        Set(path+".md",$"# Studio Sample • Part {n} • {(title=="" ? $"Film {n}" : title)}\n\nStory • {story}");
        Files.Save(At(path+".checks.json"),new {approval=new {approved_sha256=n.ToString("x64")},render=new {frames},
            verified=new {at=BatchStore.Iso(date)}});
        if (!described) return;
        Records.Refresh([n]);
        Records.Describe(n,description ?? Told(),"test");
    }

    public void Post(int n,DateTimeOffset at,string caption,double seconds=55,string[]? sites=null,
        int views=1000,double stayed=55,double viewed=60,double completion=20,double watch=30,int follows=2,
        int likes=20,int shares=2,int saves=2,string? youtube=null,string? tiktok=null,string? instagram=null) =>
        Posts[n]=new(at,caption,seconds,sites ?? Sites,Data.Object(new {views,stayed,viewed,completion,watch,follows,likes,shares,saves}),
            youtube,tiktok,instagram);

    public (BatchData Data,JsonObject Found,Dictionary<int,JsonObject> Saved,string Page) Study(BatchStore? place=null)
    {
        place??=Store;
        new BatchRecords(place).Refresh();
        var data=BatchResults.Load(place);
        var (found,saved)=new BatchLearn(place).Update(data);
        string page=new BatchPages(place).Publish(found,saved,new BatchFresh(place).State(data.Captures).S("text"));
        return (data,found,saved,page);
    }

    public string Capture(DateTimeOffset at,string? trouble=null,string[]? sites=null,Dictionary<int,JsonObject>? replacements=null)
    {
        string directory=At("realkevbase_analytics",$"snapshots/{at:yyyy-MM-dd}/{at:HHmmss}");
        var end=at.AddDays(-1).ToString("yyyy-MM-dd");
        string when=BatchStore.Iso(at);
        JsonObject status=[];
        foreach (string site in sites ?? Sites)
        {
            status[site]=Data.Object(new {status=site==trouble ? "failed" : "ok",reported_through=end,profile_observed=when,verified=when});
            if (site==trouble) status[site]!["reason"]="the page did not load";
            string folder=Files.Inside(directory,site);
            var seen=Posts.Where(k=>k.Value.At<=at && k.Value.Sites.Contains(site)).Select(k=>
            {
                JsonObject fields=(JsonObject)k.Value.Numbers.DeepClone();
                if (replacements?.GetValueOrDefault(k.Key) is JsonObject changes)
                    foreach (var (key,node) in changes) fields[key]=node?.DeepClone();
                string id=k.Key.ToString("D4");
                string url=site switch
                {
                    "youtube"=>"https://www.youtube.com/shorts/yt"+id,
                    "tiktok"=>"https://www.tiktok.com/@sample/video/77"+id,
                    _=>"https://www.instagram.com/reel/ig"+id+"/"
                };
                return (Url:url,Title:k.Value.Title(site),Date:k.Value.At.ToString("yyyy-MM-dd"),Stamp:BatchStore.Iso(k.Value.At),
                    Seconds:(int)k.Value.Seconds,F:fields);
            }).ToArray();
            void Table(string name,string header,params string[] rows) =>
                Files.Write(Files.Inside(folder,name+".csv"),header+"\n"+string.Concat(rows.Select(s=>s+"\n")));
            static string Join(params object[] parts) => string.Join(',',parts.Select(v=>"\""+Convert.ToString(v,CultureInfo.InvariantCulture)!.Replace("\"","\"\"")+"\""));
            if (site=="youtube")
            {
                Table("account","period,end_date,Views",Join("90d",end,1));
                Table("profile","subscribers,observed_chicago",Join(500,when));
                Table("posts_90d","url,date,title,views,duration",seen.Select(k=>
                    Join(k.Url,k.Date,k.Title,k.F.I("views"),$"{(k.Seconds+1)/60}:{(k.Seconds+1)%60:D2}")).ToArray());
                Table("recent_video_analytics","url,Duration,Views,Average percentage viewed (%),Stayed to watch (%),Subscribers gained,Likes,Shares",
                    seen.Select(k=>Join(k.Url,k.Seconds+1,k.F.I("views"),k.F.N("viewed"),k.F.N("stayed"),k.F.I("follows"),k.F.I("likes"),k.F.I("shares"))).ToArray());
            }
            else if (site=="tiktok")
            {
                Table("account_90d","end,video_views,followers_current",Join(end,1,100));
                Table("video_metrics_90d","url,date,caption,views,likes,shares,saves,duration_seconds,published_chicago",
                    seen.Select(k=>Join(k.Url,k.Date,k.Title,k.F.I("views"),k.F.I("likes"),k.F.I("shares"),k.F.I("saves"),k.Seconds,k.Stamp)).ToArray());
                Table("video_insights","url,video_views,watched_full_video_pct,average_watch_time_seconds,new_followers",
                    seen.Select(k=>Join(k.Url,k.F.I("views"),k.F.N("completion"),k.F.N("watch"),k.F.I("follows"))).ToArray());
            }
            else
            {
                Table("account_90d","views,total_followers,end_utc",Join(1,100,when));
                Table("reels_90d","url,date,caption,views,likes,shares,saves,published_chicago",
                    seen.Select(k=>Join(k.Url,k.Date,k.Title,k.F.I("views"),k.F.I("likes"),k.F.I("shares"),k.F.I("saves"),k.Stamp)).ToArray());
            }
        }
        Files.Save(Files.Inside(directory,"status.json"),status);
        return directory;
    }
}
