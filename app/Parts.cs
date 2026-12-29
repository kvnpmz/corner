namespace Gia;

public sealed record Command(Func<Context, Result> Run, string Description, params string[] Examples);

public static class Parts
{
    public static readonly Dictionary<string, Command> Commands = new(StringComparer.Ordinal)
    {
        ["doctor"] = new(Doctor.Run, "Check this computer and prove the film tools work together", "gia doctor --json"),
        ["help"] = new(Help.Run, "List commands or explain one", "gia help doctor")
    };

    public static Dictionary<string, string[]> Strategies() => new()
    {
        ["drawing"] = ["egl"],
        ["commands"] = Commands.Keys.Order().ToArray()
    };
}
