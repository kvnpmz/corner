using System.Security.Cryptography;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Send only studio-authored expressions to the console opened for this verified dashboard.
public sealed partial class FirefoxPage
{
    readonly NumbersStore store;
    readonly INumbersDesktop desktop;
    readonly string main,dev,host;
    const string LostFocus="Firefox lost focus. Keep the new Firefox window in front and retry.";
    const string MissingData="Expected dashboard data missing";
    static readonly string[] Programs=["firefox","argenctl","wtype","wl-paste","wl-copy","wlrctl"];

    FirefoxPage(NumbersStore store,string main,string dev,string host)
    {
        this.store=store;
        desktop=store.Desktop;
        this.main=main;
        this.dev=dev;
        this.host=host;
    }

    static Dictionary<string,JsonObject> Windows(INumbersDesktop desktop) =>
        JsonNode.Parse(desktop.Run("argenctl",["window","list","--json"])).Arr().Select(Data.Obj)
            .ToDictionary(w=>NumbersCsv.Field(w["id"]));
    static string? Current(INumbersDesktop desktop) => Windows(desktop).FirstOrDefault(entry=>entry.Value.B("focused")).Key;

    static string Check(INumbersDesktop desktop,string id,string? host=null)
    {
        var windows=Windows(desktop);
        if (!windows.TryGetValue(id,out var current) || current.S("app_id")!="firefox" || !current.B("focused"))
            throw new CaptureProblem(LostFocus);
        string title=current.S("title");
        if (host!=null && (!title.StartsWith("Developer Tools",StringComparison.Ordinal) ||
            !title.Contains(" — https://"+host+"/",StringComparison.Ordinal)))
            throw new CaptureProblem("Expected the separate Firefox console on "+host);
        return title;
    }

    static string Focus(INumbersDesktop desktop,string id,string? host=null)
    {
        if (Current(desktop)!=id)
        {
            desktop.Run("argenctl",["window","focus",id]);
            desktop.Pause(.32);
        }
        return Check(desktop,id,host);
    }

    static string NewWindow(INumbersDesktop desktop,Dictionary<string,JsonObject> before,bool dev)
    {
        double deadline=desktop.Seconds+16;
        while (true)
        {
            string[] matches=[..Windows(desktop).Where(e=>!before.ContainsKey(e.Key) && e.Value.S("app_id")=="firefox" &&
                e.Value.S("title").StartsWith("Developer Tools",StringComparison.Ordinal)==dev).Select(e=>e.Key)];
            if (matches.Length==1) return matches[0];
            if (desktop.Seconds>=deadline) throw new CaptureProblem("Expected a single new Firefox window");
            desktop.Pause(.45);
        }
    }

    public static T Visit<T>(NumbersStore store,string address,Func<FirefoxPage,T> collect)
    {
        if (!Uri.TryCreate(address,UriKind.Absolute,out var url) || url.Scheme!="https" || !url.IsDefaultPort || url.UserInfo!="" ||
            url.Host is not ("studio.youtube.com" or "www.instagram.com" or "www.tiktok.com"))
            throw new CaptureProblem("Unknown dashboard");
        string profile=store.Routing("firefox_profile");
        var desktop=store.Desktop;
        foreach (string cmd in Programs)
            if (!desktop.Available(cmd)) throw new CaptureProblem("Missing "+cmd);
        var before=Windows(desktop);
        string? original=Current(desktop);
        desktop.Launch(profile,address);
        string main=NewWindow(desktop,before,false);
        desktop.Pause(3);
        string title=Focus(desktop,main);
        if (Regex.IsMatch(title,"sign in|log in|captcha|challenge|verify",RegexOptions.IgnoreCase | RegexOptions.CultureInvariant))
            throw new DashboardSignIn("Sign in or complete verification in the new Firefox window.");
        var prior=Windows(desktop);
        Check(desktop,main);
        desktop.Run("wtype",["-M","ctrl","-M","shift","-k","k","-m","shift","-m","ctrl"]);
        string dev=NewWindow(desktop,prior,true);
        desktop.Pause(.9);
        var page=new FirefoxPage(store,main,dev,url.Host);
        T result=collect(page);
        if (page.OwnFocus() && Windows(desktop).ContainsKey(main) && Windows(desktop).GetValueOrDefault(dev)?
            .S("title").Contains(" — https://"+url.Host+"/",StringComparison.Ordinal)==true)
        {
            Focus(desktop,main);
            Check(desktop,main);
            desktop.Run("wtype",["-M","ctrl","-k","w","-m","ctrl"]);
            desktop.Pause(.4);
            if (original!=null && Windows(desktop).ContainsKey(original)) desktop.Run("argenctl",["window","focus",original]);
        }
        return result;
    }

    bool OwnFocus() => Current(desktop) is string id && (id==main || id==dev);
    public void Front(double seconds=0)
    {
        if (!OwnFocus()) throw new CaptureProblem(LostFocus);
        Focus(desktop,main);
        if (seconds!=0) desktop.Pause(seconds);
    }
    public void Pause(double seconds) => desktop.Pause(seconds);
    public double Seconds => desktop.Seconds;
    public void Click(int x,int y)
    {
        Front(.55);
        desktop.Run("wlrctl",["pointer","move","-3800","-2400"]);
        Pause(.1);
        Check(desktop,main);
        desktop.Run("wlrctl",["pointer","move",x.ToString(),y.ToString()]);
        Pause(.15);
        Check(desktop,main);
        desktop.Run("wlrctl",["pointer","click","left"]);
        Pause(1);
    }

    static string Paste(INumbersDesktop desktop) => desktop.Run("wl-paste",["-n","-t","text/plain"]);
    public static string Quote(object value) => JsonSerializer.Serialize(value,Files.Json);
    public static bool Truth(JsonNode? value) => value?.GetValueKind() switch
    {
        null or JsonValueKind.False or JsonValueKind.Null=>false,
        JsonValueKind.Number=>value.Num()!=0, JsonValueKind.String=>value.Str()!="",
        JsonValueKind.Array=>value.Arr().Count>0, JsonValueKind.Object=>value.Obj().Count>0,_=>true
    };

    /// Verify the console and clipboard before sending Return, then accept only this request's marked reply.
    public JsonNode? Read(string expression)
    {
        if (!OwnFocus()) throw new CaptureProblem("Firefox lost focus. Retry when the desktop is free.");
        string title=Focus(desktop,dev,host);
        if (Regex.IsMatch(title,"login/|/challenge/|captcha|sign in - google|/checkpoint/|log in to",RegexOptions.IgnoreCase | RegexOptions.CultureInvariant))
            throw new DashboardSignIn("Complete verification in Firefox and retry.");
        string mark="reel"+Convert.ToHexStringLower(RandomNumberGenerator.GetBytes(8))+":";
        string code=$$$"""
            copy('{{{mark}}}'+encodeURIComponent(JSON.stringify((()=>{
            if(location.origin!=={{{Quote("https://"+host)}}})return {error:'origin'};
            if(document.querySelector('input[type=password],iframe[src*="captcha"]')
            ||/verify (you are|your identity)|complete the puzzle|security check required/i.test(document.body.innerText.slice(0,500)))
            return {error:'signin'};
            try{return {data:({{{expression}}})}}catch(e){return {error:e.name}}
            })())))
            """;
        string line=string.Join(' ',code.ReplaceLineEndings("\n").Split('\n').Select(s=>s.Trim()));
        Check(desktop,dev,host);
        desktop.Run("wl-copy",["--sensitive","-t","text/plain"],line);
        Check(desktop,dev,host);
        desktop.Run("wtype",["-M","ctrl","-k","l","-s","120","-k","a","-k","v","-m","ctrl","-s","220"]);
        Check(desktop,dev,host);
        if (Paste(desktop)!=line) throw new CaptureProblem("Clipboard changed during collection. Retry when the desktop is free.");
        Check(desktop,dev,host);
        desktop.Run("wtype",["-k","Return"]);
        Pause(.28);
        double deadline=desktop.Seconds+6;
        while (true)
        {
            string answer;
            try { answer=Paste(desktop); }
            catch (CaptureProblem) { answer=""; }
            if (answer.StartsWith(mark,StringComparison.Ordinal))
            {
                var reply=JsonNode.Parse(Uri.UnescapeDataString(answer[mark.Length..])).Obj();
                if (Paste(desktop).StartsWith(mark,StringComparison.Ordinal)) desktop.Run("wl-copy",["--clear"]);
                string error=reply.S("error","missing value");
                if (error=="signin") throw new DashboardSignIn("Sign-in or verification required in Firefox.");
                if (!reply.ContainsKey("data"))
                {
                    string reason=Regex.IsMatch(error,@"\A[A-Za-z]{1,32}\z") ? error : "missing value";
                    throw new CaptureProblem("Could not read dashboard ("+reason+")");
                }
                return reply["data"];
            }
            if (desktop.Seconds>=deadline) throw new CaptureProblem("No Firefox console response. Check the dashboard and console.");
            Pause(.45);
        }
    }

    public void Go(string path)
    {
        if (!path.StartsWith('/') || path.StartsWith("//",StringComparison.Ordinal) || path.Contains('\\') || path.Any(char.IsControl))
            throw new CaptureProblem("Expected dashboard path");
        Read("(setTimeout(()=>location.assign("+Quote(path)+"),300),true)");
        Pause(2.3);
        Front(.9);
    }

    public JsonNode Wait(string expression,double timeout=24,string message=MissingData)
    {
        double deadline=desktop.Seconds+timeout;
        while (true)
        {
            var value=Read(expression);
            if (Truth(value)) return value!;
            Front();
            if (desktop.Seconds>=deadline) throw new CaptureProblem(message);
            Pause(1);
        }
    }
}
