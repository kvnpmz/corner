using System.Text.RegularExpressions;

namespace Gia;

public static partial class Audit
{
    static readonly Dictionary<string,string> Claude = new()
    {
        ["Read"]="read",["Grep"]="read",["Glob"]="read",["LS"]="read",["Edit"]="edit",["Write"]="edit",
        ["MultiEdit"]="edit",["NotebookEdit"]="edit",["TodoWrite"]="edit",["BashOutput"]="look",["TaskOutput"]="look",["Monitor"]="look"
    };

    static readonly Regex Stored = new("""store\(\s*(['"`])([^'"`]+)\1\s*,""");
    static readonly Regex Bodies = new("""store\(\s*(['"`])(?:[^'"`]+)\1\s*,\s*(?:String\.raw)?`(?:[^`\\]|\\.)*`\s*\)""");
    static readonly Regex Session = new(@"\(\s*\d{4,6}\s*(?:,\s*[^)]*)?\)|\[\s*\d{4,6}(?:\s*,\s*\d{4,6})*\s*\]\s*\.map|session_id\s*:\s*\d{4,6}");
    static readonly Regex Quoted = new("""`((?:[^`\\]|\\.)*)`|'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"""+"\"");
    static readonly Regex Shellish = new(@"(?:^|[;&|\s(])(?:corner|(?:\./)?gia|cat|sed|rg|ls|head|tail|python3?|ffmpeg|ffprobe|git|grep|find|ps|date|/workspace\S*|\./run|run)\s");
    static readonly (string Kind,Regex Test)[] Rules = RulesForCommands();

    static (string,Regex)[] RulesForCommands()
    {
        string commands=string.Join('|',Parts.Commands.Keys.Where(k=>k is not ("help" or "listen")).Select(Regex.Escape));
        (string,Regex) Rule(string kind,string test) => (kind,new Regex("^(?:"+test+")"));
        return
        [
            Rule("read",@"corner\b.*(?:\bhelp\b|--help|-h\b)|corner direct actions|corner(?: direct)?$"),
            Rule("listen",@"corner listen\b|corner review .*--(?:listen|ask|line)|.*/hear\b"),
            Rule("cli",@"corner (?:"+commands+@")\b"),
            Rule("read",@"corner\b"),
            Rule("look",@"ps|date|uptime|sleep|jobs|true|echo|printf|top|free|vmstat|cat /proc/loadavg|cat /sys/fs"),
            Rule("look",@"(?:ls|find)\b.*(?:night|audition|voices).*\|\s*wc|ls [^|]*night[^|]*\| ?(?:wc|tail|head|sort)"),
            Rule("log",@"(?:tail|cat|head|rg|grep)\b.*(?:checks/cli/|\.log|job\.json|(?:corner|gia)-logs)"),
            Rule("probe",@"(?:sh |sudo |\S*/)?(?:run\b|python3?\b|ffprobe|ffmpeg|blender|node\b|sox\b|identify|compare\b|convert\b|dotnet\b|lua\b)"),
            Rule("probe",@".*\| ?(?:\S*/)?(?:python3?|run) -|(?:sh )?\S*(?:/|^)run (?:-c|-|work|/)"),
            Rule("edit",@"sed -i|cat ?>|tee|cp|mv|mkdir|rm|chmod|chown|touch|git (?:add|commit|checkout|apply)|patch"),
            Rule("edit",@".*cat ?>+ ?\S+ ?<<")
        ];
    }

    static IEnumerable<string> Pieces(string cmd)
    {
        string text=Regex.Replace(cmd,@"(export PATH=[^;]+;|cd /workspace/(?:(?:archive/python-corner/)?corner|(?:test/)?gia)\s*(?:;|&&)|cd (?:episodes/part|films/)\d+;|PYTHONDONTWRITEBYTECODE=1|(?:episodes/part|films/)\d+/)","")
            .Trim().Replace("'\\''","\"");
        text=Regex.Replace(text,"""<<-?\s*['"]?(\w+)['"]?(.*?)\n\1\b(?=\s|$)""","<<HD ",RegexOptions.Singleline);
        text=Regex.Replace(text,"'[^']*'|\"[^\"]*\"",m=>m.Length>60 || m.Value.Contains('\n') ? "Q" : Regex.Replace(m.Value,"[;|&]"," "));
        return Regex.Split(text,@";|&&|\|\||\n").Select(s=>s.Trim()).Where(s=>s.Length>0);
    }

    static string KindOf(string piece)
    {
        string text=Regex.Replace(piece,@"^(?:then|do|else|if|while|for \w+ in [^;]*|timeout \d+|nice(?: -n ?\d+)?|time|env|sudo|\{|\(|\w+=\S*)\s+","");
        text=Regex.Replace(Regex.Replace(text,@"^(?:\w+=\S*\s+)+",""),@"^(?:/usr/local/bin/|/workspace/venv/bin/)(?=corner\b)","");
        text=Regex.Replace(text,@"^(?:\./|/workspace/(?:test/)?gia/)?gia\b","corner");
        foreach (var (kind,rule) in Rules) if (rule.IsMatch(text)) return kind;
        return "read";
    }

    static bool Rejoined(AuditShell shell)
    {
        if (!Regex.IsMatch(shell.Cmd,@"(?:corner|gia) (?:build|prepare|check)")) return false;
        var log=Regex.Match(shell.Out,@"(?m)^RESULT .*log=\S*?(\d{8}(?:T\d{6}Z|-\d{6}))");
        if (log.Success && Stamp(log.Groups[1].Value)<shell.A-3) return true;
        return Regex.IsMatch(shell.Out,@"attached to a running|already running|rejoin") &&
            Regex.IsMatch(shell.Out,@"(?m)^RESULT .*cmd=(build|prepare|check)");
    }

    static bool BuiltIn(AuditCall c) => c.Name=="wait" || Claude.ContainsKey(c.Name);

    /// Give each call one purpose, joining delayed commands and patches to their original calls.
    public static void Label(AuditTrace trace,IEnumerable<AuditJob> jobs)
    {
        HashSet<string> helpers=[];
        foreach (var c in trace.Calls)
        {
            c.Shells.Clear();
            c.Patches.Clear();
            foreach (Match m in Stored.Matches(c.Src))
            {
                int i=m.Index+m.Length;
                string body=c.Src.Substring(i,Math.Min(2500,c.Src.Length-i));
                var cut=Regex.Match(body,"""store\(\s*['"`]""");
                if ((cut.Success ? body[..cut.Index] : body).Contains("write_stdin",StringComparison.Ordinal))
                    helpers.Add(Regex.Escape(m.Groups[2].Value));
            }
        }
        var asks=new Regex("""write_stdin|load\(\s*['"`](?:"""+(helpers.Count>0 ? string.Join('|',helpers) : "NONE")+""")['"`]\s*\)""");
        foreach (var p in trace.Patches)
        {
            var home=p.Call is int i ? trace.Calls[i] : trace.Calls.LastOrDefault(c=>c.A<=p.A);
            home?.Patches.Add(p);
        }
        var cells=trace.Calls.Where(c=>!BuiltIn(c)).ToList();
        foreach (var s in trace.Shells)
        {
            var home=s.Call is int i ? trace.Calls[i] : trace.Calls.LastOrDefault(c=>c.A<=s.A && s.A<c.B+.001);
            if (home==null)
            {
                var before=cells.Where(c=>c.A<=s.A).TakeLast(12).ToArray();
                string key=Regex.Replace(s.Cmd,@"\s+"," ");
                if (key.Length>40) key=key[..40];
                home=before.LastOrDefault(c=>key.Length!=0 && Regex.Replace(c.Src.Replace("\\n","\n"),@"\s+"," ").Contains(key,StringComparison.Ordinal))
                    ?? before.LastOrDefault();
            }
            home?.Shells.Add(s);
        }
        var running=jobs.Where(j=>j.Secs>20).ToArray();
        foreach (var c in trace.Calls)
        {
            string js=Bodies.Replace(c.Src,"");
            bool poll=asks.IsMatch(js),session=Session.IsMatch(js);
            var texts=c.Shells.Select(s=>s.Cmd).ToList();
            if (texts.Count==0 && c.Patches.Count==0 && !BuiltIn(c))
                foreach (Match m in Quoted.Matches(js))
                {
                    string text=m.Groups.Cast<Group>().Skip(1).First(g=>g.Success).Value;
                    if (text.Length>3 && Shellish.IsMatch(text+" ")) texts.Add(text);
                }
            List<string> kinds=[];
            bool plain=true;
            for (int i=0;i<texts.Count;i++)
            {
                if (c.Shells.Count>0 && Rejoined(c.Shells[i])) { kinds.Add("look"); continue; }
                var found=Pieces(texts[i]).Select(KindOf).ToArray();
                kinds.AddRange(found);
                plain &= !found.Contains("read") || Regex.IsMatch(texts[i],@"^\s*(?:(?:if )?test -f|cat \S+$)");
            }
            if (c.Patches.Count>0)
            {
                if (plain) kinds.RemoveAll(k=>k=="read");
                kinds.Add("edit");
            }
            int probes=kinds.Count(k=>k=="probe"),reads=kinds.Count(k=>k=="read");
            if (BuiltIn(c)) c.Typ=c.Images>0 && c.Name!="wait" ? "frames" : Claude.GetValueOrDefault(c.Name,"look");
            else if (kinds.Contains("cli")) c.Typ="cli";
            else if (c.Images>0) c.Typ="frames";
            else if (kinds.Contains("listen")) c.Typ="listen";
            else if (texts.Count==0 && c.Patches.Count==0)
            {
                bool asked=(poll||session) && js.Contains("await",StringComparison.Ordinal),kept=c.Src.Contains("store(",StringComparison.Ordinal);
                c.Typ=asked && !(kept && c.Src.Length>500) ? "look" : kept ? "edit" : "read";
            }
            else if (kinds.All(k=>k is "look" or "log")) c.Typ=poll || session || kinds.Count>0 ? "look" : "read";
            else if (probes>0 && !(probes==1 && reads>=2)) c.Typ="probe";
            else c.Typ=kinds.Contains("edit") && reads==0 ? "edit" : "read";
            c.Also=c.Typ!="look" && (poll && session || kinds.Contains("look") && running.Any(j=>j.A<=c.A && c.A<=j.B));
            if (c.Typ=="look")
                c.Found=Regex.IsMatch(c.Out[..Math.Min(400,c.Out.Length)],@"Script running with cell|still running|state=running|session_id|Process running")
                    ? "running" : c.Wait<.5 ? "ready" : "waited";
        }
    }

    /// Estimate how many later steps carried each answer before compaction.
    public static void Weigh(AuditTrace trace)
    {
        string[] rank=["cli","frames","listen","probe","edit","read","look"];
        var steps=trace.Steps;
        for (int i=0;i<steps.Count;i++)
        {
            var s=steps[i];
            s.Typ=s.Calls.MinBy(c=>Array.IndexOf(rank,c.Typ))?.Typ ?? "";
            s.Also=s.Calls.Any(c=>c.Also);
            s.Images=s.Calls.Sum(c=>c.Images);
            s.Content=s.Images>0 ? "frames" : s.Typ;
            s.Added=s.Carried=0;
            if (s.Calls.Count>0 && i+1<steps.Count)
            {
                int stop=steps.FindIndex(i+1,x=>x.Kind=="fold");
                if (stop<0) stop=steps.Count-1;
                s.Added=Math.Max(0,steps[i+1].Input-s.Input-s.Output);
                s.Carried=s.Added*(stop-i);
            }
            var before=i==0 ? null : steps[i-1];
            s.Trigger=before?.Calls.Count>0 ? before.Typ : "user";
            s.AfterLook=before?.Also==true;
        }
    }

    static readonly Regex Imports = new("""(?:^|[\n"'\x60])\s*(?:from\s+[\w.]+\s+import|import)\s+[\w.]+[^\n;\x60"\x27]*(?:\n|;)""");
    static readonly HashSet<string> Scripted = ["SCRIPT.md","cues.json","voices.json","EPISODE.md","script.md","card.md","scene.lua","voices.lua"];

    static void Programming(AuditFilm f)
    {
        var mine=f.Code.Files.Select(x=>Path.GetFileName(x.File)).ToHashSet();
        foreach (var c in f.Calls)
        {
            var names=c.Patches.Where(p=>p.Ok).SelectMany(p=>p.Files).Select(Path.GetFileName).OfType<string>().ToHashSet();
            string src=Claude.ContainsKey(c.Name) || c.Name=="Bash" ? string.Join('\n',c.Shells.Select(s=>s.Cmd)) : c.Src;
            if (names.Overlaps(mine)) f.Edits.Add(c);
            else if (!c.Patches.Any(p=>p.Ok) && (Imports.IsMatch(src) || f.Code.Lua>0 && Regex.IsMatch(src,@"(?m)^\s*(?:local\s+)?function\s+\w+|(?:^|\s)require\s*[(]")))
                f.Inline.Add(c);
            else if (names.Count>0 && names.IsSubsetOf(Scripted)) f.Directing.Add(c);
        }
    }
}
