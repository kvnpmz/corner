using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static class ReviewCommand
{
    static readonly string[] Modes = ["overview","motion","changes","contacts","shot","frames","frame","jitter","speech","line"];

    static int[] Samples(Arguments args,ReviewMovie clip)
    {
        if (args.Has("events") && !args.Has("contacts")) throw Failure.Usage("--events requires --contacts");
        if (args.Has("frame")) return [args.Integer("frame",-1)];
        if (args.Get("frames") is { } frames)
            return Selections.Choose(frames,clip.Count,clip.Shots.ToDictionary(p => p.Key,p => (p.Value.I("start"),p.Value.I("end"))));
        if (args.Has("jitter"))
        {
            if (args.Has("dry-run"))
            {
                clip.Lines.Add("Planned motion scan • samples require a decode");
                return [];
            }
            var rows = PreviewMotion.Scan(clip.Path,clip.Shots.Values,0,clip.Count,clip.Fps);
            clip.Unchanged();
            clip.Data["jitter"]=rows;
            var ranked = rows.Select(Data.Obj).OrderByDescending(r => r.I("peak_reversals")).ToArray();
            clip.Lines.Add("Screen motion at 720 px width • rapid reversals may be intentional");
            clip.Lines.AddRange(ranked.Take(5).Select(PreviewMotion.Describe));
            return ranked.Where(r => r.B("inspect")).SelectMany(r =>
            {
                int first=Math.Max(r.I("start"),r.I("peak_frame")-5),end=Math.Min(r.I("end"),r.I("peak_frame")+2);
                return Enumerable.Range(first,end-first);
            }).ToArray();
        }
        if (args.Get("shot") is { } name)
        {
            if (!clip.Shots.TryGetValue(name,out var shot))
            {
                string list = string.Join(", ",clip.Shots.Keys);
                throw Failure.Usage("unknown shot, choose from "+list[..Math.Min(list.Length,160)]);
            }
            int a = shot.I("start"),b = shot.I("end");
            return [a,(a+b)/2,b-1];
        }
        if (args.Has("motion"))
        {
            if (clip.Metrics.O("noncut_extrema_frame_value")["motion"] is not JsonArray { Count:>0 } extrema)
                throw Failure.Refuse("need recorded motion extrema for this movie");
            clip.Data["motion"]=extrema.DeepClone();
            clip.Lines.Add("Motion min/max (frame, value) "+extrema.ToJsonString());
            return extrema.SelectMany(r =>
            {
                int frame=r.Arr()[0].Int();
                return new[] {frame-1,frame,frame+1}.Where(i => i>=0 && i<clip.Count);
            }).ToArray();
        }
        if (args.Has("contacts"))
        {
            string requested = args.Get("events") ?? Files.Inside(clip.Context.Out,"contacts.json");
            string path = ReviewMovie.Inside(clip.Context.Root,requested);
            var data = Files.Load(path);
            if ((data is JsonObject obj ? obj["events"] : data) is not JsonArray { Count:>0 } events ||
                !events.All(e => e is JsonObject row && row["frame"].IsInt()))
                throw Failure.Usage("expected an array of events with integer frame fields");
            clip.Files["events"]=clip.Rel(path);
            return events.Select(e => e.Obj().I("frame")).ToArray();
        }
        if (args.Has("changes"))
        {
            var ranges=clip.Data.O("comparison").A("ranges");
            List<int> samples=[];
            foreach (var shot in clip.Shots.Values)
                foreach (var pair in ranges.Select(Data.Arr))
                {
                    int a=Math.Max(pair[0].Int(),shot.I("start")),b=Math.Min(pair[1].Int(),shot.I("end"));
                    if (a<b) samples.AddRange([a,(a+b)/2,b-1]);
                }
            return samples.ToArray();
        }
        return clip.Shots.Values.Select(s => (s.I("start")+s.I("end"))/2).ToArray();
    }

    static void Pages(ReviewMovie clip,int[] frames)
    {
        if (clip.Checks == null) return;
        string folder = Path.GetDirectoryName(clip.Checks)!;
        string index = Files.Inside(folder,"pages.json");
        if (!Files.Regular(index) || Files.Load(index) is not JsonObject pages) return;
        Dictionary<string,int[]> found = [];
        foreach (var (name,values) in pages)
        {
            if (Path.GetFileName(name) != name || !Files.Regular(Path.Combine(folder,name)) || values is not JsonArray numbers) continue;
            var selected = frames.Intersect(numbers.Where(Data.IsInt).Select(Data.Int)).ToArray();
            if (selected.Length>0) found[name]=selected;
        }
        if (found.Count == 0) return;
        clip.Files["index"]=clip.Rel(index);
        clip.Data["pages_for_frames"]=Data.Object(found);
        string list=string.Join(", ",found.Keys.Take(6));
        clip.Lines.Add("Pages beside checks • "+list[..Math.Min(list.Length,180)]);
    }

    static void Picture(ReviewMovie clip,int[] frames,string[] labels,Arguments args)
    {
        if (frames.Length == 0) { clip.Lines.Add("No selected frames to extract"); return; }
        bool native=args.Has("frame"),wide=args.Has("wide");
        string? spec=args.Get("crop");
        string key=Files.Digest("[["+string.Join(", ",frames)+"], "+JsonSerializer.Serialize(spec)+", "+
            (wide ? "true" : "false")+", "+(native ? "true" : "false")+"]")[..12];
        string dest=clip.Destination("work/comparisons",$"review-{clip.Sha[..12]}-{key}.png");
        string kind=native ? "frame" : "sheet";
        clip.Files[kind]=clip.Rel(dest);
        if (args.Has("dry-run"))
        {
            clip.Lines.Add($"Planned {kind} {clip.Rel(dest)}");
            return;
        }
        var (w,h)=Previews.Dimensions(clip.Path);
        (int X,int Y,int W,int H)? crop=null;
        if (spec!=null)
        {
            var region=Selections.Region(spec,w,h);
            crop=region;
            clip.Data["crop"]=new JsonArray(region.X,region.Y,region.W,region.H);
            (w,h)=(region.W,region.H);
        }
        Sheet image;
        if (native) image=Sheets.Plain(Previews.Pictures(clip.Path,frames,w,h,crop:crop)[0],w,h);
        else
        {
            var size=Selections.Layout(frames.Length,w,h,wide);
            image=Sheets.Page(Previews.Pictures(clip.Path,frames,size.Width,size.Height,crop:crop),labels,w,h,wide);
        }
        clip.Unchanged();
        if (!Previews.SaveReview(dest,image.Png)) Files.Own(dest,clip.Context.Film);
        clip.Lines.Add($"{(native ? "Frame" : "Sheet")} {clip.Rel(dest)} {image.Width}x{image.Height}");
    }

    /// Review frames, cuts and sound from an existing movie without rendering it again.
    public static Result Run(Context ctx) => Run(ctx,null,null);

    public static Result Run(Context ctx,Func<Context,CancellationToken,IHearingJudge>? judge,TextWriter? notice)
    {
        var args=ctx.Parse("overview motion changes contacts jitter speech listen sheet wide dry-run",
            "shot frames frame line ask events crop page movie board checks compare");
        args.Require(1);
        if (Modes.Count(args.Has) > 1) throw Failure.Usage("choose one review mode at a time");
        ctx.Production(args[0]);
        var clip=new ReviewMovie(ctx,args);
        bool dry=args.Has("dry-run");
        int page=args.Integer("page",1);
        if (args.Has("speech") || args.Has("line"))
        {
            if (args.Has("sheet") || args.Has("wide") || args.Has("crop") || page!=1)
                throw Failure.Usage("speech clips do not use --sheet, --wide, --crop or --page");
            string[]? keys=args.Get("line")?.Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries);
            string? question=args.Get("ask");
            if (keys is {Length:0} || question!=null && (keys==null || string.IsNullOrWhiteSpace(question)))
                throw Failure.Usage("--ask needs a question and --line with the IDs of the lines it is about");
            var ears=!dry && (args.Has("listen") || question!=null) ? new Listening(ctx,open:judge,notice:notice) : null;
            Dialogue.Inspect(clip,keys,dry,ears,question);
            if (ears!=null) Packet.Refresh(ctx);
            var result=clip.Result();
            if (ears!=null) foreach (var (key,value) in ears.Fields()) result.Extra[key]=value;
            return result;
        }
        if (args.Has("listen") || args.Has("ask")) throw Failure.Usage("--listen goes with --speech or --line ID, and --ask with --line ID");
        int[] selected=Samples(args,clip).Distinct().Order().ToArray();
        if (selected.Any(f => f<0 || f>=clip.Count)) throw Failure.Usage($"frame outside 0..{clip.Count-1}");
        int pages=Math.Max(1,(selected.Length+Selections.Most-1)/Selections.Most);
        if (page<1 || page>pages) throw Failure.Usage($"expected --page 1..{pages}");
        int[] frames=selected.Skip((page-1)*Selections.Most).Take(Selections.Most).ToArray();
        var ids=frames.ToDictionary(f=>f,f=>clip.Shots.Single(p=>p.Value.I("start")<=f && f<p.Value.I("end")).Key);
        var labels=frames.Select(f=>$"{f} {ids[f]}").ToArray();
        clip.Data["selected"]=Data.Array(frames);
        clip.Data["shot_ids"]=Data.Object(ids);
        clip.Data["page"]=page;
        clip.Data["pages"]=pages;
        if (frames.Length>0)
        {
            string samples=string.Join(", ",labels);
            clip.Lines.Add($"Samples {page}/{pages} • "+samples[..Math.Min(240,samples.Length)]);
            Pages(clip,frames);
        }
        if (args.Has("sheet") || args.Has("wide") || args.Has("crop") || args.Has("frame")) Picture(clip,frames,labels,args);
        return clip.Result();
    }
}
