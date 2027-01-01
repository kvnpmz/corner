using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;
using static Gia.Repository;
namespace Gia;

/// Advance approval, promotion, verification, card and local delivery for one exact candidate.
public sealed class ReleaseSteps(Context ctx,int n,string sha,Func<Context,JsonObject> proof,Action<string>? reached=null)
{
    public static readonly string[] Order = ["approve","promote","verify","card","deliver"];
    readonly Result result = new() { Episode = n };
    readonly Delivery delivery = new(ctx,n,sha,reached);
    JsonObject state = new();
    string StateFile => Record(ctx,n,"state.json");
    string Draft => Part(ctx,n,"card.md");
    JsonObject Step(string name) => state.O("steps").O(name);
    bool Done(string name) => Step(name).S("status") == "ok";

    public static JsonObject Read(Context ctx,int n)
    {
        string path = Record(ctx,n,"state.json");
        var state = Path.Exists(path) ? Ratchet.Read(path) : Data.Object(new { episode = n,steps = new {} });
        Insist(state.I("episode") == n && state["steps"] is JsonObject,"release state belongs to a different film");
        return state;
    }

    void Mark(string step,object facts)
    {
        var entry = Data.Object(facts);
        entry["status"] = "ok";
        entry["at"] = Stamp();
        state.O("steps")[step] = entry;
        state["updated"] = entry.S("at");
        Write(ctx,StateFile,Text(state),replace:true,readOnly:true);
        reached?.Invoke(step);
    }

    static void Named(string sha) =>
        Insist(sha.Length == 64 && sha.All(char.IsAsciiHexDigitLower),"--sha must be 64 lowercase hex characters");

    JsonObject Current()
    {
        var index = proof(ctx);
        Insist(index.S("sha256") == sha,"verification belongs to another movie");
        return index;
    }

    void Match()
    {
        string name = Relative(ctx,Candidate(ctx,n));
        Insist(CandidateSidecar.Read(n,Ratchet.Local(Sidecar(ctx,n))) == sha,
            "candidate.sha256 must name the approved SHA and "+name);
        Insist(Files.Sha(Ratchet.Local(Candidate(ctx,n))) == sha,"the candidate is not the approved one");
    }

    void Original()
    {
        Insist(Step("approve").S("approved_sha256") == sha,"approve this exact SHA before promotion");
        Insist(Packet.Notes(ctx,sha).Length != 0,"restore the review notes for the approved movie");
    }

    void Approve(bool dry)
    {
        Match();
        Current();
        Packet.Insist(ctx,n,sha);
        ReleaseAuthority.CheckBatch(ctx,n,sha);
        string source = Revision(ctx,n);
        result.Note($"APPROVE {sha[..12]} matches candidate, sidecar, committed sources and review");
        if (dry) result.Note("PLAN record the approval");
        else Mark("approve",new { approved_sha256 = sha,sidecar_sha256 = sha,candidate_sha256 = sha,
            candidate_bytes = new FileInfo(Candidate(ctx,n)).Length,commit = source });
    }

    JsonObject CheckApproval()
    {
        Original();
        var approval = Ratchet.Read(Approval(ctx,n));
        Insist(approval.I("episode") == n && approval.S("approved_sha256") == sha && approval.S("candidate_sha256") == sha &&
            approval.S("candidate_sidecar_sha256") == Files.Sha(Ratchet.Local(Sidecar(ctx,n))) &&
            approval.S("commit") == Step("approve").S("commit"),"approval differs from the verified candidate");
        return approval;
    }

    void Promote(bool dry)
    {
        Match();
        if (!dry)
        {
            Original();
            Current();
        }
        string source = Revision(ctx,n,Done("approve") ? Step("approve").S("commit") : null);
        string engine = Work(ctx,n,"checks/candidate-engine.json");
        if (Path.Exists(engine))
            Insist(JsonNode.DeepEquals(Ratchet.Read(engine),RenderCut.Hashes(ctx)),"engine sources changed after the candidate");
        result.Note($"PROMOTE {Relative(ctx,Candidate(ctx,n))} {sha[..12]}");
        if (dry) return;
        var approval = Data.Object(new { episode = n,approved_sha256 = sha,candidate_sha256 = sha,
            candidate_sidecar_sha256 = Files.Sha(Sidecar(ctx,n)),commit = source });
        string path = Approval(ctx,n);
        if (Path.Exists(path)) Insist(JsonNode.DeepEquals(approval,Ratchet.Read(path)),"existing approval differs from the release");
        else Write(ctx,path,Text(approval),readOnly:true);
        Mark("promote",new { master_sha256 = sha });
    }

    void Verify(bool dry)
    {
        Match();
        if (dry)
        {
            result.Note("PLAN validate the approved SHA and candidate verification evidence");
            return;
        }
        var index = Current();
        Revision(ctx,n,CheckApproval().S("commit"));
        string[] passed = index.A("passed").Strings();
        var extra = Verification.Extra(ctx).Where(row => row.Required).ToArray();
        foreach (var item in extra) Insist(!item.Missing,"missing required review "+item.Name);
        string[] required = [..Contracts.ReleaseChecks,..extra.Select(row => "review-"+row.Name)];
        foreach (string name in required)
            if (!passed.Contains(name)) throw new Failure("missing candidate check "+name);
        var (checks,render) = Ratchet.CandidateRecord(ctx,n);
        var (_,errors) = Ratchet.Measure(checks,render,n);
        Insist(errors.Length == 0,"candidate failed "+string.Join(", ",errors));
        var rows = new JsonArray();
        foreach (string key in new[] { "approval","checker" }.Concat(required).Concat(passed.Where(s =>
            s.StartsWith("review-",StringComparison.Ordinal) && !required.Contains(s))))
        {
            string name = key switch { "video-normal" => "preflight-normal","video-deep" => "preflight-deep",_ => key };
            rows.Add(Data.Object(new { name,status = "PASS",detail = "candidate verified "+index.S("verified") }));
        }
        string path = Work(ctx,n,"checks/master.json");
        var data = Data.Object(new { file = Relative(ctx,Candidate(ctx,n)),sha256 = sha,status = "pass",checks = rows,at = Stamp(),
            frames = checks.I("frames"),fps = "30/1",width = 720,height = 1280,duration_seconds = checks.N("duration_seconds") });
        Write(ctx,path,Text(data),replace:true);
        result.Note($"VERIFY reused {rows.Count-2} candidate checks on {sha}");
        Mark("verify",new { master_sha256 = sha,checks = rows.Count });
    }

    void Fill(bool dry)
    {
        string commit = dry ? "the approved commit" : CheckApproval().S("commit");
        string[] wrong = Card.Problems(ctx,n);
        Insist(wrong.Length == 0,"the film card needs attention: "+string.Join(". ",wrong));
        string text = File.ReadAllText(Ratchet.Local(Draft));
        string final = Card.Final(ctx,text,n,Card.MovieFacts(ctx,n,sha,commit));
        if (!dry && final != text) Write(ctx,Draft,final,replace:true);
    }

    void Publish(bool dry)
    {
        if (dry)
        {
            result.Note("PLAN deliver the approved film with its card and checks");
            return;
        }
        using var change = Locks.Take(ctx,"release",-1);
        Match();
        Insist(Step("verify").S("master_sha256") == sha && Done("verify"),"delivery needs the verified approval");
        Fill(false);
        Current();
        delivery.Publish(Step("verify"));
        Delivered();
    }

    /// Leave one plain copy for the owner to post and delete. A problem with it never holds up the release.
    string ForPosting()
    {
        string name = $"to-post/part{n}.mp4";
        try
        {
            string target = ctx.PathTo(name),folder = Path.GetDirectoryName(target)!;
            Ensure(ctx,folder);
            string temp = Files.Inside(folder,"."+Path.GetRandomFileName());
            try
            {
                File.Copy(Master(ctx,n),temp);
                Insist(Files.Sha(temp) == sha,"the copy differs from the released film");
                Files.Own(temp,folder);
                File.Move(temp,target,true);
            }
            finally { File.Delete(temp); }
            result.Artifacts["to_post"] = target;
            return "TO POST "+name;
        }
        catch (Exception error) when (error is Failure or IOException or UnauthorizedAccessException)
        {
            return $"WARN Part {n} is released, but {name} could not be written. {error.Message}";
        }
    }

    void Delivered()
    {
        string? copy = null;
        if (!Done("deliver"))
        {
            copy = ForPosting();
            Mark("deliver",new { master_sha256 = sha });
        }
        result.Data["step"] = "deliver";
        result.Data["film"] = Relative(ctx,Master(ctx,n));
        result.Artifacts["master"] = Master(ctx,n);
        result.Note($"DELIVERED {Relative(ctx,Master(ctx,n))} {sha}");
        result.Note("ARCHIVED "+Relative(ctx,ctx.Film));
        if (copy != null) result.Note(copy);
    }

    public Result Execute(string? from=null,string? until=null,bool dry=false,string? scratch=null)
    {
        Insist(ctx.Episode == n,"select the film before releasing it");
        Named(sha);
        if (from != null && !Order.Contains(from) || until != null && !Order.Contains(until))
            throw Failure.Usage("choose approve, promote, verify, card or deliver");
        using var claim = dry ? null : Locks.Film(ctx,n);
        state = Read(ctx,n);
        var entry = Last(ctx,n);
        if (entry != null && entry.S("step") != "withdrawn")
        {
            Insist(!dry,"delivery incomplete, resume with the same SHA");
            using var change = Locks.Take(ctx,"release",-1);
            if (delivery.Resume(entry,Step("verify")))
            {
                Delivered();
                return result;
            }
        }
        Insist(!Path.Exists(Master(ctx,n)),"already released");
        Contracts.Validate(ctx,n);
        if (Done("approve")) Original();
        string first = from ?? Order.FirstOrDefault(s => !Done(s)) ?? throw Failure.Refuse("already released");
        foreach (var step in Order.SkipWhile(s => s != first))
        {
            if (until != null && Array.IndexOf(Order,step) > Array.IndexOf(Order,until)) break;
            ctx.ReleaseStep = step;
            result.Data["step"] = step;
            result.LastSection = result.Summary.Count;
            string? log = dry ? null : Record(ctx,n,"logs/"+Stamp().Replace(":","")+"-"+step+".log");
            if (dry && scratch != null) log = Files.Inside(ctx.PathTo(scratch),$"release-{n}-{step}-{Path.GetRandomFileName()}.log");
            int start = result.Summary.Count;
            try
            {
                switch (step)
                {
                    case "approve": Approve(dry); break;
                    case "promote": Promote(dry); break;
                    case "verify": Verify(dry); break;
                    case "card":
                        Fill(dry);
                        result.Note((dry ? "PLAN add movie facts to " : "CARD ")+Relative(ctx,Draft));
                        if (!dry) Mark("card",new {});
                        break;
                    case "deliver": Publish(dry); break;
                }
            }
            catch (Exception error) when (error is Failure or IOException or UnauthorizedAccessException)
            {
                if (log != null) Write(ctx,log,"ERROR "+error.Message+"\n",replace:true);
                if (error is Failure) throw;
                throw Failure.Refuse(error.Message);
            }
            if (log != null)
            {
                Write(ctx,log,string.Join('\n',result.Summary.Skip(start))+"\n",replace:true);
                result.Log = Relative(ctx,log);
            }
        }
        if (result.Summary.Count == 0)
        {
            result.Data["step"] = until ?? first;
            result.Note("nothing to do");
        }
        return result;
    }

    public Result Withdraw()
    {
        Named(sha);
        using var owner = Locks.Film(ctx,n);
        using var change = Locks.Take(ctx,"release",-1);
        string kept = delivery.Withdraw();
        result.Data["kept"] = kept;
        return result.Note($"WITHDRAWN approval of {sha} for Part {n}").Note("KEPT "+kept)
            .Note("Every movie of this part needs a new yes from the owner").Suggest($"gia status {n}");
    }
}
