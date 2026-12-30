using System.Text.Json.Nodes;

namespace Gia;

public interface INumbersDesktop
{
    DateTimeOffset Now { get; }
    double Seconds { get; }
    bool Available(string command);
    CancellationToken Cancel => default;
    IFirefoxSession Launch(string profile);
    void Pause(double seconds);
}

public interface IFirefoxSession : IDisposable
{
    string Downloads { get; }
    void Navigate(string address);
    JsonObject Execute(string script);
    void Click(int x,int y);
}

/// Resolve the owner's programs and profile without relying on a graphical desktop.
internal sealed class NumbersDesktop(Context ctx) : INumbersDesktop
{
    public DateTimeOffset Now => DateTimeOffset.UtcNow;
    public double Seconds => Telemetry.Seconds;
    public CancellationToken Cancel { get; set; }
    public void Pause(double seconds) => Task.Delay(TimeSpan.FromSeconds(seconds),Cancel).GetAwaiter().GetResult();

    static string? ProgramPath(string name)
    {
        string[] extra=name=="firefox" ? ["/usr/sbin","/usr/lib/firefox"] : [];
        string[] search=[..(Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator),
            Path.Combine(ReviewFiles.ServiceHome,".local","bin"),"/usr/bin","/usr/local/bin",..extra];
        return search.Where(Path.IsPathFullyQualified).Select(dir=>Path.Combine(dir,name))
            .FirstOrDefault(path=>File.Exists(path) && BatchServices.AvailableAt(path));
    }

    public bool Available(string command) => ProgramPath(command)!=null;

    static string? Profile(string name) => FirefoxProfile.Find(ReviewFiles.ServiceHome,name,
        Environment.GetEnvironmentVariable("REEL_ANALYTICS_PROFILE"));

    internal bool Ready()
    {
        if (!Available("firefox") || !Available("geckodriver")) return false;
        try
        {
            var store=new NumbersStore(ctx,this);
            _=store.Routing("youtube_channel");
            return Profile(store.Routing("firefox_profile"))!=null;
        }
        catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException or System.Text.Json.JsonException
            or InvalidOperationException or ArgumentException) { return false; }
    }

    public IFirefoxSession Launch(string profile)
    {
        Cancel.ThrowIfCancellationRequested();
        return FirefoxSession.Start(ProgramPath("geckodriver") ?? throw new CaptureProblem("Missing geckodriver"),
            ProgramPath("firefox") ?? throw new CaptureProblem("Missing firefox"),
            Profile(profile) ?? throw new CaptureProblem("Signed-in Firefox profile not found."),Cancel);
    }
}
