namespace Gia;

public sealed record Command(Func<Context, Result> Run, string Description, params string[] Examples);

public static class Parts
{
    public static readonly Dictionary<string, Command> Commands = new(StringComparer.Ordinal)
    {
        ["convert"] = new(ConvertFilm.Run, "Translate released cues and readings into editable Lua", "gia convert 56"),
        ["direct"] = new(Direct.Run, "Check, measure and preview a scene", "gia direct actions", "gia direct 56 compile", "gia direct 56 shot shoe"),
        ["doctor"] = new(Doctor.Run, "Check this computer and prove the film tools work together", "gia doctor --json"),
        ["help"] = new(Help.Run, "List commands or explain one", "gia help doctor")
    };

    public static Dictionary<string, string[]> Strategies() => new()
    {
        ["drawing"] = ["egl"],
        ["commands"] = Commands.Keys.Order().ToArray()
    };
}
