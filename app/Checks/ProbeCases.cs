using CsCheck;
using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// A failed property and the smallest input that still reproduces it.
public sealed class FailedCase(string name,JsonNode value,Exception cause) :
    Failure($"property={name} case={value.ToJsonString(Files.Json)} {cause.GetType().Name} {Location(cause)}{cause.Message}")
{
    public string Property { get; } = name;
    public JsonNode Value { get; } = value.DeepClone();
    public Exception Problem { get; } = cause;

    static string Location(Exception cause)
    {
        var source = new StackTrace(cause,true).GetFrames().FirstOrDefault(x => x.GetFileName() != null);
        return source == null ? "" : $"{Path.GetFileName(source.GetFileName())}:{source.GetFileLineNumber()} ";
    }
}

/// Deterministic generated probes, mandatory boundary cases and isolated replay.
public sealed class ProbeCases
{
    readonly string file;
    public bool Replay { get; }
    public bool Deep { get; }
    public JsonObject Saved { get; }
    public HashSet<string> Ran { get; } = [];
    public Dictionary<string,int> Boundary { get; } = [];
    public int Count { get; private set; }

    public ProbeCases(string path,bool deep=false,bool replay=false)
    {
        file = path;
        Deep = deep;
        Replay = replay;
        Saved = File.Exists(file) ? Files.Load(file).Obj() : [];
        if (Replay && Saved.Count == 0) throw new Failure("No saved counterexamples");
    }

    public void Save(string name,JsonNode value)
    {
        Saved[name] = value.DeepClone();
        Files.Save(file,Saved);
    }

    /// Retry obsolete frame examples at a legal edge without overwriting their old values.
    public void FitFrames(int n)
    {
        foreach (string name in new[] { "render","render.frame","scene.frame","direct.frame","direct.readback" })
            if (Saved[name].IsInt() && Saved.I(name) >= n)
                Boundary[name] = Math.Max(0,n-(name == "direct.readback" ? 4 : 1));
    }

    public void Complete()
    {
        if (!Replay) return;
        var missing = Saved.Keys().Except(Ran).Where(k => k != "render").Order().ToArray();
        if (missing.Length > 0) throw new Failure("Unknown replay properties=" + string.Join(", ",missing));
    }

    public void Frames(string name,int low,int high,Action<int> test,int budget=32,IEnumerable<int>? required=null,bool external=false)
    {
        if (high < low) throw new Failure($"Invalid range {low}..{high} for {name}");
        Generate(name,Gen.Int[low,high].Select(x => (JsonNode)x),v => test(v.Int()),budget,
            required?.Select(x => (JsonNode)x),external,low,high,null);
    }

    public void Sample(string name,IList<JsonNode> values,Action<JsonNode> test,int budget=32,IEnumerable<JsonNode>? required=null)
    {
        if (values.Count < 1) throw new Failure($"{name} needs at least one case");
        Generate(name,Gen.Int[0,values.Count-1].Select(i => values[i]),test,budget,required,false,null,null,values);
    }

    public void Property(string name,Gen<JsonNode> strategy,Action<JsonNode> test,int budget=32,
        IEnumerable<JsonNode>? required=null,bool external=false) =>
        Generate(name,strategy,test,budget,required,external,null,null,null);

    void Generate(string name,Gen<JsonNode> strategy,Action<JsonNode> test,int budget,IEnumerable<JsonNode>? required,
                  bool external,int? low,int? high,IList<JsonNode>? values)
    {
        if (name == "render" || !Ran.Add(name)) throw new Failure($"Duplicate or reserved property={name}");
        if (budget < 1) throw new Failure($"Missing budget for property={name}");
        var pending = new Dictionary<string,JsonNode>();
        if (!Replay && required != null) foreach (var value in required) pending[value.ToJsonString()] = value;
        FailedCase? Try(JsonNode value)
        {
            Count++;
            pending.Remove(value.ToJsonString());
            try { test(value.DeepClone()); return null; }
            catch (Exception e) when (e is not OperationCanceledException) { return new FailedCase(name,value,e); }
        }

        if (Saved[name] is { } old && Try(Boundary.TryGetValue(name,out int edge) ? (JsonNode)edge : old) is { } saved)
            throw saved;
        if (Replay) return;

        var seed = Convert.FromHexString(Files.Digest(name));
        var random = new PCG(BitConverter.ToUInt32(seed,0),BitConverter.ToUInt64(seed,4));
        int limit = checked((Deep ? 4 : 1)*budget);
        var seen = new HashSet<string>();
        void Check(JsonNode value,Size? size)
        {
            if (!seen.Add(value.ToJsonString())) return;
            if (Try(value) is not { } failed) return;
            if (!external && size != null)
            {
                if (low.HasValue)
                {
                    int first = low.Value, end = value.Int();
                    while (first < end)
                    {
                        int mid = (int)(first+((long)end-first)/2);
                        if (Try(mid) is { } less) { end = mid; failed = less; }
                        else first = mid+1;
                    }
                }
                else if (values != null)
                {
                    foreach (var smaller in values)
                    {
                        if (JsonNode.DeepEquals(smaller,value)) break;
                        if (Try(smaller) is { } less) { failed = less; break; }
                    }
                }
                else
                {
                    for (int i=0; i<Math.Max(128,limit); i++)
                    {
                        var candidate = strategy.Generate(random,size,out var smaller);
                        if (candidate == null || !Size.IsLessThan(smaller,size) || !seen.Add(candidate.ToJsonString())) continue;
                        if (Try(candidate) is { } less) { failed = less; size = smaller; }
                    }
                }
                if (Try(failed.Value) == null) throw new Failure("Unsteady check, the same case failed and then passed: "+failed.Message);
            }
            Save(name,failed.Value);
            throw failed;
        }

        if (low is int begin && high is int finish)
        {
            Check(begin,new Size(0));
            if (limit > 1) Check(finish,new Size((ulong)((long)finish-begin)));
        }
        long possible = values?.Count ?? (high.HasValue ? (long)high.Value-low!.Value+1 : long.MaxValue);
        for (int i=0; i<limit*10L && seen.Count < limit && seen.Count < possible; i++)
        {
            var sample = strategy.Generate(random,null,out var size);
            Check(sample,size);
        }
        foreach (var item in pending.Values.ToArray()) Check(item,null);
    }
}
