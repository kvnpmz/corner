using System.Diagnostics;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Drive a private headless Firefox through one loopback WebDriver session.
internal sealed class FirefoxSession(CancellationToken cancel) : IFirefoxSession
{
    readonly string work=Directory.CreateTempSubdirectory("gia-firefox-").FullName;
    readonly HttpClient client=new(new HttpClientHandler {UseProxy=false,AllowAutoRedirect=false})
        {Timeout=Timeout.InfiniteTimeSpan,MaxResponseContentBufferSize=16_000_000};
    Process? driver;
    string? session;
    public string Downloads => Path.Combine(work,"downloads");

    public static FirefoxSession Start(string gecko,string firefox,string source,CancellationToken cancel)
    {
        var browser=new FirefoxSession(cancel);
        try
        {
            browser.Open(gecko,firefox,source);
            return browser;
        }
        catch
        {
            browser.Dispose();
            throw;
        }
    }

    JsonNode? Call(HttpMethod method,string path,JsonObject? body=null,int seconds=120,bool closing=false)
    {
        using var timeout=CancellationTokenSource.CreateLinkedTokenSource(closing ? default : cancel);
        timeout.CancelAfter(TimeSpan.FromSeconds(seconds));
        try
        {
            using var request=new HttpRequestMessage(method,path);
            if (body!=null) request.Content=new StringContent(body.ToJsonString(),Encoding.UTF8,"application/json");
            using var response=client.Send(request,timeout.Token);
            if (!response.IsSuccessStatusCode) throw new CaptureProblem("Firefox rejected the dashboard request.");
            using var stream=response.Content.ReadAsStream(timeout.Token);
            if (JsonNode.Parse(stream) is not JsonObject result || !result.ContainsKey("value"))
                throw new CaptureProblem("Invalid geckodriver response.");
            return result["value"];
        }
        catch (OperationCanceledException) when (closing || !cancel.IsCancellationRequested)
        {
            throw new CaptureProblem("Firefox timed out.");
        }
        catch (Exception e) when (e is HttpRequestException or JsonException or IOException)
        {
            throw new CaptureProblem("Lost contact with geckodriver.");
        }
    }

    void Open(string gecko,string firefox,string source)
    {
        string profile=Path.Combine(work,"profile");
        Directory.CreateDirectory(Downloads);
        Directory.CreateDirectory(profile);
        FirefoxProfile.Snapshot(source,profile,cancel);
        int port;
        using (var socket=new TcpListener(IPAddress.Loopback,0))
        {
            socket.Start();
            port=((IPEndPoint)socket.LocalEndpoint).Port;
        }
        client.BaseAddress=new Uri($"http://127.0.0.1:{port}/");
        var info=new ProcessStartInfo(gecko)
        {
            WorkingDirectory=work,UseShellExecute=false,RedirectStandardOutput=true,RedirectStandardError=true,
            RedirectStandardInput=true,ArgumentList={"--host","127.0.0.1","--port",port.ToString()}
        };
        info.Environment["HOME"]=ReviewFiles.ServiceHome;
        info.Environment["TMPDIR"]=work;
        info.Environment["MOZ_HEADLESS"]="1";
        foreach (string key in new[]{"XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_RUNTIME_DIR"})
            if (Environment.GetEnvironmentVariable("GIA_SERVICE_"+key) is {Length:>0} value) info.Environment[key]=value;
            else info.Environment.Remove(key);
        driver=Process.Start(info) ?? throw new CaptureProblem("Cannot start geckodriver.");
        driver.StandardInput.Close();
        _=driver.StandardOutput.BaseStream.CopyToAsync(Stream.Null);
        _=driver.StandardError.BaseStream.CopyToAsync(Stream.Null);
        double end=Telemetry.Seconds+20;
        while (true)
        {
            if (driver.HasExited) throw new CaptureProblem("geckodriver exited early.");
            try
            {
                if (Call(HttpMethod.Get,"status",seconds:2) is JsonObject state && state.B("ready")) break;
            }
            catch (CaptureProblem) {}
            if (Telemetry.Seconds>=end) throw new CaptureProblem("geckodriver did not start.");
            Task.Delay(150,cancel).GetAwaiter().GetResult();
        }
        var options=new JsonObject
        {
            ["binary"]=firefox,["args"]=new JsonArray("-headless","-profile",profile),
            ["prefs"]=new JsonObject
            {
                ["browser.download.folderList"]=2,["browser.download.dir"]=Downloads,["browser.download.useDownloadDir"]=true,
                ["browser.download.always_ask_before_handling_new_types"]=false,["browser.download.manager.showWhenStarting"]=false,
                ["browser.download.alwaysOpenPanel"]=false,["browser.download.start_downloads_in_tmp_dir"]=false,
                ["browser.helperApps.neverAsk.saveToDisk"]="application/zip,application/x-zip-compressed,text/csv,application/octet-stream",
                ["browser.startup.page"]=0,["browser.startup.homepage"]="about:blank",["browser.sessionstore.resume_from_crash"]=false,
                ["intl.accept_languages"]="en-US,en",["dom.ipc.processCount"]=2,
                ["datareporting.policy.dataSubmissionEnabled"]=false,["toolkit.telemetry.enabled"]=false
            }
        };
        var caps=new JsonObject {["browserName"]="firefox",["pageLoadStrategy"]="eager",["moz:firefoxOptions"]=options};
        var response=Call(HttpMethod.Post,"session",new JsonObject {["capabilities"]=new JsonObject {["alwaysMatch"]=caps}});
        if (response is not JsonObject reply || reply.S("sessionId") is not {Length:>0} id ||
            !id.All(c=>char.IsAsciiLetterOrDigit(c) || c=='-')) throw new CaptureProblem("Could not start background Firefox.");
        session="session/"+id;
        Call(HttpMethod.Post,session+"/window/rect",Data.Object(new {width=1440,height=900}),10);
    }

    public void Navigate(string address) => Call(HttpMethod.Post,session+"/url",Data.Object(new {url=address}));

    public JsonObject Execute(string script) =>
        Call(HttpMethod.Post,session+"/execute/sync",Data.Object(new {script,args=Array.Empty<string>()})) as JsonObject
            ?? throw new CaptureProblem("Invalid dashboard response.");

    public void Click(int x,int y)
    {
        object[] steps=[new {type="pointerMove",duration=120,origin="viewport",x,y},new {type="pointerDown",button=0},new {type="pointerUp",button=0}];
        var pointer=new {type="pointer",id="gia",parameters=new {pointerType="mouse"},actions=steps};
        try { Call(HttpMethod.Post,session+"/actions",Data.Object(new {actions=new[]{pointer}}),30); }
        finally { Release("/actions"); }
    }

    void Release(string path)
    {
        try { Call(HttpMethod.Delete,session+path,seconds:10,closing:true); }
        catch (CaptureProblem) {}
    }

    public void Dispose()
    {
        try
        {
            if (session!=null) Release("");
            if (driver!=null && !driver.HasExited)
            {
                try { driver.Kill(true); }
                catch (InvalidOperationException) {}
                driver.WaitForExit(5000);
            }
        }
        finally
        {
            driver?.Dispose();
            client.Dispose();
            Directory.Delete(work,true);
        }
    }
}
