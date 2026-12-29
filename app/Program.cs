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
            if (context.Arguments.Any(s => s is "--help" or "-h"))
                result = Help.Describe(context.Command);
            else
            {
                result = command.Run(context);
                if (context.Episode is int number &&
                    (context.Command is "direct" or "build" or "verify" or "check" or "gate" or "review" or "evidence" ||
                     context.Command == "prompt" && context.Arguments is ["iterate" or "release",..]) &&
                    Files.Singular(Contracts.Contract(context,number)))
                    result.Data.TryAdd("contract",Contracts.Current);
            }
        }
        catch (Exception ex) when (ex is Failure || Environment.GetEnvironmentVariable("GIA_DEBUG") == null)
        {
            result = Result.From(ex);
            if (ex is Failure { Next: null } && context?.Episode is int n && context.Command!="explain")
            {
                var match=Repairs.Match(ex.Message).FirstOrDefault(entry=>entry.Key!="traceback");
                if (match!=null) result.Suggest($"gia explain {match.Key} --episode {n}");
                else if (result.Code==3 && context.Command!="status") result.Suggest($"gia status {n}");
            }
        }
        result.Episode ??= context?.Episode;
        string name=context?.Command ?? "cli";
        if (context is { Command:"release",Episode:not null } && !context.Arguments.Contains("--preflight"))
        {
            name="gia-release";
            result.Data.TryAdd("step",context.ReleaseStep);
        }
        return result.Emit(name, context?.Json ?? args.Contains("--json"),
            context?.Quiet ?? args.Contains("--quiet"), start, output, context?.Settings.Number("limits.output_lines", 15) ?? 15);
    }
}
