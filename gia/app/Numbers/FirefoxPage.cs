using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Evaluate studio expressions only on the expected signed-in dashboard.
public sealed partial class FirefoxPage
{
    readonly NumbersStore store;
    readonly INumbersDesktop desktop;
    readonly IFirefoxSession browser;
    readonly string host;
    const string MissingData="Expected dashboard data missing";

    FirefoxPage(NumbersStore store,IFirefoxSession browser,string host)
    {
        this.store=store;
        desktop=store.Desktop;
        this.browser=browser;
        this.host=host;
    }

    public static T Visit<T>(NumbersStore store,string address,Func<FirefoxPage,T> collect)
    {
        if (!Uri.TryCreate(address,UriKind.Absolute,out var url) || url.Scheme!="https" || !url.IsDefaultPort || url.UserInfo!="" ||
            url.Host is not ("studio.youtube.com" or "www.instagram.com" or "www.tiktok.com"))
            throw new CaptureProblem("Unknown dashboard");
        string profile=store.Routing("firefox_profile");
        foreach (string cmd in new[]{"firefox","geckodriver"})
            if (!store.Desktop.Available(cmd)) throw new CaptureProblem("Missing "+cmd);
        using var browser=store.Desktop.Launch(profile);
        var page=new FirefoxPage(store,browser,url.Host);
        browser.Navigate(url.AbsoluteUri);
        page.Pause(2.5);
        page.Read("true");
        return collect(page);
    }

    public void Pause(double seconds) => desktop.Pause(seconds);
    public double Seconds => desktop.Seconds;
    public void Click(int x,int y)
    {
        Pause(.55);
        Read("true");
        browser.Click(x,y);
        Pause(1);
    }

    public static string Quote(object value) => JsonSerializer.Serialize(value,Files.Json);
    public static bool Truth(JsonNode? value) => value?.GetValueKind() switch
    {
        null or JsonValueKind.False or JsonValueKind.Null=>false,
        JsonValueKind.Number=>value.Num()!=0, JsonValueKind.String=>value.Str()!="",
        JsonValueKind.Array=>value.Arr().Count>0, JsonValueKind.Object=>value.Obj().Count>0,_=>true
    };

    public JsonNode? Read(string expression)
    {
        desktop.Cancel.ThrowIfCancellationRequested();
        string script=$$$"""
            return (()=>{
            if(location.hostname==='accounts.google.com'||/login\/|\/challenge\/|captcha|sign in - google|\/checkpoint\/|log in to/i.test(location.href+' '+document.title))
                return {error:'signin'};
            if(location.origin!=={{{Quote("https://"+host)}}})return {error:'origin'};
            if(document.querySelector('input[type=password],iframe[src*="captcha"]')
            ||/verify (you are|your identity)|complete the puzzle|security check required/i.test((document.body?.innerText||'').slice(0,500)))
                return {error:'signin'};
            try{return {data:({{{expression}}})}}catch(e){return {error:e.name||'error'}}
            })()
            """;
        var reply=browser.Execute(script);
        if (reply.S("error")=="signin")
            throw new DashboardSignIn("Sign in or complete verification in your normal Firefox window and retry.");
        if (reply.ContainsKey("error") || !reply.ContainsKey("data"))
        {
            string error=reply.S("error");
            string reason=Regex.IsMatch(error,@"\A[A-Za-z]{1,32}\z") ? error : "missing value";
            throw new CaptureProblem("Could not read dashboard ("+reason+")");
        }
        return reply["data"];
    }

    public void Go(string path)
    {
        if (!path.StartsWith('/') || path.StartsWith("//",StringComparison.Ordinal) || path.Contains('\\') || path.Any(char.IsControl))
            throw new CaptureProblem("Expected dashboard path");
        browser.Navigate("https://"+host+path);
        Pause(2.3);
        Read("true");
        Pause(.7);
    }

    public JsonNode Wait(string expression,double timeout=24,string message=MissingData)
    {
        double deadline=desktop.Seconds+timeout;
        while (true)
        {
            var value=Read(expression);
            if (Truth(value)) return value!;
            if (desktop.Seconds>=deadline) throw new CaptureProblem(message);
            Pause(1);
        }
    }
}
