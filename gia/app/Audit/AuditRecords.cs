using System.Text.Json.Nodes;

namespace Gia;

public sealed class AuditRound(JsonObject row)
{
    public int N;
    public double A = row.N("a"), B = row.N("b"), Secs = row.N("secs");
    public string Reply = row.S("reply");
    public AuditSpell Time = new();
}

public sealed class AuditJob
{
    public int Round;
    public double A, Start, B, Secs, Queued, NestedWait;
    public bool Ok,Measured;
    public string Kind = "", Group = "", Result = "", Rest = "";
    public string? Run, Log, Sha;
    public JsonArray Activity = [];
    public Dictionary<string,double> Stages = [];
    public List<(int N,AuditJob Job)> Others = [];
    public double[] Shared = [0,0];
}

public sealed record AuditCheck(double A,bool Movie,bool Failed,int Reused,double Secs,Dictionary<string,double> Steps);

public abstract class AuditItem(JsonObject row)
{
    public int Round = row["round"]?.Int() ?? 0;
}

public sealed class AuditNote(JsonObject row) : AuditItem(row)
{
    public double T = row.N("t");
    public string Text = row.S("text");
}

public sealed class AuditFold(JsonObject row) : AuditItem(row)
{
    public double A = row.N("a"), B = row.N("b");
}

public sealed class AuditShell(JsonObject row) : AuditItem(row)
{
    public double A = row.N("a"), B = row["b"]?.Num() ?? row.N("a");
    public string Cmd = row.S("cmd"), Out = row.S("out");
    public int Rc = row["rc"]?.Int() ?? 0;
    public int? Call = row["call"]?.Int();
}

public sealed class AuditPatch(JsonObject row) : AuditItem(row)
{
    public double A = row.N("a");
    public string[] Files = row["files"] is JsonObject files ? [..files.Keys()] : row.A("files").Strings();
    public bool Ok = row.B("ok");
    public int? Call = row["call"]?.Int();
}

public sealed class AuditCall(JsonObject row) : AuditItem(row)
{
    public int N, Images = row.I("images");
    public double A = row.N("a"), B = row["b"]?.Num() ?? row.N("a");
    public double Think = row["think"]?.Num() ?? 0, Wait = row["wait"]?.Num() ?? 0;
    public string Name = row.S("name"), Src = row.S("src"), Out = row.S("out"), Typ = "", Found = "";
    public bool Also;
    public AuditStep? Step;
    public List<AuditShell> Shells = [];
    public List<AuditPatch> Patches = [];
}

public sealed class AuditStep(JsonObject row) : AuditItem(row)
{
    public string Kind = row.S("kind"), Typ = "", Content = "", Trigger = "";
    public double T = row.N("t");
    public long Input = (long)row.N("input"), Output = (long)row.N("output"), Cached = (long)row.N("cached"), Reasoning = (long)row.N("reasoning");
    public long Added, Carried;
    public int Images;
    public bool Also, AfterLook;
    public List<AuditCall> Calls = [];
}

public class AuditTrace
{
    public List<AuditRound> Rounds = [];
    public List<AuditCall> Calls = [];
    public List<AuditStep> Steps = [];
    public List<AuditPatch> Patches = [];
    public List<AuditShell> Shells = [];
    public List<AuditFold> Folds = [];
    public List<AuditNote> Asks = [], Notes = [];
    public List<(double T,double Use)> Meter = [];

    public static AuditTrace Read(JsonObject row)
    {
        var trace = new AuditTrace
        {
            Rounds = [..row.A("rounds").Select(x => new AuditRound(x.Obj()))],
            Calls = [..row.A("calls").Select(x => new AuditCall(x.Obj()))],
            Steps = [..row.A("steps").Select(x => new AuditStep(x.Obj()))],
            Shells = [..row.A("shells").Select(x => new AuditShell(x.Obj()))],
            Patches = [..row.A("patches").Select(x => new AuditPatch(x.Obj()))],
            Asks = [..row.A("asks").Select(x => new AuditNote(x.Obj()))],
            Notes = [..row.A("notes").Select(x => new AuditNote(x.Obj()))],
            Folds = [..row.A("folds").Select(x => new AuditFold(x.Obj()))],
            Meter = [..row.A("meter").Where(x => x![1].IsNumber()).Select(x => (x![0].Num(),x[1].Num()))]
        };
        foreach (var (node,step) in row.A("steps").Zip(trace.Steps))
            foreach (var call in node.Obj().A("calls")) step.Calls.Add(trace.Calls[call.Int()]);
        foreach (var (node,call) in row.A("calls").Zip(trace.Calls))
            if (node!["step"] is JsonNode index) call.Step = trace.Steps[index.Int()];
        return trace;
    }

    public void Append(AuditTrace other)
    {
        int shift = Rounds.Count;
        void Join<T>(List<T> here,List<T> next) where T : AuditItem
        {
            foreach (var x in next) x.Round += shift;
            here.AddRange(next);
        }
        Join(Calls,other.Calls);
        Join(Steps,other.Steps);
        Join(Patches,other.Patches);
        Join(Shells,other.Shells);
        Join(Folds,other.Folds);
        Join(Asks,other.Asks);
        Join(Notes,other.Notes);
        Rounds.AddRange(other.Rounds);
        Meter.AddRange(other.Meter);
    }

    public void Trim(int keep)
    {
        Rounds.RemoveRange(keep,Rounds.Count-keep);
        bool Remove(AuditItem x) => x.Round < 1 || x.Round > keep;
        Calls.RemoveAll(Remove);
        Steps.RemoveAll(Remove);
        Shells.RemoveAll(Remove);
        Patches.RemoveAll(Remove);
        Folds.RemoveAll(Remove);
        Asks.RemoveAll(Remove);
        Notes.RemoveAll(Remove);
    }
}

public sealed class AuditSpell
{
    public double A,B,Secs,Thinking;
    public Dictionary<string,double> Wait = [], Ran = [];
    public List<AuditStep> Steps = [], During = [];
    public List<AuditCall> Calls = [];
    public List<AuditJob> Jobs = [];
}

public sealed class AuditFilm(int n,string folder) : AuditTrace
{
    public readonly int N = n;
    public readonly string Folder = folder;
    public string[] Goose = [], Models = [];
    public List<(string Id,string Backend,string Path)> Threads = [];
    public List<AuditJob> Jobs = [], Outside = [], Copies = [], Extra = [];
    public List<AuditCheck> Verified = [];
    public List<(string Group,double Start,double End)> Timed = [];
    public int Said, Later;
    public bool Released;
    public double A,B,Active,Cost;
    public AuditSpell Time = new();
    public Dictionary<string,AuditSpell> Phases = [];
    public string Title = "", Sha = "";
    public double? Seconds;
    public AuditCode.Report Code = null!;
    public AuditCode.Direction Cast = null!;
    public List<AuditCall> Edits = [], Inline = [], Directing = [];
    public JsonObject Facts = new();
}

public sealed record AuditBatch(int[] Parts,List<AuditFilm> Films,Dictionary<int,string> Lost,Dictionary<int,List<AuditJob>> Near);
