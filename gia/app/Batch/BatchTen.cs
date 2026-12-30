using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchPlans;

namespace Gia;

/// Reserve ten numbers and commission one checked plan before starting the usual supervisor.
public sealed class BatchTen(BatchStore store)
{
    readonly BatchPlans plans=new(store);
    readonly BatchServices services=new(store);
    public const string Contract="ten-v2";
    public const string Model="gpt-6.3-astra",Provider="codex-acp";

    public JsonObject Budget()
    {
        var settings=store.Knobs.O("batch");
        int parallel=Math.Min(5,Math.Min(settings.I("films_at_once"),store.Context.Settings.Number("batch.capacity",5)));
        int tries=Math.Min(2,settings.I("tries"));
        double hours=Math.Min(3,settings.N("film_hours"));
        if (parallel<1 || tries<1 || hours<=0) throw new Failure("No film capacity or attempt budget.");
        return Data.Object(new {parallel,tries,hours,elapsed_hours=12,film_calls=4,batch_calls=41,planner_seconds=1200,
            credits="unknown",usage="session cap, token and spend meters unavailable",provider=Provider,model=Model});
    }

    public void Begin(string name,string? request,List<string> lines,Action flush,bool dry=false)
    {
        int[] parts=Parse(name);
        if (parts.Length!=10) throw Failure.Usage("Give exactly ten distinct episode numbers.");
        var settings=Budget();
        if (dry)
        {
            lines.Add(settings.ToJsonString());
            BatchReference.Pin(store.Context.Home);
            Repository.RequireSharedBaseline(store.Context);
            plans.Claim(parts,name);
            lines.Add("Read-only preflight passed. Nothing reserved.");
            return;
        }
        using var guard=store.Lock("prepare");
        var batch=plans.Load(name);
        if (batch==null || batch.S("state")=="planning")
        {
            Repository.RequireSharedBaseline(store.Context);
            if (plans.Everything().Any(b=>new BatchRunner(store).Running(b.S("name"))))
                throw new Failure("Another supervisor has the film slots.");
        }
        if (batch==null)
        {
            var pins=BatchReference.Pin(store.Context.Home);
            var rules=plans.Guides();
            foreach (string guide in new[]{"MASTER","CONTRACT","Story","WRITING","Brief"})
                if (!rules.ContainsKey($"guides/{guide}.md")) throw new Failure($"Missing guides/{guide}.md");
            var budget=Budget();
            int count=plans.Claim(parts,name).Values.Count(s=>s=="free");
            batch=plans.Prepare(parts,count==10 ? "7/2/1" : null).Batch;
            batch["contract"]=Contract;
            batch["rules"]=rules;
            batch["reference"]=pins;
            batch["budget"]=budget;
            batch["request"]=request ?? "";
            new BatchLedger(store).Snapshot(batch);
            batch["deadline"]=store.Now.AddHours(budget.I("elapsed_hours")).ToUnixTimeSeconds();
            foreach (int n in parts)
            {
                var mine=batch.O("episodes").O(n.ToString());
                mine["primary"]=true;
                var locked=new JsonObject();
                foreach (string path in new[]{plans.Script(n),plans.Brief(n)}.Where(Written))
                    locked[Path.GetFileName(path)]=Files.Sha(path);
                mine["locked"]=locked;
            }
            plans.Save(batch);
        }
        if (batch.S("contract")!=Contract || request!=null && request!=batch.S("request"))
            throw new Failure("A different request already holds this batch. Read its status.");
        BatchReference.Current(batch,plans,store.Context.Home);
        lines.Add(BatchReference.Describe(batch.O("reference")));
        lines.Add(batch.O("budget").ToJsonString());
        flush();
        if (batch.S("state")=="planning")
        {
            string path=plans.Home(name,Plan);
            if (Files.Digest(File.ReadAllText(path).ReplaceLineEndings("\n"))==batch.S("empty_plan"))
                PlanOnce(batch,path);
            batch=plans.Check(name);
        }
        new BatchRunner(store).Start(name);
        lines.Add($"Batch {name}. Use gia batch status {name}.");
    }

    void PlanOnce(JsonObject batch,string path)
    {
        string name=batch.S("name");
        string output=plans.Home(name,"producer.txt");
        if (batch["producer"]==null)
        {
            string id="Plan "+name+" "+Guid.NewGuid().ToString("N");
            batch["producer"]=Data.Object(new {id,at=BatchStore.Iso(store.Now)});
            plans.Save(batch);
            string prompt=$"""
                Plan {store.Name} {name} in this studio. {BatchReference.Rules}
                Read guides/MASTER.md and guides/CONTRACT.md. Return only the completed TOML from {path}.
                Read the local brief {plans.Home(name,BatchPages.Brief)} for story history only. Never sign in or collect data.
                Use only this current advice: {batch.A("lessons").ToJsonString()}
                Optional mechanisms by ID: {batch.O("ideas").ToJsonString()}. Use idea = "ID" once at most or omit it.
                Invent new situations and dialogue. Never open private collections or reuse outside material.
                Follow the field definitions in guides/PRODUCING.md. Do not edit files, start chats or make films.
                Keep the assigned lanes. Leave owner scripts and briefs alone. For each new film give direction in 12–90 words,
                naming situation, who wants what and the comic trouble. Include separate opening and payoff ideas in their fields.
                Make them different from earlier stories and each other. Give a specific private why. Test at most one question across the batch.
                Copy only direct requests into wish. Owner request follows as JSON: {batch["request"]!.ToJsonString()}
                """;
            var info=services.Chat.Start(store.Context,Provider,Model,id,prompt);
            int code=services.Logged(info,batch.O("budget").I("planner_seconds"),output,plans.Home(name,"producer.err"));
            batch.O("producer")["code"]=code;
            plans.Save(batch);
        }
        if (batch.O("producer").I("code",-1)!=0 || !Written(output))
            throw new Failure("Planning interrupted. Inspect the saved producer attempt before any new spend.");
        string text=File.ReadAllText(output).Trim();
        if (text.StartsWith("```toml") && text.EndsWith("```")) text=text[7..^3].Trim();
        store.Write(path,text+"\n");
    }

    public void Revise(int[] parts,string notes)
    {
        using var guard=store.Lock("prepare");
        var batch=plans.Everything().LastOrDefault(b=>b.S("contract")==Contract && parts.All(n=>b.O("episodes").ContainsKey(n.ToString())))
            ?? throw new Failure("Choose parts from one ten-film batch.");
        string name=batch.S("name");
        var runner=new BatchRunner(store);
        if (runner.Running(name)) throw new Failure("Pause the batch before editing a checked cut.");
        var path=Files.Inside(store.Context.Home,Path.GetFullPath(notes));
        if (!Written(path)) throw new Failure("Give a local file with the owner's notes.");
        var messages=parts.Length==1 ? Data.Object(new Dictionary<string,string>{{parts[0].ToString(),File.ReadAllText(path)}}) : BatchStore.Read(path).Obj();
        bool changed=false;
        foreach (int n in parts)
        {
            var mine=batch.O("episodes").O(n.ToString());
            string text=messages.S(n.ToString()).Trim();
            if (text=="") throw new Failure($"Missing note for Part {n}.");
            string id=Files.Digest(text);
            var history=(mine["revisions"]??=new JsonObject()).Obj();
            if (history.ContainsKey(id)) continue;
            if (mine["finished"]==null || BatchFilm.Master(store.Context,n)!=null) throw new Failure($"Part {n} needs an unreleased checked cut.");
            history[id]=Data.Object(new {text,at=BatchStore.Iso(store.Now),before=mine["finished"]});
            mine["revision"]=id;
            mine.Remove("finished");
            changed=true;
        }
        if (!changed) return;
        batch["state"]="started";
        plans.Save(batch);
        runner.Start(name);
    }
}
