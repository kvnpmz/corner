using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

/// Give a fresh chat just one finished cut and one chance to correct its description.
public sealed class BatchDescribe(BatchStore store)
{
    static readonly double[] Opening=[.03,.5,1,1.5,2,2.5,3,4];
    const int Story=16;
    static readonly Dictionary<string,string> Written=new()
    {
        ["premise"]="The whole idea in one sentence. Say what is going on and why it is funny, not what happens first.",
        ["caption"]="What a stranger would call the video. One plain line without names, such as \"Man guards the wrong bank\".",
        ["opening_picture"]="What the very first picture shows.",
        ["at_stake"]="What could be lost.",
        ["conflict"]="What each of the two wants.",
        ["setting"]="Where it plays, in a few words.",
        ["escalation"]="The steps of the story in order, a few words each, separated by commas."
    };
    readonly BatchServices services=new(store);
    readonly BatchRecords records=new(store);

    double[] Stills(string movie,string target,IEnumerable<double> times,int columns)
    {
        int[] frames=times.Select(t=>(int)Math.Round(t*BatchFilm.Fps)).Distinct().Order().ToArray();
        string pick=string.Join('+',frames.Select(f=>$"eq(n\\,{f})"));
        string filter=$"select='{pick}',scale=320:-2,tile={columns}x{(frames.Length+columns-1)/columns}";
        target=store.PathAt(target);
        if (BatchStore.Existing(target)!=null) File.Delete(target);
        string command=store.Context.Settings.Text("batch.ffmpeg","ffmpeg");
        var done=ProcessTool.Run(command,["-v","error","-y","-i",movie,"-vf",filter,"-frames:v","1","-q:v","4",target],store.Root,600);
        if (done.Code!=0 || BatchStore.Existing(target)==null)
        {
            string detail=done.Stderr.Trim();
            throw new Failure($"Could not take pictures from {movie}: {detail[Math.Max(0,detail.Length-300)..]}");
        }
        if (OperatingSystem.IsLinux()) File.SetUnixFileMode(target,UnixFileMode.UserRead|UnixFileMode.UserWrite);
        Files.Own(target,store.Root);
        return frames.Select(f=>BatchMath.Rounded((double)f/BatchFilm.Fps,1)).ToArray();
    }

    public string[] Form()
    {
        List<string> lines=["## What to fill in","","Save one JSON object as `description.json` in this folder. It has these fields and no others.","",
            "Pick exactly one of the values, spelled as it is here:",""];
        foreach (var (field,item) in store.Words)
        {
            lines.Add($"- `{field}`: {item.Obj().S("ask")}");
            foreach (var (value,text) in item.Obj().O("values")) lines.Add($"  - `{value}`: {text}");
        }
        lines.AddRange(["","Write these in plain words, under 250 characters each:","",
            ..Written.Select(k=>$"- `{k.Key}`: {k.Value}"),"","Give these in seconds:","",
            "- `premise_clear_at`: when a stranger who has never seen the series could say what the story is about.",
            "- `turns`: a list of the moments when something new comes in, such as a fact, a problem, a person or a visual joke.",
            "- `twists`: a list of the moments that change the meaning of what came before, each as `{\"at\": 34.7, \"what\": \"The woman from the dream exists.\"}`. "+
            "Most films have none, one or two. A new problem is a turn, not a twist.","","And these:","",
            "- `recurring`: a list of what turns up of `pink coupe`, `gun`, `gunshot`, `phone`, `clock`, `lotion`, `Linda`. `gun` means it is seen, `gunshot` means it is fired.",
            "- `rhyme`: Marv's closing rhyme word for word. Leave the field out if there is none.",
            "- `changed_in_production`: one sentence on how the finished film departs from the draft. Leave it out if there is no draft or nothing that matters changed.",
            "- `notes`: leave it out unless something does not fit the form.",""]);
        return lines.ToArray();
    }

    public string Evidence(int n)
    {
        var source=new BatchFilm(store.Context,n);
        string movie=source.Movie ?? throw new Failure($"Part {n} has no finished movie to look at.");
        string home=store.PathAt("describe",$"part{n}");
        store.Folder(home);
        double length=source.Seconds() is >0 and double duration ? duration : 55;
        var first=Stills(movie,store.PathAt(home,"opening.jpg"),Opening.Where(t=>t<length),4);
        var rest=Stills(movie,store.PathAt(home,"story.jpg"),Enumerable.Range(0,Story).Select(i=>5+(length-5.3)*i/(Story-1)),4);
        List<string> lines=[$"# Part {n} • {(source.Title=="" ? "untitled" : source.Title)}","",
            $"{length:F1} seconds. The movie is `{movie}`.","","## What is said",""];
        lines.AddRange(source.Lines().Select(r=>$"- {r.At:F1} s {r.Speaker}: {r.Text}")
            .DefaultIfEmpty("- No timed lines were kept for this film. Go by the pictures and set `confidence` to `partial`."));
        var cuts=source.Shots();
        if (cuts.Length!=0)
        {
            lines.AddRange(["","## The shots",""]);
            foreach (var s in cuts)
                lines.Add($"- {s.At:F1} to {s.Until:F1} s"+(s.Place!="" ? ", "+s.Place : "")+(s.What!="" ? ": "+s.What : ""));
        }
        var songs=source.Songs();
        if (songs.Length>0) lines.AddRange(["","The film uses the owner's song "+string.Join(" and ",songs)+"."]);
        if (source.Shot) lines.AddRange(["","A gunshot is heard in the film."]);
        static string Times(double[] values) => string.Join(", ",values.Select(t=>t.ToString("G",CultureInfo.InvariantCulture)));
        lines.AddRange(["","## The pictures","","Both sheets read from left to right and from top to bottom.","",
            $"- `opening.jpg`, at {Times(first)} s",$"- `story.jpg`, at {Times(rest)} s",""]);
        if (source.Draft!=null) lines.AddRange(["## The draft it was made from","",
            source.Draft.Trim().Replace("\n#","\n####").TrimStart('#',' '),""]);
        lines.AddRange(Form());
        store.Write(store.PathAt(home,"film.md"),string.Join('\n',lines));
        return home;
    }

    public string Kickoff(int n,string[]? wrong)
    {
        string guide=Files.Inside(store.Context.Home,"guides","DESCRIBE.md");
        string text=$"Describe {store.Name} Part {n}, following {guide}. Everything about the film is in {store.PathAt("describe",$"part{n}","film.md")}.";
        if (wrong is {Length:>0}) text+=" Your first description.json could not be used. Correct it:\n- "+string.Join("\n- ",wrong);
        return text;
    }

    (JsonObject? Result,string[] Wrong) Read(string path,double? seconds)
    {
        try
        {
            if (BatchStore.Existing(path)==null) return (null,["There is no description.json in the folder yet."]);
            if (BatchStore.Read(path) is not JsonObject data) return (null,["description.json has to hold one JSON object."]);
            return (data,records.Problems(data,seconds));
        }
        catch (Failure e) when (e.Code==1) { return (null,[e.Message]); }
    }

    public JsonObject Run(int n)
    {
        var chosen=store.Knobs.O("describe");
        if (!BatchServices.Available(services.Chat.Program(store.Context)))
            throw new Failure("goose is not installed on this computer, so no chat can describe the film.");
        using var guard=store.Lock($"describe{n}");
        using (store.Lock("learn"))
            if (records.Refresh([n]).Missing.Count>0)
                throw new Failure($"Part {n} has no finished movie to look at.");
        var record=records.Load(n);
        if (record?["film"] is not JsonObject {Count:>0} film) throw new Failure($"Part {n} has no finished movie to look at.");
        if (records.State(record)=="current") return record;
        string home=Evidence(n),path=store.PathAt(home,"description.json");
        if (BatchStore.Existing(path)!=null) File.Delete(path);
        JsonObject? data=null;
        string[] wrong=[];
        foreach (int attempt in new[]{1,2})
        {
            var start=services.Chat.Start(store.Context,chosen.S("provider"),chosen.S("model"),$"Describe {store.Name} Part {n}",Kickoff(n,wrong));
            var done=BatchServices.Execute(start,chosen.N("minutes")*60);
            store.Write(store.PathAt(home,$"chat{attempt}.txt"),done.Stdout+done.Stderr);
            (data,wrong)=Read(path,record.O("measured")["seconds"]?.Num());
            if (wrong.Length==0) break;
        }
        if (wrong.Length>0)
            throw new Failure($"The chat that described Part {n} left nothing usable. Its words are in {home}:\n- "+string.Join("\n- ",wrong));
        using var held=store.Lock("learn");
        if (new BatchFilm(store.Context,n).Fingerprint()!=film.S("sha256"))
            throw new Failure($"Part {n} changed while the film was being described. Run gia batch describe {n} again.");
        var saved=records.Describe(n,data!,chosen.S("model")+", reading the finished film");
        Directory.Delete(store.PathAt(home),true);
        return saved;
    }

    public (int[] Done,Dictionary<int,string> Failed) Several(int[] parts)
    {
        var results=new string?[parts.Length];
        int count=Math.Max(1,store.Knobs.O("describe").I("at_once"));
        Parallel.For(0,parts.Length,new ParallelOptions {MaxDegreeOfParallelism=count},i=>
        {
            try { Run(parts[i]); }
            catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
            { results[i]=e.Message; }
        });
        return (parts.Where((_,i)=>results[i]==null).ToArray(),Enumerable.Range(0,parts.Length)
            .Where(i=>results[i]!=null).ToDictionary(i=>parts[i],i=>results[i]!));
    }
}
