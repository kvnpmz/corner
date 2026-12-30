using System.Diagnostics;
using System.Text.Json.Nodes;
using SkiaSharp;

namespace Gia;

public static partial class Viewing
{
    const int Close=3,Around=12,Strip=44;

    /// Sample every started second of each shot, widening the interval only for a very busy edit.
    public static (string Shot,int Frame)[] Picks(IReadOnlyList<JsonObject> shots)
    {
        for (int every=30; ; every+=5)
        {
            List<(string,int)> chosen=[];
            foreach (var shot in shots)
            {
                int start=shot.I("start"),length=shot.I("end")-start;
                if (length<=0 || start<0) throw Failure.Usage("A shot needs at least one picture.");
                int count=(length-1)/every+1;
                for (int i=0; i<count; i++) chosen.Add((shot.S("id"),start+(int)(length*(i+.5)/count)));
            }
            if (chosen.Count<=Math.Max(Most,shots.Count)) return chosen.ToArray();
        }
    }

    static Dictionary<int,byte[]> Stills(string movie,(string Shot,int Frame)[] chosen)
    {
        int[] frames=chosen.Select(c=>c.Frame).Distinct().Order().ToArray();
        if (Previews.Dimensions(movie)!=(Width,Height))
            throw Failure.Usage($"{movie} did not give {frames.Length} pictures of {Width}x{Height}.");
        return frames.Zip(Previews.Pictures(movie,frames,Width,Height)).ToDictionary();
    }

    static byte[][] Labelled(Dictionary<int,byte[]> images,(string Shot,int Frame)[] chosen)
    {
        const int width=Width/2,height=Height/2;
        var font=Lettering.Font(26);
        var small=new byte[chosen.Length][];
        for (int i=0; i<chosen.Length; i++)
        {
            var (shot,frame)=chosen[i];
            string label=$"Picture {i+1}   {frame/(double)Fps:F1} s   {shot}";
            var page=new byte[width*(height+Strip)*3];
            var alpha=new byte[width*Strip];
            var bounds=font.Bounds(label,"la");
            font.Draw(alpha,width,10,6+bounds.Baseline,label);
            for (int j=0; j<alpha.Length; j++) page[3*j]=page[3*j+1]=page[3*j+2]=(byte)(255-alpha[j]);
            Sheets.Resize(images[frame],Width,Height,width,height).CopyTo(page,width*Strip*3);
            small[i]=Sheets.Encode(page,width,height+Strip,SKEncodedImageFormat.Jpeg,90);
        }
        return small;
    }

    static JsonObject[] Placed(JsonArray list,(string Shot,int Frame)[] chosen)
    {
        List<JsonObject> faults=[];
        foreach (var raw in list)
        {
            if (raw is not JsonObject row || row["pictures"] is not JsonArray {Count:>0} numbers ||
                numbers.Any(k=>!k.IsInt() || k.Int()<1 || k.Int()>chosen.Length))
                throw new NoAnswer("it named pictures that were never sent");
            if (row["level"]?.ToString() is not ("broken" or "rough") ||
                new[] {"who","part","wrong","should"}.Any(k=>!row[k].IsString()))
                throw new NoAnswer("an answer nobody can read");
            var places=numbers.Select(Data.Int).Distinct().Order().Select(n=>chosen[n-1]).GroupBy(p=>p.Shot)
                .Select(group=>new {shot=group.Key,frames=group.Select(p=>p.Frame)});
            faults.Add(Data.Object(new {who=row.S("who"),part=row.S("part"),wrong=row.S("wrong"),
                should=row.S("should"),level=row.S("level"),places}));
        }
        return faults.OrderBy(r=>r.A("places")[0].Obj().A("frames")[0].Int()).ToArray();
    }

    static int Longest(IEnumerable<bool> flags)
    {
        int best=0,run=0;
        foreach (bool present in flags)
        {
            run=present ? run+1 : 0;
            best=Math.Max(best,run);
        }
        return best;
    }

    static (int Read,int Wrote) TimeThem(Context ctx,ViewingServices viewer,string who,string movie,
                                        JsonObject[] shots,JsonObject[] faults,CancellationToken cancel)
    {
        if (faults.Length==0) return (0,0);
        var spans=shots.ToDictionary(s=>s.S("id"));
        List<(string Shot,int Frame)> chosen=[];
        List<(JsonObject Fault,int Start,int End)> asked=[];
        foreach (var fault in faults)
            foreach (var place in fault.A("places").Select(Data.Obj))
            {
                int frame=place.A("frames")[0].Int(),start=chosen.Count+1;
                string id=place.S("shot");
                var shot=spans[id];
                for (int f=frame-Around; f<=frame+Around; f+=Close)
                    if (f>=shot.I("start") && f<shot.I("end")) chosen.Add((id,f));
                asked.Add((fault,start,chosen.Count));
            }
        var samples=chosen.ToArray();
        var lines=asked.Select(a=>$"Pictures {a.Start} to {a.End}: {What(a.Fault)}. {a.Fault.S("wrong")}");
        string text="These pictures come from an animated film and are a tenth of a second apart. Somebody who saw only one of them "+
            "reported this:\n\n"+string.Join('\n',lines)+"\n\nGo through every picture. Write down what is at that place, and whether the same fault "+
            "can be seen there.";
        var closer=viewer.Ask(ctx,who,text,Labelled(Stills(movie,samples),samples),true,cancel);
        var shows=closer.Data["pictures"].Arr().Select(Data.Obj).Where(p=>p.B("fault")).Select(p=>p.I("picture")).ToHashSet();
        foreach (var (fault,start,end) in asked)
        {
            int lasts=Close*Longest(Enumerable.Range(start,end-start+1).Select(shows.Contains));
            fault["lasts"]=Math.Max(fault.I("lasts"),lasts);
        }
        return (closer.Read,closer.Wrote);
    }

    static (JsonObject Row,Dictionary<int,byte[]> Images) Study(Context ctx,ViewingServices viewer,string movie,
                                                              JsonObject[] shots,string[] by)
    {
        if (Recording.Origin(ctx,movie)!=Provenance.Studio || !Files.Regular(movie))
            throw Failure.Refuse($"nothing shows that GIA made {movie}, and looking sends its pictures to another service");
        var chosen=Picks(shots);
        var images=Stills(movie,chosen);
        var small=Labelled(images,chosen);
        string guide=File.ReadAllText(Ratchet.Local(Files.Inside(ctx.Home,"guides","viewer.md")));
        List<string> missed=[];
        var row=Data.Object(new {by=(string?)null,shown=chosen.Length,guide=Files.Digest(guide)[..12]});
        using var interrupt=new Interruptible();
        foreach (string who in by)
        {
            using var stop=CancellationTokenSource.CreateLinkedTokenSource(interrupt.Cancel);
            stop.CancelAfter(TimeSpan.FromSeconds(viewer.Share));
            long began=Stopwatch.GetTimestamp();
            ViewerAnswer answer;
            JsonObject[] faults;
            try
            {
                answer=viewer.Ask(ctx,who,guide,small,false,stop.Token);
                faults=Placed(answer.Data["faults"] as JsonArray ?? throw new NoAnswer("an answer nobody can read"),chosen);
            }
            catch (NoAnswer error)
            {
                if (interrupt.Cancel.IsCancellationRequested) throw Failure.Missing("interrupted");
                missed.Add($"{Parts.Viewers[who.Split(':')[0]].Name}: {error.Message}");
                continue;
            }
            var once=faults.Where(f=>f.S("level")=="broken" && f.A("places").All(p=>p.Obj().A("frames").Count==1)).ToArray();
            (int Read,int Wrote) more=(0,0);
            try { more=TimeThem(ctx,viewer,who,movie,shots,once,stop.Token); }
            catch (NoAnswer) { if (interrupt.Cancel.IsCancellationRequested) throw Failure.Missing("interrupted"); }
            foreach (var fault in once) fault["level"]=fault.I("lasts",Blink)>=Blink ? "broken" : "rough";
            row["by"]=who;
            row["seconds"]=(int)Math.Round(Stopwatch.GetElapsedTime(began).TotalSeconds);
            row["faults"]=Data.Array(faults);
            row["tokens"]=Data.Object(new {read=answer.Read+more.Read,wrote=answer.Wrote+more.Wrote});
            break;
        }
        row["missed"]=Data.Array(missed);
        return (row,images);
    }

    internal static JsonObject? Look(ViewedFilm film,ViewingServices viewer)
    {
        if (film.Closed || film.Standing().Look?.S("by").Length>0) return null;
        var (row,images)=Study(film.Context,viewer,film.Movie,film.Shots(),By);
        film.Writable();
        foreach (string folder in new[] {"work","work/viewer"})
        {
            string path=Files.Inside(film.Folder,folder);
            if (Directory.Exists(path)) continue;
            Directory.CreateDirectory(path);
            Files.Own(path,film.Context.Film);
        }
        foreach (var (k,fault) in Broken(row))
            foreach (var place in fault.A("places").Select(Data.Obj))
            {
                string shot=place.S("shot");
                if (Path.GetFileName(shot)!=shot) throw Failure.Refuse("a shot ID cannot be a path");
                string name=$"work/viewer/{film.Sha[..12]}_{k}_{shot}.png";
                var frames=place.A("frames");
                string path=Files.Inside(film.Folder,name);
                var sheet=Sheets.Plain(images[frames[frames.Count/2].Int()],Width,Height);
                if (!Previews.SaveReview(path,sheet.Png)) Files.Own(path,film.Context.Film);
                place["picture"]=name;
            }
        film.Note(row);
        return row;
    }

    internal static JsonObject Elsewhere(ViewedFilm film,ViewingServices viewer,string name,string? by)
    {
        if (by!=null && !Parts.Viewers.ContainsKey(by.Split(':')[0])) throw Failure.Usage("expected --by "+string.Join(" or ",By));
        string movie=new[] {Directory.GetCurrentDirectory(),film.Context.Root}.Select(root=>Path.Combine(root,name))
            .FirstOrDefault(Files.Regular) ?? throw Failure.Usage("no movie "+name);
        return Study(film.Context,viewer,Path.GetFullPath(movie),film.Shots(),by==null ? By : [by]).Row;
    }
}
