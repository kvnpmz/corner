using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Hold the private learning files and the clock of one studio or replay.
public sealed class BatchStore
{
    public Context Context { get; }
    public string Root => Context.Root;
    public string Name => Context.Settings.Text("series.name");
    public string Analytics => Context.PathTo("realkevbase_analytics");
    public string Learning { get; }
    public JsonObject Knobs { get; }
    public JsonObject Words { get; }
    public int Vocabulary { get; }
    public JsonObject Questions { get; }
    public int First => Knobs.I("compare_from_part");
    public static readonly TimeZoneInfo Zone=TimeZoneInfo.FindSystemTimeZoneById("America/Chicago");
    readonly DateTimeOffset? fixedTime;
    const UnixFileMode DirectoryMode=UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute;
    const UnixFileMode FileMode=UnixFileMode.UserRead|UnixFileMode.UserWrite;
    static readonly JsonSerializerOptions Format=new(Files.Pretty) { IndentSize=1 };

    public BatchStore(Context ctx,string? learning=null,DateTimeOffset? now=null)
    {
        static string? Pick(string key) => Environment.GetEnvironmentVariable(key) is {Length:>0} value ? value : null;
        if (Pick("SHOWRUNNER_ROOT") is string root && Path.GetFullPath(root)!=ctx.Root)
            ctx=new Context(ctx.Home,["--project",Path.GetFullPath(root),"batch",..ctx.Arguments]);
        Context=ctx;
        var chosen=learning ?? Pick("SHOWRUNNER_LEARNING");
        Learning=chosen!=null ? Files.Inside(ctx.Home,Path.GetFullPath(chosen)) : Files.Inside(Analytics,"learning");
        if (Learning==ctx.Home || Learning==ctx.Root || Learning==Analytics || Learning.Split('/').Any(p=>p==".git"))
            throw Failure.Refuse("Choose a private folder for learning.");
        if (Directory.Exists(Learning) && !Files.Regular(PathAt(".gitignore")) &&
            !Learning.StartsWith(Analytics+"/",StringComparison.Ordinal) && Directory.EnumerateFileSystemEntries(Learning).Any() &&
            !Directory.Exists(PathAt("episodes")))
            throw Failure.Refuse("Choose an empty directory or a learning folder.");
        fixedTime=now ?? (Pick("SHOWRUNNER_NOW") is string stamp ? When(stamp) : null);
        using var lua=new FilmLua(ctx.House,ctx.House);
        Knobs=lua.Read("house.batch-settings").Obj();
        Words=lua.Read("house.batch-vocabulary").Obj();
        Vocabulary=Words.I("version");
        Words.Remove("version");
        Questions=lua.Read("house.batch-questions").Obj();
        if (Pick("SHOWRUNNER_SETTINGS") is string chosenSettings)
        {
            var path=Files.Inside(ctx.Home,Path.GetFullPath(chosenSettings));
            if (!Files.Singular(path) || Path.GetExtension(path)!=".toml")
                throw Failure.Usage("Give a regular TOML settings file in this project.");
            var settings=new Settings(path);
            void Set(JsonObject item,string prefix)
            {
                foreach (string name in item.Keys().ToArray())
                {
                    if (item[name] is JsonObject child) Set(child,prefix+name+".");
                    else if (settings.Text(prefix+name) is {Length:>0} text)
                    {
                        if (item[name].IsString()) item[name]=text;
                        else if (int.TryParse(text,out int n)) item[name]=n;
                        else if (double.TryParse(text,NumberStyles.Float,CultureInfo.InvariantCulture,out double d) && double.IsFinite(d))
                            item[name]=d;
                        else throw Failure.Usage($"Give a number for {prefix+name}.");
                    }
                }
            }
            Set(Knobs,"");
        }
    }

    /// Use the original Chicago wall clock for dates lacking an explicit offset.
    public static DateTimeOffset When(string text)
    {
        if (Regex.IsMatch(text,@"[T ]\d\d:\d\d.*(?:[+-]\d\d(?::?\d\d)?|[Zz])$") &&
            DateTimeOffset.TryParse(text,CultureInfo.InvariantCulture,DateTimeStyles.None,out var zoned)) return zoned;
        if (!DateTime.TryParse(text,CultureInfo.InvariantCulture,DateTimeStyles.None,out var plain))
            throw new Failure("Give a date and time in ISO format.");
        return Chicago(DateTime.SpecifyKind(plain,DateTimeKind.Unspecified));
    }

    public static DateTimeOffset Chicago(DateTime wall) =>
        new(wall,Zone.IsAmbiguousTime(wall) ? Zone.GetAmbiguousTimeOffsets(wall).Max() : Zone.GetUtcOffset(wall));
    public static DateTimeOffset Local(DateTimeOffset stamp) => TimeZoneInfo.ConvertTime(stamp,Zone);
    public static DateTimeOffset Seconds(DateTimeOffset stamp) => stamp.AddTicks(-stamp.Ticks%TimeSpan.TicksPerSecond);
    public static string Iso(DateTimeOffset stamp) => stamp.ToString(stamp.Ticks%TimeSpan.TicksPerSecond==0 ?
        "yyyy-MM-dd'T'HH:mm:sszzz" : "yyyy-MM-dd'T'HH:mm:ss.ffffffzzz",CultureInfo.InvariantCulture);
    public DateTimeOffset Now => Seconds(fixedTime ?? Local(DateTimeOffset.UtcNow));
    public string Today => Now.ToString("yyyy-MM-dd",CultureInfo.InvariantCulture);
    public string Shown(string path) => path.StartsWith(Root+"/",StringComparison.Ordinal) ? Path.GetRelativePath(Root,path) : path;
    public string PathAt(params string[] names) => Files.Inside(Context.Home,Files.Inside(Learning,names));

    public static string? Existing(string path)
    {
        if (new FileInfo(path).LinkTarget!=null || Path.Exists(path) && !Files.Singular(path))
            throw Failure.Refuse($"Use a regular, unlinked file at {path}.");
        return File.Exists(path) ? path : null;
    }

    public static JsonNode? Read(string path)
    {
        if (Existing(path)==null) return null;
        try { return Files.Load(path); }
        catch (JsonException)
        {
            throw new Failure($"{path} is not valid JSON. Nothing was changed. Restore it from a backup.");
        }
    }

    public JsonObject? Load(params string[] names) => Read(PathAt(names))?.AsObject();

    /// Create only the missing directories and return them to the project's owner.
    public void Folder(string directory)
    {
        var toMake=new Stack<string>();
        for (var path=PathAt(directory); !Directory.Exists(path); path=Path.GetDirectoryName(path)!)
            toMake.Push(path);
        foreach (var path in toMake)
        {
            if (OperatingSystem.IsLinux()) Directory.CreateDirectory(path,DirectoryMode);
            else Directory.CreateDirectory(path);
            Files.Own(path,Root);
        }
        string ignore=PathAt(".gitignore");
        if (Existing(ignore)==null)
        {
            try { Replace(ignore,"*\n",false); }
            catch (IOException) when (Files.Singular(ignore)) {}
        }
    }

    void Replace(string path,string text,bool replace)
    {
        string temp=PathAt(Path.GetDirectoryName(path)!,"."+Path.GetRandomFileName());
        try
        {
            var options=new FileStreamOptions { Mode=System.IO.FileMode.CreateNew, Access=FileAccess.Write };
            if (OperatingSystem.IsLinux()) options.UnixCreateMode=FileMode;
            using (var writer=new StreamWriter(new FileStream(temp,options))) writer.Write(text);
            Files.Own(temp,Root);
            File.Move(temp,path,replace);
        }
        finally { File.Delete(temp); }
    }

    public string Write(string path,string text,bool replace=true)
    {
        path=PathAt(path);
        _=Existing(path);
        Folder(Path.GetDirectoryName(path)!);
        Replace(path,text,replace);
        return path;
    }

    /// Make a private stream before launching a chat, so its partial log survives a stop.
    internal FileStream NewLog(string path)
    {
        path=PathAt(path);
        Folder(Path.GetDirectoryName(path)!);
        if (Existing(path)!=null) File.Delete(path);
        var options=new FileStreamOptions
        {
            Mode=System.IO.FileMode.CreateNew,Access=FileAccess.Write,Share=FileShare.Read,BufferSize=1
        };
        if (OperatingSystem.IsLinux()) options.UnixCreateMode=FileMode;
        var stream=new FileStream(path,options);
        try { Files.Own(path,Root); return stream; }
        catch { stream.Dispose(); throw; }
    }

    public string Save(string path,object value) => Write(path,JsonSerializer.Serialize(value,Format)+"\n");

    public IDisposable? TryLock(string name,bool wait=false,bool inherit=false)
    {
        var path=PathAt(".locks",name);
        Folder(Path.GetDirectoryName(path)!);
        return Locks.Learning(path,Root,wait,inherit);
    }

    public IDisposable Lock(string name) => TryLock(name,true)!;
    public bool Held(string name) => Locks.LearningHeld(PathAt(".locks",name));
}

public static partial class Locks
{
    internal static IDisposable? Learning(string path,string owner,bool wait,bool inherit)
    {
        do
        {
            var fd=Acquire(path,true,inherit,out _);
            if (fd!=null)
            {
                try { Files.Own(path,owner); return fd; }
                catch { fd.Dispose(); throw; }
            }
            if (!wait) return null;
            Thread.Sleep(30);
        } while (true);
    }

    internal static bool LearningHeld(string path)
    {
        if (BatchStore.Existing(path)==null) return false;
        using var fd=Acquire(path,false,false,out _);
        return fd==null && File.Exists(path);
    }
}

/// Number and text operations used throughout the batch reports.
internal static class BatchMath
{
    public static double Rounded(double number,int places) =>
        double.Parse(number.ToString($"F{places}",CultureInfo.InvariantCulture),CultureInfo.InvariantCulture);
    public static double Median(IEnumerable<double> values)
    {
        var x=values.Order().ToArray();
        int middle=x.Length/2;
        if (x.Length==0) throw new Failure("Nothing here has a measured length.");
        return x.Length%2==1 ? x[middle] : (x[middle-1]+x[middle])/2;
    }

    public static string[] Words(string text) => text.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
    public static string Space(string text) => string.Join(' ',Words(text));
    public static string Real(double n) => n.ToString("0.0###############",CultureInfo.InvariantCulture);
    public static string Plain(JsonNode? value) => value switch
    {
        null=>"None",
        JsonArray list=>"["+string.Join(", ",list.Select(Show))+"]",
        JsonValue item when item.TryGetValue<bool>(out var b)=>b ? "True" : "False",
        _=>value.ToString()
    };
    public static string Show(JsonNode? value) => value.IsString() ? "'"+value.Str().Replace("'","\\'")+"'" : Plain(value);
    public static JsonObject Field(this JsonObject fields,string key) =>
        (fields[key] ??= new JsonObject()).Obj();
}
