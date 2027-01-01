using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

/// Study finished films or carry ten films through to the review movies.
public static class BatchCommand
{
    internal const string Retired="The earlier batch routine is retired. Ten films are made with gia batch ten PARTS.";

    public static Result Run(Context ctx) => Run(ctx,Console.Out);

    public static Result Run(Context ctx,TextWriter progress)
    {
        var command=ctx.Arguments.FirstOrDefault();
        var args=command switch
        {
            "ask"=>ctx.Parse("traits","measure"),
            "question"=>ctx.Parse("","ask yes no yes-is no-is if-yes if-no try-yes try-no measure"),
            "replay"=>ctx.Parse("","as-of into"),
            "confirm" or "link"=>ctx.Parse("other-edit","because"),
            "posts"=>ctx.Parse("all"),
            "reference" or "story" or "open" or "history" or "prompt"=>ctx.Parse(),
            "ten"=>ctx.Parse("dry-run","request"),
            "recover"=>ctx.Parse("","sha line"),
            "prepare" or "check"=>throw Failure.Usage(Retired),
            "refresh"=>ctx.Parse("collect","wait"),
            "describe"=>ctx.Parse("missing"),
            "watch"=>ctx.Parse("","minutes"),
            "revise"=>ctx.Parse("fresh"),
            "stop"=>ctx.Parse("now"),
            "learn" or "stories" or "film" or "reject" or "status" or "report" or "run" or "work" or "drop" or
                "produce"=>ctx.Parse(),
            _=>throw Failure.Usage("Choose prompt, ten, status, watch, report, open, revise, run, stop, drop, recover, story, reference, history, learn, film, stories, posts, confirm, reject, link, ask, question, replay, refresh or describe")
        };
        switch (command)
        {
            case "learn": case "stories": case "posts": case "refresh": case "replay": args.Require(1); break;
            case "confirm": case "link": case "reject": args.Require(4); break;
            case "reference": args.Require(1); break;
            case "status": args.Require(1,2); break;
            case "describe":
                if (args.Count==1 && !args.Has("missing")) throw Failure.Usage("describe needs an episode number or --missing");
                break;
            case "prompt": args.Require(1,int.MaxValue); break;
            case "ask": args.Require(1,3); break;
            case "produce": args.Require(2,4); break;
            case "story": case "revise": case "recover": args.Require(3); break;
            default: args.Require(2); break;
        }
        string Required(string name) => args.Get(name) ?? throw Failure.Usage($"--{name} is required");
        int Number() => int.TryParse(args[1],out int n) && n>0 ? n : throw Failure.Usage("Give a positive film number.");
        string measure=args.Get("measure") ?? "stay";
        if (!BatchResults.Measures.ContainsKey(measure)) throw Failure.Usage($"Unknown measure {measure}. Use one of {string.Join(", ",BatchResults.Measures.Keys)}.");
        if (command is "confirm" or "link" or "reject" && !BatchPosts.Sites.Contains(args[2]))
            throw Failure.Usage($"Unknown platform {args[2]}. Use one of {string.Join(", ",BatchPosts.Sites)}.");
        List<string> lines=[];
        var answer=new Result();
        int printed=0;
        void Flush()
        {
            if (ctx.Json || ctx.Quiet) return;
            while (printed<lines.Count) progress.WriteLine(lines[printed++]);
            progress.Flush();
        }
        try
        {
            var store=new BatchStore(ctx);
            var learning=new BatchAnswers(store);
            switch (command)
            {
                case "history": lines.AddRange(new BatchShelf(store).History(args[1])); break;
                case "open": lines.Add(new BatchShelf(store).Open(args[1])); break;
                case "reference": lines.Add(BatchReference.Describe(BatchReference.Pin(ctx.Home))); break;
                case "story": lines.Add(new BatchStory(store,Number()).Record(args[2])); break;
                case "learn": lines.AddRange(learning.Learn()); break;
                case "film": lines.AddRange(learning.Film(Number())); break;
                case "stories": lines.AddRange(learning.Stories()); break;
                case "posts": lines.AddRange(learning.Posts(args.Has("all"))); break;
                case "confirm": case "reject": case "link":
                    lines.Add(learning.Decide(command,Number(),args[2],args[3],command=="link" ? Required("because") : args.Get("because"),
                        args.Has("other-edit")));
                    break;
                case "ask":
                    lines.AddRange(learning.Ask(measure,args.Words.ElementAtOrDefault(1),args.Words.ElementAtOrDefault(2),args.Has("traits")));
                    break;
                case "question":
                    JsonObject row=[];
                    foreach (string field in new[]{"ask","yes","no","yes-is","no-is","if-yes","if-no","try-yes","try-no"})
                        row[field.Replace('-','_')]=Required(field);
                    row["measure"]=measure;
                    new BatchLearn(store).AddQuestion(args[1],row);
                    lines.Add($"Added {args[1]}. It is judged from now on, and gia batch learn puts it on the page.");
                    break;
                case "replay":
                    lines.AddRange(learning.Replay(Required("into"),BatchStore.When(Required("as-of"))));
                    break;
                default:
                    answer.Code=new BatchStudio(store,lines,Flush).Execute(args);
                    break;
            }
        }
        catch (Failure ex)
        {
            answer.Code=ex.Code;
            answer.Errors.Add(ex.Message);
            lines.Add(ex.Message);
        }
        var all=lines.SelectMany(text=>text.ReplaceLineEndings("\n").Split('\n')).ToArray();
        answer.Data["lines"]=all;
        answer.Data["text"]=all.Length>0 ? string.Join('\n',all)+"\n" : "";
        answer.Summary.AddRange(lines.Skip(printed).SelectMany(text=>text.ReplaceLineEndings("\n").Split('\n')));
        answer.MaxLines=answer.Summary.Count+1;
        answer.Next.AddRange(all.Where(line=>line.StartsWith("NEXT: ",StringComparison.Ordinal)).Select(line=>line[6..]));
        return answer;
    }

    internal static double Minutes(Arguments args,string field,double fallback)
    {
        if (args.Get(field) is not string text) return fallback;
        return double.TryParse(text,NumberStyles.Float,CultureInfo.InvariantCulture,out double n) && double.IsFinite(n)
            ? n : throw Failure.Usage($"--{field} needs a number of minutes.");
    }
}
