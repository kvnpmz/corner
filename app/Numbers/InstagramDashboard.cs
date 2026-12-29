using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.FirefoxPage;
using static Gia.NumbersStore;

namespace Gia;

public sealed partial class InstagramPlatform
{
    const string Account="""
        (()=>{
        const m=document.querySelector("main"), e=m?.querySelector("img");
        let f=e?.[Object.keys(e||{}).find(k=>k.startsWith("__reactFiber"))];
        for(let i=0;i<50&&f;f=f.return,i++){
            for(const q of [f,f.alternate]){
                const p=q?.memoizedProps;
                if(!p?.currentPeriodStart || ![30,90].includes(Number(p.timeframe))
                   || !m.innerText.includes("Last "+p.timeframe+" days"))continue;
                for(let h=q.memoizedState;h;h=h.next){
                    const d=h.memoizedState?.snapshot?.data?.user?.business_manager;
                    if(d?.top_views_media && m.innerText.includes("External link taps")
                       && m.innerText.includes("Accounts engaged"))return [p.currentPeriodStart,p.currentPeriodEnd,
                        Number(p.timeframe),m.innerText.slice(0,1300)];
                }
            }
        }
        return false;
        })()
        """;
    const string NoDateOption="Instagram date option not visible";
    const string ReelLinks="document.querySelectorAll('main a[href*=\"/reel/\"]').length>0";

    static string GridText(IEnumerable<JsonArray> rows) =>
        "["+string.Join(", ",rows.Select(row=>"["+string.Join(", ",row.Select(v=>v?.ToJsonString(Files.Json) ?? "null"))+"]"))+"]";

    static JsonArray[] ReadGrid(FirefoxPage page,NumbersStore store,string folder,string name,JsonObject request)
    {
        string mode=request.S("mode");
        if (!page.Script("instagram",request)) throw new CaptureProblem("Unexpected Instagram page for "+mode);
        var rows=page.Grid();
        if (mode=="metrics")
        {
            bool Finished() => page.Read("window.__reelRead.more")?.GetValueKind()==System.Text.Json.JsonValueKind.False;
            for (int n=0;n<3 && !Finished();n++)
            {
                request["resume"]=true;
                if (!page.Script("instagram",request)) throw new CaptureProblem("Instagram changed screens while loading "+name);
                rows=page.Grid();
            }
            if (!Finished() && request.S("metric")!="saves") throw new CaptureProblem("Instagram still has pages for "+name);
        }
        var grid=rows.Select(Data.Arr).ToArray();
        store.Write(store.At(folder,name+".json"),GridText(grid));
        return grid;
    }

    static JsonObject Profile(FirefoxPage page,NumbersStore store,string folder)
    {
        string header=page.Wait("document.querySelector('main')?.innerText.includes('Edit profile') && "+
            "document.querySelector('main')?.innerText.slice(0,260) || false",
            message:"Open @realkevbase's own Instagram profile in Firefox").Str();
        if (!Regex.IsMatch(header,@"\brealkevbase\b") || page.Read("location.pathname").Str()!=ProfilePath)
            throw new CaptureProblem("Unexpected Instagram account");
        long? Count(string label)
        {
            var number=Regex.Match(header,@"(?:^|\n)([\d,]+) "+label);
            return number.Success ? long.Parse(number.Groups[1].Value.Replace(",",""),CultureInfo.InvariantCulture) : null;
        }
        var info=Data.Object(new {total_followers=Count("followers"),profile_post_count=Count("posts"),following=Count("following")});
        store.Table(folder,"profile.csv",[Data.Object(new {account="@"+Handle,observed_chicago=store.Stamp}).Merge(info)]);
        return info;
    }

    static void Select(FirefoxPage page,string label,string target)
    {
        if (label is not ("All" or "Views" or "Plays" or "Shares" or "Saves" or "Accounts engaged" or "Highest") ||
            target is not ("Reels" or "Shares" or "Saves" or "Lowest")) throw new CaptureProblem("Unknown Instagram control");
        page.Wait($$"""
            (()=>{if(location.pathname!=='/accounts/insights/content/')return false;
            const e=[...document.querySelectorAll('main [role=button]')].find(e=>e.innerText==={{Quote(label)}});
            if(!e)return false;
            e.click();
            setTimeout(()=>[...document.querySelectorAll('[role=dialog] *')].findLast(e=>e.innerText==={{Quote(target)}})?.click(),600);
            return true})()
            """,8,"Missing Instagram control "+label);
        page.Front(3);
        page.Wait("[...document.querySelectorAll('main [role=button]')].some(e=>e.innerText==="+Quote(target)+")",
            message:"Instagram selector did not change to "+target);
    }

    static void DateControl(FirefoxPage page,string label)
    {
        if (label is not ("Last 7 days" or "Last 14 days" or "Last 30 days" or "Last 90 days"))
            throw new CaptureProblem("Unknown Instagram date option");
        var rect=page.Wait($$"""
            (()=>{if(!location.pathname.startsWith('/accounts/insights/'))return false;
            const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText==={{Quote(label)}} && e.offsetWidth);
            if(!e)return false;
            const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);
            if(!t||(!e.contains(t)&&!t.contains(e)))return false;
            return [Math.round((window.mozInnerScreenX+x)*devicePixelRatio),
              Math.round((window.mozInnerScreenY+y)*devicePixelRatio)]})()
            """,8,NoDateOption).Arr();
        page.Click(rect[0].Int(),rect[1].Int());
    }

    static void SetPeriod(FirefoxPage page)
    {
        string label=page.Wait(@"document.querySelector('main')?.innerText.match(/Last (?:7|14|30|90) days/)?.[0] || false").Str();
        if (label=="Last 90 days") return;
        DateControl(page,label);
        DateControl(page,"Last 90 days");
        page.Pause(4);
    }

    static long ReadAccount(FirefoxPage page,NumbersStore store,string folder,JsonObject info)
    {
        page.Go("/accounts/insights/");
        var fallback=page.Wait(Account,38,"No loaded Instagram account panel").Arr();
        if (fallback[2].Int()!=90)
        {
            try
            {
                SetPeriod(page);
                for (int i=0;i<6;i++)
                {
                    page.Front(4);
                    var data=page.Read(Account);
                    if (Truth(data) && data.Arr()[2].Int()==90) return SaveAccount(store,folder,info,data.Arr());
                }
            }
            catch (CaptureProblem error) when (error is not DashboardSignIn && error.Message==NoDateOption) {}
        }
        return SaveAccount(store,folder,info,fallback);
    }

    static void ReadMetrics(FirefoxPage page,NumbersStore store,string folder)
    {
        page.Go("/accounts/insights/content/");
        SetPeriod(page);
        if (Truth(page.Read(@"document.querySelector('main').innerText.split('\n').includes('All')"))) Select(page,"All","Reels");
        foreach (string metric in new[]{"Shares","Saves"})
        {
            page.Read("(scrollTo(0,0),true)");
            page.Front(1);
            string active=page.Wait(@"document.querySelector('main')?.innerText.match(/\n(Views|Shares|Saves|Plays|Accounts engaged)\n/)?.[1]||false").Str();
            if (metric!=active) Select(page,active,metric);
            page.Pause(3);
            if (metric=="Shares")
            {
                ReadGrid(page,store,folder,"shares",Data.Object(new {mode="metrics",metric="shares"}));
                continue;
            }
            try
            {
                var high=ReadGrid(page,store,folder,"saves",Data.Object(new {mode="metrics",metric="saves"}));
                if (Truth(page.Read("window.__reelRead.more")))
                {
                    page.Read("(scrollTo(0,0),true)");
                    page.Front(1);
                    Select(page,"Highest","Lowest");
                    var low=ReadGrid(page,store,folder,"saves_lowest",Data.Object(new {mode="metrics",metric="saves",sort="lowest"}));
                    Dictionary<string,JsonArray> combined=[];
                    foreach (var entry in high.Concat(low))
                        if (entry[1]!=null) combined[entry[0].Str()]=entry;
                    store.Write(store.At(folder,"saves.json"),GridText(combined.Values));
                }
            }
            catch (CaptureProblem error) when (error is not DashboardSignIn && error.Message is
                "No readable posts in the dashboard grid" or "Missing Instagram control Highest" or "Instagram selector did not change to Lowest") {}
        }
    }

    public string Collect(NumbersStore store,string folder,DateOnly day) => Visit(store,Home+ProfilePath,page=>
    {
        var info=Profile(page,store,folder);
        long start=ReadAccount(page,store,folder,info);
        page.Go(ProfilePath);
        page.Wait(ReelLinks);
        var posts=ReadGrid(page,store,folder,"grid",Data.Object(new {mode="profile",cutoff=start}));
        if (!posts.Any(r=>Epoch(r[2])<start)) throw new CaptureProblem("Instagram grid stopped before the date boundary");
        page.Go(ProfilePath+"reels/");
        page.Wait(ReelLinks);
        var recent=posts.Where(r=>Epoch(r[2])>=start).Select(r=>r[0].Str()).ToArray();
        int expected=recent.Length+5;
        var plays=ReadGrid(page,store,folder,"plays",Data.Object(new {mode="reels",expected}));
        for (int i=0;i<2 && recent.Except(plays.Select(r=>r[0].Str())).Any();i++)
            plays=ReadGrid(page,store,folder,"plays",Data.Object(new {mode="reels",expected,resume=true}));
        Assemble(store,folder);
        ReadMetrics(page,store,folder);
        var missing=Assemble(store,folder);
        if (missing["views"]+missing["shares"]+missing["incomplete"]>0)
            throw new CaptureProblem("Incomplete Instagram data {"+string.Join(", ",missing.Select(entry=>$"'{entry.Key}': {entry.Value}"))+"}");
        return Coverage(folder,missing);
    });
}
