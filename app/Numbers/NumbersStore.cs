using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public class CaptureProblem(string reason) : Exception(reason);
public sealed class DashboardSignIn(string reason) : CaptureProblem(reason);

public interface IVideoPlatform
{
    string? Collect(NumbersStore store,string folder,DateOnly day);
}

/// Keep the saved exports and their original verified sources in one private directory.
public sealed class NumbersStore
{
    const UnixFileMode OwnerFolder=UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute;
    const UnixFileMode OwnerFile=UnixFileMode.UserRead|UnixFileMode.UserWrite;
    public const string Baseline="2026-12-27";
    public const string Handle="realkevbase";
    public Context Context { get; }
    public string Root { get; }
    public INumbersDesktop Desktop { get; }
    public DateTimeOffset Now => BatchStore.Seconds(BatchStore.Local(Desktop.Now));
    public DateOnly Today => DateOnly.FromDateTime(Now.DateTime);
    public string Stamp => BatchStore.Iso(Now);
    public static IEnumerable<string> Sites => Parts.VideoPlatforms.Keys;
    public Action<string> Progress { get; }
    JsonObject? route;

    public NumbersStore(Context ctx,INumbersDesktop desktop,Action<string>? progress=null)
    {
        Context=ctx;
        Desktop=desktop;
        Root=ctx.PathTo("realkevbase_analytics");
        Progress=progress ?? (_=>{});
    }

    internal string Routing(string name)
    {
        string path=At("desktop.json");
        const string error="Install private realkevbase_analytics/desktop.json with firefox_profile and youtube_channel for the desktop collector.";
        if (BatchStore.Existing(path)==null) throw Failure.Missing(error);
        route??=Files.Load(path).Obj();
        string text=route.S(name);
        bool valid=name switch
        {
            "youtube_channel"=>Regex.IsMatch(text,@"\AUC[a-zA-Z0-9_-]{22}\z"),
            "firefox_profile"=>Regex.IsMatch(text,@"\A[A-Za-z0-9][A-Za-z0-9 _.-]{0,95}\z"),
            _=>false
        };
        return valid ? text : throw Failure.Missing(error);
    }

    public static string Date(DateOnly day) => day.ToString("yyyy-MM-dd",CultureInfo.InvariantCulture);
    /// Read the same calendar and week dates as the original ISO date argument.
    public static DateOnly Day(string text)
    {
        if (DateOnly.TryParseExact(text,["yyyy-MM-dd","yyyyMMdd"],CultureInfo.InvariantCulture,DateTimeStyles.None,out var day))
            return day;
        var week=Regex.Match(text,@"\A([0-9]{4})(-?)W([0-9]{2})(?:\2([1-7]))?\z");
        if (week.Success)
        {
            int year=int.Parse(week.Groups[1].Value,CultureInfo.InvariantCulture);
            int number=int.Parse(week.Groups[3].Value,CultureInfo.InvariantCulture);
            int weekday=week.Groups[4].Success ? week.Groups[4].Value[0]-'0' : 1;
            if (year>0 && number>0 && number<=ISOWeek.GetWeeksInYear(year))
            {
                try { return DateOnly.FromDateTime(ISOWeek.ToDateTime(year,number,(DayOfWeek)(weekday%7))); }
                catch (ArgumentOutOfRangeException) {}
            }
        }
        throw Failure.Usage("Give a date such as 2026-12-28.");
    }

    public static string Utc(long seconds) =>
        DateTimeOffset.FromUnixTimeSeconds(seconds).ToString("yyyy-MM-dd'T'HH:mm:ss'Z'",CultureInfo.InvariantCulture);
    public static string Local(long seconds) => BatchStore.Iso(BatchStore.Local(DateTimeOffset.FromUnixTimeSeconds(seconds)));
    public string At(params string[] parts) => Files.Inside(Context.Root,Files.Inside(Root,parts));
    public static bool Has(string path) => BatchStore.Existing(path)!=null;
    public static string Read(string path) => Has(path) ? File.ReadAllText(path,new UTF8Encoding(false,true)) :
        throw Failure.Missing("Missing saved file "+Path.GetFileName(path));
    public static JsonObject State(string folder) => BatchStore.Read(Files.Inside(folder,"status.json")).Obj();
    public static string DayOf(string folder) => Path.GetFileName(Path.GetDirectoryName(folder))!;
    static bool ClockName(string text) => TimeOnly.TryParseExact(text,"HHmmss",CultureInfo.InvariantCulture,DateTimeStyles.None,out _);

    public IEnumerable<string> Runs(string? on=null)
    {
        string top=At("snapshots");
        if (!Directory.Exists(top)) yield break;
        foreach (var day in Directory.EnumerateDirectories(top).OrderDescending(StringComparer.Ordinal))
        {
            string date=Path.GetFileName(day);
            if (on!=null && date!=on || !DateOnly.TryParseExact(date,"yyyy-MM-dd",CultureInfo.InvariantCulture,DateTimeStyles.None,out _)) continue;
            foreach (var run in Directory.EnumerateDirectories(At(day)).OrderDescending(StringComparer.Ordinal))
                if (ClockName(Path.GetFileName(run)) && Has(At(run,"status.json"))) yield return run;
        }
    }

    /// Only an earlier, directly verified, same-day directory can stand in for a retry.
    public static string Site(string analyticsRoot,string run,string site)
    {
        if (!Parts.VideoPlatforms.ContainsKey(site)) throw Failure.Refuse("Unknown video platform.");
        string day=DayOf(run), time=Path.GetFileName(run);
        var top=Files.Inside(analyticsRoot,"snapshots",day);
        if (!ClockName(time) || !DateOnly.TryParseExact(day,"yyyy-MM-dd",CultureInfo.InvariantCulture,DateTimeStyles.None,out _) ||
            Files.Inside(top,time)!=run) throw Failure.Refuse("Invalid same-day capture path");
        string path=Path.Combine(run,site);
        string? link=new DirectoryInfo(path).LinkTarget;
        if (link==null) return Files.Inside(run,site);
        string[] parts=link.Split('/');
        if (parts.Length!=3 || parts[0]!=".." || parts[2]!=site || !ClockName(parts[1]) ||
            string.CompareOrdinal(parts[1],time)>=0) throw Failure.Refuse("Invalid same-day capture path");
        string target=Files.Inside(top,parts[1]);
        string original=Files.Inside(target,site);
        if (!Directory.Exists(original) || !Has(Files.Inside(target,"status.json")) || State(target).O(site).S("status")!="ok")
            throw Failure.Refuse("Invalid same-day capture path");
        return original;
    }

    internal void Reuse(string prior,string run,string site)
    {
        string folder=Site(Root,prior,site);
        if (DayOf(prior)!=DayOf(run) || !Directory.Exists(folder) ||
            string.CompareOrdinal(Path.GetFileName(prior),Path.GetFileName(run))>=0) throw Failure.Refuse("Invalid same-day capture path");
        string earlier=Path.GetFileName(Path.GetDirectoryName(folder))!;
        Directory.CreateSymbolicLink(At(run,site),Path.Combine("..",earlier,site));
        if (Site(Root,run,site)!=folder) throw Failure.Refuse("Invalid same-day capture path");
    }

    public string Folder(string path,bool fresh=false)
    {
        path=At(path);
        if (fresh && Path.Exists(path)) throw Failure.Refuse("There is already a capture at that second. Retry shortly.");
        if (Directory.Exists(path)) return path;
        if (path!=Root) Folder(Path.GetDirectoryName(path)!);
        if (OperatingSystem.IsLinux()) Directory.CreateDirectory(path,OwnerFolder);
        else Directory.CreateDirectory(path);
        Files.Own(path,Context.Root);
        return path;
    }

    internal FileStream Create(string path,bool reuse=false)
    {
        path=At(path);
        _=Has(path);
        var options=new FileStreamOptions
        {
            Mode=reuse ? FileMode.OpenOrCreate : FileMode.CreateNew,
            Access=FileAccess.ReadWrite, Share=FileShare.None
        };
        if (OperatingSystem.IsLinux()) options.UnixCreateMode=OwnerFile;
        var file=new FileStream(path,options);
        try { Files.Own(path,Context.Root); return file; }
        catch { file.Dispose(); throw; }
    }

    public IDisposable Claim()
    {
        Folder(Root);
        string ignore=At(".gitignore");
        if (!Has(ignore)) Write(ignore,"*\n");
        try { return Create(At(".lock"),true); }
        catch (IOException) { throw Failure.Usage("Another collection is running."); }
    }

    public void Write(string path,string content)
    {
        path=At(path);
        _=Has(path);
        string parent=Folder(Path.GetDirectoryName(path)!);
        string temp=At(parent,"."+Path.GetRandomFileName());
        try
        {
            using (var file=Create(temp))
            using (var writer=new StreamWriter(file,new UTF8Encoding(false,true))) writer.Write(content);
            File.Move(temp,path,true);
        }
        finally { File.Delete(temp); }
    }

    public void Table(string folder,string name,IEnumerable<JsonObject> rows,string[]? fields=null)
    {
        Write(At(folder,name),NumbersCsv.Text(rows,fields));
    }

    public void Inventory(string folder,IEnumerable<JsonObject> posts) =>
        Table(folder,"posts_90d.csv",posts,["url","date","caption","format","views"]);
}
