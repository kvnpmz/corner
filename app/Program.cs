using System.Diagnostics;
using System.Globalization;

namespace Gia;

public static class Program
{
    public static string Home => Environment.GetEnvironmentVariable("GIA_ROOT") ?? Directory.GetCurrentDirectory();

    public static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        if (args.Length!=0 && args[0] is "--job-worker" or "--job-execute") return Jobs.Work(args);
        return Dispatch(Home, args, Console.Out);
    }

    public static int Dispatch(string home, string[] args, TextWriter output)
    {
        var start = Stopwatch.GetTimestamp();
        Context? context = null;
        Result result;
        try
        {
            context = new(home, args);
            if (context.Command == "cli") throw Failure.Usage("A command is required. Run gia help");
            if (context.Command is "-h" or "--help") context = new(home, ["help"]);
            if (!Parts.Commands.TryGetValue(context.Command, out var command))
                throw Failure.Usage($"Unknown command {context.Command}. Run gia help");
            result = context.Arguments.Any(s => s is "--help" or "-h")
                ? Help.Describe(context.Command) : command.Run(context);
        }
        catch (Exception ex) when (ex is Failure || Environment.GetEnvironmentVariable("GIA_DEBUG") == null)
        {
            result = Result.From(ex);
        }
        result.Episode ??= context?.Episode;
        return result.Emit(context?.Command ?? "cli", context?.Json ?? args.Contains("--json"),
            context?.Quiet ?? args.Contains("--quiet"), start, output, context?.Settings.Number("limits.output_lines", 15) ?? 15);
    }
}
