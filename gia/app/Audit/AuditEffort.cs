using System.Text.RegularExpressions;
using AuditRow = (string Label,System.Func<Gia.AuditFilm,string> Cell);

namespace Gia;

public static partial class AuditReport
{
    static string Looking(List<AuditFilm> fs)
    {
        static string Cell(AuditFilm f,string found)
        {
            bool Look(AuditCall c) => c.Typ=="look" && c.Found==found;
            var after=f.Steps.Zip(f.Steps.Skip(1)).Where(pair=>pair.First.Calls.Any(Look)).Select(pair=>pair.Second);
            return $"{f.Calls.Count(Look)} · {Big(Input(after))}";
        }
        return Side("Pure looks · input of the step after them",fs,[
            ..Each(Looks,Cell),("**All pure looks**",f=>$"**{f.Facts["looks"]} · {Big(f.Facts.N("look_input"))}**"),
            ("Of them, back within 5 s with the job still running",f=>f.Calls.Count(c=>c.Typ=="look" && c.Found=="running" && c.Wait<5).ToString()),
            ("Work that also looked",f=>Told(f,"{carried_looks}"))
        ]);
    }

    static string Responding(List<AuditFilm> fs) => Side("What each step was answering, input",fs,Each(Triggers,(f,kinds)=>
        Part(Input(f.Steps.Where(s=>kinds.Split(' ').Contains(s.Trigger.Length>0 ? s.Trigger : "-"))),f.Facts.N("input"))));

    static string Repeated(List<AuditFilm> fs)
    {
        static string Size(AuditFilm f,double t) => f.Steps.FirstOrDefault(s=>s.T>=t) is AuditStep s ? $"{s.Input/1e3:F0}k" : "—";
        static string Around(AuditFilm f,string kind) => First(f,kind) is AuditJob j ? $"{Size(f,j.A)} / {Size(f,j.B)}" : "—";
        return Side("What filled the conversation, tokens × steps that carried them",fs,[
            ..Each(Carried,(f,kinds)=>Part(f.Steps.Where(s=>kinds.Split(' ').Contains(s.Content)).Sum(s=>s.Carried),f.Steps.Sum(s=>s.Carried))),
            ("**All carried**",f=>$"**{Big(f.Steps.Sum(s=>s.Carried))}**"),
            ("Of it, reads in the first 20 steps",f=>Big(f.Steps.Take(20).Where(s=>s.Content=="read").Sum(s=>s.Carried))),
            ("Tokens added once / per active minute",f=>$"{Big(f.Steps.Sum(s=>s.Added))} / {Ratio(f.Steps.Sum(s=>s.Added),f.Active)*60:N0}"),
            ("Context when the first voice job began / ended",f=>Around(f,"voices")),
            ("Context when the first draft began / ended",f=>Around(f,"workprint")),
            ("First step after each pause, input / uncached",f=>Listed(f.Rounds.Skip(1).SelectMany(r=>r.Time.Steps.Take(1))
                .Select(s=>$"{s.Input/1e3:F0}k / {(s.Input-s.Cached)/1e3:F1}k")))
        ]);
    }

    static string Calls(List<AuditFilm> fs) => Side("Calls by main purpose",fs,[
        ..Each(Purposes,(f,kind)=>f.Calls.Count(c=>c.Typ==kind).ToString()),
        ("Shell commands / ended with an error",f=>$"{f.Shells.Count} / {f.Shells.Count(s=>s.Rc!=0)}")
    ]);

    static string Hooks(AuditCode code,List<AuditFilm> fs) => Side("Counted lines in the engine's hooks",fs,Each(AuditCode.Hooks,(f,names)=>
    {
        var hit=code.Functions(f.Folder,f.N).Where(x=>names.Split(' ').Contains(x.Name)).ToList();
        return hit.Count>0 ? $"{hit.Sum(x=>x.Size)} ({Listed(hit.Select(x=>x.Name).Distinct())})" : "0";
    }));

    static string Code(List<AuditFilm> fs)
    {
        static string Size(AuditFilm f,string why)
        {
            int all=f.Code.Purposes.GetValueOrDefault(why),fresh=f.Code.Fresh.GetValueOrDefault(why);
            return fresh<all ? $"{all}, {fresh} new" : all.ToString();
        }
        bool lua=fs.Any(f=>f.Code.Lua>0);
        return Side("Own code, counted lines",fs,[
            ("Files / physical lines",f=>$"{f.Code.Files.Count} / {f.Code.Physical:N0}"),
            (lua ? "**Counted lines, Lua or Python + shader files**" : "**Counted lines, Python + shader files**",
                f=>$"**{f.Code.Python+f.Code.Lua} + {f.Code.Shader}**"),
            ("Of them, also in an earlier film",f=>f.Code.Copied==0 ? "0" :
                $"{f.Code.Copied} ({Listed(f.Code.Sources.Keys.Order(StringComparer.Ordinal).Select(k=>"Part "+Regex.Replace(k,"^part","")))})"),
            ..Each([..AuditCode.Purposes.Select(why=>("Estimate: "+why,why))],Size)
        ]);
    }

    static string Largest(Context ctx,List<AuditFilm> fs)
    {
        string Piece(AuditFilm f,AuditCode.Block b)
        {
            string file=Path.GetRelativePath(ctx.PathTo("benchmarks"),Path.Combine(f.Folder,b.File));
            return $"Part {f.N} [{b.Fresh}]({file}#L{b.A})";
        }
        var pieces=from f in fs from block in f.Code.Blocks where block.Fresh>0 && block.Why!="scenery and props"
            group (Film:f,Block:block) by block.Name;
        var rows=pieces.OrderByDescending(g=>g.Sum(x=>x.Block.Fresh)).ThenBy(g=>g.Key,StringComparer.Ordinal).Take(8).Select(g=>new[]
        {
            $"`{g.Key}`",g.Sum(x=>x.Block.Fresh).ToString(),string.Join(" · ",g.Select(x=>Piece(x.Film,x.Block))),
            Listed(g.Select(x=>x.Block.Why).Distinct().Order(StringComparer.Ordinal)),"WRITE"
        }).ToList();
        return rows.Count>0 ? Table(["Piece","New lines","Where","Estimated purpose","Verdict"],rows) : "Nothing in this batch.";
    }

    static string Evidence(AuditFilm f)
    {
        static string Ran(AuditCall c,int width=420)
        {
            string shells=string.Join(" ;; ",c.Shells.Select(s=>Regex.Replace(s.Cmd,@"export PATH=[^;]+;|cd /workspace/(?:(?:archive/python-corner/)?corner|(?:test/)?gia)\s*(?:;|&&)","")+
                (s.Rc==0 ? "" : $" [exit {s.Rc}]")));
            var files=c.Patches.SelectMany(p=>p.Files).Select(Path.GetFileName).Distinct().Order(StringComparer.Ordinal).ToArray();
            return Cut((files.Length>0 ? $"patch {string.Join(", ",files)} " : "")+(shells.Length>0 || files.Length>0 ? shells : c.Src),width);
        }
        static string Call(AuditCall c)
        {
            double size=(c.Step?.Input ?? 0)/1e3;
            string kind=c.Typ+(c.Also ? "+look" : "")+(c.Images==0 ? "" : $" {c.Images} img");
            return $"{c.N,4} {c.Think,6:F1} {c.Wait,6:F1} {size,4:F0}k {c.Step?.Output ?? 0,5} {kind} | {Ran(c)}";
        }
        static string Job(AuditJob j)
        {
            string took=$"{j.Secs:F0} s"+(j.Queued==0 ? "" : $" after {j.Queued:F0} s queued");
            string reason=Cut(Audit.Reason(j),300);
            string stages=j.Stages.Count==0 ? "" : "{"+string.Join(", ",j.Stages.Select(k=>$"'{k.Key}': {k.Value}"))+"}";
            return $"JOB {j.Kind} until {At(j.B,"HH:mm:ss")}, {took}, {(reason.Length==0 ? "pass" : reason)} {stages} {j.Log}";
        }
        List<(double T,string Text)> rows=[];
        rows.AddRange(f.Asks.Select(x=>(x.T,"YOU "+Cut(x.Text,900))));
        rows.AddRange(f.Notes.Select(x=>(x.T,"AGENT "+Cut(x.Text,500))));
        rows.AddRange(f.Rounds.Select(x=>(x.B,"REPLY "+Cut(x.Reply,900))));
        rows.AddRange(f.Folds.Select(x=>(x.A,$"COMPACTION {x.B-x.A:F0} s")));
        rows.AddRange(f.Jobs.Select(x=>(x.A,Job(x))));
        rows.AddRange(f.Calls.Select(x=>(x.A,Call(x))));
        List<(double T,string Text)> text=[..f.Rounds.Select(r=>(r.A-.002,$"\n== Round {r.N}, {Called(f,r)}, {Mins(r.Secs)} min"))];
        text.AddRange(rows.Select(x=>(x.T,$"{At(x.T,"HH:mm:ss")} {x.Text}")));
        string[] lines=[
            $"Part {f.N} · {f.Title} · {Mins(f.Active)} active min · {Listed(f.Threads.Select(t=>t.Backend+" "+t.Id))}",
            "Calls: clock, number, seconds of thinking before it, seconds it took, context, output tokens, main purpose | what ran",
            ..text.OrderBy(x=>x.T).Select(x=>x.Text),"\n== Longest thinking",
            ..f.Calls.OrderByDescending(c=>c.Think).Take(12).Select(c=>$"call {c.N}, {c.Think:F0} s, {c.Typ} | {Ran(c,200)}"),
            "\n== Carried longest: tokens added, tokens × steps",
            ..f.Steps.Where(s=>s.Calls.Count>0).OrderByDescending(s=>s.Carried).Take(20)
                .Select(s=>$"call {s.Calls[0].N}, {s.Added:N0}, {Big(s.Carried)}, {s.Content} | {Ran(s.Calls[0],200)}"),
            "\n== Own code by block: counted lines, new ones, estimated purpose",
            ..f.Code.Blocks.Select(x=>$"{x.File}:{x.A} {x.Name} {x.Size} {x.Fresh} {x.Why}"),""
        ];
        return string.Join('\n',lines);
    }
}
