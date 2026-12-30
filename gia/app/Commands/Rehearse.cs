using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Draw a bounded sheet from the current film, audition or independent temporary cue settings.
public static class Rehearse
{
    public static JsonObject Contacts(Play play, int frame, int version) =>
        new() { ["frame"] = frame, ["version"] = version, ["pairs"] = Clearance.Contacts(play,frame) };

    private sealed record Cell(int Version, int Frame, int Lens, string Label);

    public static JsonObject Run(Context ctx, string spec, string? crop = null, bool wide = false, string[]? lenses = null,
                                 bool captions = false, string[]? tries = null, bool draft = false, bool motion = false, bool contacts = false)
    {
        lenses ??= [];
        tries ??= [];
        if (motion && (crop != null || lenses.Length != 0 || captions || tries.Length != 0 || contacts))
            throw Failure.Usage("--motion works alone or with --draft and --wide");
        var region = crop == null ? ((int X,int Y,int W,int H)?)null : Selections.Region(crop,720,1280);
        var options = System.Array.ConvertAll(lenses,Rehearsal.Lens);
        var extra = new JsonObject();
        Performance show;
        bool current;
        if (draft)
        {
            var audition = Rehearsal.Draft(ctx);
            show = audition.Show;
            current = false;
            extra["assumed"] = Node(audition.Assumed);
        }
        else (show,current) = Rehearsal.Scene(ctx);
        var alternatives = System.Array.ConvertAll(tries,t => Rehearsal.Variant(show.Plan.Setup.Scene,t));
        if (tries.Length != 0) extra["alternatives"] = Node(tries);
        var track = new SubtitleTrack(show.Captions,show.Plan.Board.A("shots"));
        using var play = new Play(ctx,show);
        int[] frames;
        Dictionary<int,byte[]>? strip = null;
        if (motion)
        {
            var (first,end) = Rehearsal.MotionRange(spec,play.Frames,play.Shots);
            using var stage = new Renderer(play,360,0,reuse:!draft);
            var images = Enumerable.Range(first,end-first).Select(f => (f,stage.Render(play.Prepare(f))));
            var sample = Rehearsal.MotionSample(first,end,images,360,640,f => track.Hidden(f,320,180));
            strip = sample.Strip;
            frames = [..strip.Keys.Order()];
            extra["motion"] = sample.Row;
        }
        else frames = captions ? Selections.CaptionFrames(show.Plan,spec,track)
            : Selections.Choose(spec,play.Frames,Selections.Names(show.Plan));
        int versions = 1+tries.Length;
        long count = (long)frames.Length*Math.Max(1,lenses.Length)*versions;
        if (count > Selections.Most) throw Failure.Usage($"that is {count} pictures, choose at most {Selections.Most}");
        int group = versions <= 4 ? versions : 1;
        int sourceWidth = region?.W ?? 720, sourceHeight = region?.H ?? 1280;
        var layout = Selections.Layout((int)count,sourceWidth,sourceHeight,wide,group);
        int width = !motion && (region != null || layout.Width > 360) ? 720 : 360;
        int height = width*16/9;
        var cells = new List<Cell>();
        for (int l = 0; l < Math.Max(1,lenses.Length); l++)
            foreach (int f in frames)
                for (int v = 0; v < versions; v++)
                {
                    string label = tries.Length > 0 ? $"v{v} {f}" : $"{f} {play.Cut[f].S("id")}";
                    if (lenses.Length > 0) label += $" lens {System.Array.IndexOf(lenses,lenses[l])+1}";
                    cells.Add(new(v,f,l,label));
                }
        var pictures = new byte[cells.Count][];
        var readings = new JsonObject?[cells.Count];
        if (contacts) extra["unchecked"] = Node(play.Crew.Unchecked(play.Staging.Painters.ToHashSet()));
        using (var renderer = motion ? null : new Renderer(play,width,width == 720 ? 4 : 0,reuse:!draft))
        {
            for (int v = 0; v < versions; v++)
            {
                var performance = v == 0 ? show : Rehearsal.Alternative(ctx,show,alternatives[v-1]);
                using var other = v == 0 ? null : new Play(ctx,performance);
                var active = other ?? play;
                if (frames[^1] >= active.Frames) throw Failure.Usage($"try {v} ends before the last chosen picture");
                var text = v == 0 ? track : new SubtitleTrack(performance.Captions,performance.Plan.Board.A("shots"));
                foreach (var (index,cell) in cells.Index())
                {
                    if (cell.Version != v) continue;
                    int f = cell.Frame;
                    if (contacts && (cell.Lens == 0 || lenses[cell.Lens] == lenses[0]))
                        readings[index] = Contacts(active,f,v);
                    byte[] rgb;
                    if (strip != null) rgb = strip[f];
                    else
                    {
                        var picture = active.Prepare(f);
                        if (options.Length != 0)
                            picture = picture with { Camera = options[cell.Lens] with { Shot = picture.Camera.Shot } };
                        rgb = renderer!.Render(picture);
                    }
                    rgb = text.Burn(rgb,width,f);
                    if (region is { } box) rgb = Sheets.Crop(rgb,width,height,box);
                    pictures[index] = Sheets.Resize(rgb,region?.W ?? width,region?.H ?? height,layout.Width,layout.Height);
                }
            }
        }
        if (contacts) extra["contacts"] = new JsonArray(readings.OfType<JsonObject>().ToArray());
        var page = Sheets.Page(pictures,cells.Select(c => c.Label).ToArray(),sourceWidth,sourceHeight,wide,group);
        string file = "rehearse-"+Directed.Digest(page.Png)[..12]+".png";
        string sheet = Files.Inside(ctx.Out,"work","detail",file);
        RenderCut.Writable(ctx);
        bool known = Previews.SaveReview(sheet,page.Png);
        var shots = frames.Select(f => play.Cut[f].S("id")).Distinct();
        return Object(new { sheet,size = new[] { page.Width,page.Height },frames,current,known,shots }).Merge(extra);
    }
}
