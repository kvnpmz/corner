namespace Gia;

public static class Help
{
    public static Result Describe(string name)
    {
        if (!Parts.Commands.TryGetValue(name, out var command)) throw Failure.Usage($"Unknown command {name}");
        var result = new Result().Note($"gia {name} • {command.Description}");
        foreach (var example in command.Examples) result.Note(example);
        result.Data["examples"] = command.Examples;
        return result;
    }

    /// List available commands and give examples for one of them.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse();
        args.Require(0, 1);
        if (args.Count == 1) return Describe(args[0]);
        var result = new Result { MaxLines = 60 }.Note(ctx.Settings.Text("series.name"));
        foreach (var (name, command) in Parts.Commands.OrderBy(c => c.Key))
            result.Note($"  {name,-12} {command.Description}");
        result.Data["commands"] = Parts.Commands.ToDictionary(k => k.Key, k => k.Value.Description);
        return result.Note("Use gia help COMMAND for examples");
    }
}
