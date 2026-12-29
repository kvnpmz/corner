using System.Collections.Concurrent;
using System.Runtime.ExceptionServices;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;

namespace Gia;

public interface IHearingJudge : IDisposable
{
    double? Week { get; }
    JsonObject Ask(HearingQuestion question,CancellationToken cancel);
}

internal sealed class Interruptible : IDisposable
{
    readonly CancellationTokenSource source = CancellationTokenSource.CreateLinkedTokenSource(Resources.Cancel);
    readonly List<PosixSignalRegistration> signals = [];
    public CancellationToken Cancel => source.Token;

    public Interruptible()
    {
        if (OperatingSystem.IsWindows()) return;
        foreach (var signal in new[] { PosixSignal.SIGINT,PosixSignal.SIGTERM,PosixSignal.SIGHUP })
            signals.Add(PosixSignalRegistration.Create(signal,c => { c.Cancel=true; source.Cancel(); }));
    }

    public void Dispose()
    {
        foreach (var signal in signals) signal.Dispose();
        source.Dispose();
    }
}

/// Request optional advice only on an explicit call, after checking ownership and trying saved answers.
public sealed class Listening
{
    public const string Again = "rerun the same command, finished answers are kept";
    public const string Alone = "Advice from a model that hears one mono channel, not a check. "+
        "Context can hide a damaged sound in a single recording, so compare it with a good take.";
    public const string Compared = "Advice from a model that hears one mono channel, not a check. "+
        "It can miss a subtle fault the question does not name.";
    public const int Seats = 3;
    readonly Context ctx;
    readonly bool fresh,ours;
    readonly int wait;
    readonly string store;
    readonly Func<Context,CancellationToken,IHearingJudge> open;
    readonly TextWriter notice;
    public int Asked { get; private set; }
    public int Reused { get; private set; }
    public int Tokens { get; private set; }
    public double Sent { get; private set; }
    public double? Week { get; private set; }

    public Listening(Context ctx,bool fresh=false,int wait=240,bool ours=false,
                     Func<Context,CancellationToken,IHearingJudge>? open=null,TextWriter? notice=null)
    {
        this.ctx=ctx;
        this.fresh=fresh;
        this.wait=wait;
        this.ours=ours;
        this.notice=notice ?? Console.Error;
        string name = ctx.Settings.Text("listen.judge","codex");
        this.open = open ?? Parts.HearingJudges.GetValueOrDefault(name) ?? throw Failure.Usage("Unknown hearing judge "+name);
        store = ctx.PathTo(ctx.Settings.Text("listen.store",".build/listening/answers"));
    }

    public Dictionary<string,object?> Fields()
    {
        Dictionary<string,object?> used = new()
        {
            ["asked"]=Asked,["reused"]=Reused,["sent"]=$"{Sent:F1}s",["tokens"]=Tokens
        };
        if (Week.HasValue) used["week"] = $"{Week:g6}%";
        return used;
    }

    JsonObject? Saved(HearingQuestion question)
    {
        try
        {
            string path = Files.Inside(store,question.Key+".json");
            if (!Files.Singular(path)) return null;
            var row = Files.Load(path).Obj();
            if (row.S("at").Length == 0 || !row["seconds"].IsNumber() || !row["waits"].IsInt() ||
                !row["input_tokens"].IsInt() || !row["output_tokens"].IsInt() ||
                !question.Complete(row.O("answer"))) return null;
            row["reused"]=true;
            return row;
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    void Save(HearingQuestion question,JsonObject record)
    {
        try
        {
            string path = Files.Inside(store,question.Key+".json");
            Files.Save(path,record);
            Files.Own(path,ctx.Root);
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) {}
    }

    void Permit(Recording clip)
    {
        var origin = Recording.Origin(ctx,clip.Path);
        if (origin == Provenance.Reference)
            throw Failure.Refuse($"{clip.Path} is reference media from elsewhere, and that stays on this computer");
        if (origin == Provenance.Unknown && !ours)
            throw Failure.Refuse($"nothing shows that GIA made {clip.Path}, and listening sends it to OpenAI. "+
                "Add --ours if GIA made it. Anybody else's sound stays on this computer");
        clip.Unchanged();
    }

    public JsonObject[] Ask(params Enquiry[] enquiries)
    {
        foreach (var clip in enquiries.SelectMany(e => e.Clips).Distinct()) Permit(clip);
        var questions = enquiries.SelectMany(e => e.Questions).DistinctBy(q => q.Key);
        ConcurrentDictionary<string,JsonObject> answers = new();
        List<HearingQuestion> todo = [];
        foreach (var question in questions)
            if (!fresh && Saved(question) is { } record) answers[question.Key]=record;
            else todo.Add(question);
        Reused += answers.Count;
        if (todo.Count > 0) Run(todo,answers);
        return enquiries.Select(e => e.Report(answers)).ToArray();
    }

    IDisposable Seat(CancellationToken cancel)
    {
        while (true)
        {
            for (int seat=0; seat<Seats; seat++)
            {
                cancel.ThrowIfCancellationRequested();
                var claim=Locks.TryLock(ctx,"listen-"+seat,Environment.ProcessId.ToString(),out _);
                if (claim!=null) return claim;
            }
            if (cancel.WaitHandle.WaitOne(Random.Shared.Next(100,300)))
                throw new Failure("other listening questions are still running",4,Again);
        }
    }

    void Run(List<HearingQuestion> todo,ConcurrentDictionary<string,JsonObject> answers)
    {
        Sent = todo.SelectMany(q => q.Clips).DistinctBy(c => c.Sha256).Sum(c => c.Seconds);
        notice.WriteLine($"Sending {Sent:F1} s of sound and {todo.Count} question{(todo.Count==1?"":"s")} to OpenAI ({HearingQuestion.Model})");
        notice.Flush();
        using var signals = new Interruptible();
        using var stop = CancellationTokenSource.CreateLinkedTokenSource(signals.Cancel);
        stop.CancelAfter(TimeSpan.FromSeconds(wait));
        try
        {
            using var judge = open(ctx,stop.Token);
            ExceptionDispatchInfo? failure = null;
            Parallel.ForEach(todo,new ParallelOptions {MaxDegreeOfParallelism=Seats},(q,state) =>
            {
                try
                {
                    JsonObject row;
                    using (Seat(stop.Token)) row=judge.Ask(q,stop.Token);
                    if (row["answer"] is not JsonObject answer || !q.Complete(answer))
                    {
                        if (answerAbsent(row)) throw new Failure($"the audio did not reach {HearingQuestion.Model}",4,Again);
                        throw new Failure("Codex returned an unreadable answer",4,Again);
                    }
                    row["prompt"]=q.Prompt;
                    row["model"]=HearingQuestion.Model;
                    row["effort"]=q.Effort;
                    row["at"]=ReviewFiles.At();
                    row["clips"]=Data.Array(q.Clips.Select(c => new {sha256=c.Sha256,seconds=Math.Round(c.Seconds,3)}));
                    foreach (string key in new[] {"seconds","waits","input_tokens","output_tokens"}) row[key] ??= 0;
                    Save(q,row);
                    row["reused"]=false;
                    answers[q.Key]=row;
                }
                catch (Exception error)
                {
                    Interlocked.CompareExchange(ref failure,ExceptionDispatchInfo.Capture(error),null);
                    state.Stop();
                    stop.Cancel();
                }
            });
            failure?.Throw();
            Week = judge.Week;
            Asked += todo.Count;
            Tokens += todo.Sum(q => answers[q.Key].I("input_tokens")+answers[q.Key].I("output_tokens"));
        }
        catch (OperationCanceledException) { throw new Failure(signals.Cancel.IsCancellationRequested ? "interrupted" : "no answer from Codex in time",4,Again); }
        catch (Failure) { throw; }
        catch (Exception e) when (e is IOException or InvalidOperationException or ArgumentException or KeyNotFoundException or System.Text.Json.JsonException)
        {
            throw new Failure("Codex answered in an unexpected form ("+e.GetType().Name+")",4,Again);
        }

        static bool answerAbsent(JsonObject row) => row["answer"]?["arrived"] is JsonValue v && v.TryGetValue<bool>(out bool arrived) && !arrived;
    }
}
