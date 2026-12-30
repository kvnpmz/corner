using System.Text.Json.Nodes;

namespace Gia;

public static partial class Review
{
    internal static JsonObject Pages(MovieCheckInput input,ReviewScan scan)
    {
        const string bold = "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf";
        using var title = new FilmFont(bold,15);
        using var standard = new FilmFont(bold,13);
        using var small = new FilmFont(bold,11);
        var book = new JsonObject();
        var shots = input.Shots;
        int last = input.Count-1;
        var values = scan.Values;
        int[] frames = [..Enumerable.Range(0,input.Count)];
        int[] body = [..frames.Where(f => !input.Cuts.Contains(f))];

        void Grid(string name,string heading,IEnumerable<(int Frame,string Note)> pairs,int columns,int rows,int width)
        {
            var items = pairs.ToArray();
            int height = (int)Math.Round(width*16d/9);
            int capacity = rows*columns;
            var font = width < 130 ? small : standard;
            for (int start = 0; start < items.Length; start += capacity)
            {
                input.Cancel.ThrowIfCancellationRequested();
                var section = items[start..Math.Min(items.Length,start+capacity)];
                int count = (section.Length+columns-1)/columns;
                var page = new Page(columns*(width+3)+9,count*(height+22)+39,"121a22");
                string label = $"PART{input.Context.Episode}     /     {heading}";
                int number = 1+start/capacity;
                if (items.Length > capacity) label += $"     /     {number} of {(items.Length+capacity-1)/capacity}";
                page.Label(title,label,7,6,"ffc46b");
                for (int k = 0; k < section.Length; k++)
                {
                    var (f,note) = section[k];
                    if (f < 0 || f >= input.Count) throw new Failure($"Review frame outside the edit: {f}");
                    int x = 6+k%columns*(width+3), y = 32+k/columns*(height+22);
                    page.Picture(scan.Images[f],x,y,width,height);
                    page.Label(font,$"{f:0000}",x+2,y+height+1,"f7f2e4");
                    while (note.Length > 0 && font.Width(note) > width-43)
                        note = note[..^(char.IsLowSurrogate(note[^1]) ? 2 : 1)];
                    page.Label(font,note,x+38,y+height+1,"85d4cd");
                }
                string file = name+(items.Length > capacity ? $"_{number:00}" : "")+".jpg";
                Directed.Publish(input.Folder,new Dictionary<string,byte[]> { [file] = page.Jpeg() });
                book[file] = Data.Array(section.Select(p => p.Frame));
            }
        }

        Grid("contact_sheet","SHOT SELECTS",shots.Select(s => ((s.I("start")+s.I("end"))/2,s.S("id"))),
            Math.Min(6,shots.Length),shots.Length,180);
        var joins = new List<(int,string)> { (0,"opening"),(last,"ending") };
        foreach (var (a,b) in shots.Zip(shots.Skip(1)))
        {
            joins.Add((a.I("end")-1,a.S("id")));
            joins.Add((b.I("start"),b.S("id")));
        }
        Grid("joins","CUTS     /     OUTGOING AND INCOMING",joins,8,7,135);
        int length = Math.Min(input.Count,100);
        double step = last/(double)Math.Max(1,length-1);
        Grid("overview","FIRST TO LAST",Enumerable.Range(0,length).Select(i => (i == length-1 ? last : (int)(step*i),"")),10,10,90);
        Grid("motion","MOTION     /     EVERY SIX FRAMES",frames.Where(f => f%6 == 0 || f == last).Select(f => (f,"")),10,7,108);
        var handoffs = new List<(int,string)>();
        for (int i = 0; i < input.Events.Length; i++)
        {
            var entry = input.Events[i];
            int a = entry.I("start"), b = entry.I("end");
            string actor = entry.S("speaker");
            int peak = Enumerable.Range(a,b-a).MaxBy(f => input.Art[actor][f][0]);
            bool more = i+1 < input.Events.Length;
            int next = more ? input.Events[i+1].I("start") : last;
            handoffs.AddRange([(a,$"{actor} / {entry.S("id")}"),(peak,"jaw"),(b-1,"out"),
                ((b-1+next)/2,next >= b ? "gap" : "overlap"),(next,more ? "next" : "end")]);
        }
        Grid("speech","DIALOGUE     /     ENTRY, PEAK, EXIT AND HANDOFF",handoffs,5,6,153);
        var selected = new SortedSet<int> { 0,last };
        foreach (int column in new[] { 0,1,3,4 })
        {
            selected.Add(frames.MinBy(f => values[f][column]));
            selected.Add(frames.MaxBy(f => values[f][column]));
        }
        var fastest = MotionOrder(values.Select(v => v[2]).ToArray(),body);
        Array.Reverse(fastest);
        if (fastest.Length > 0) selected.Add(fastest[^1]);
        Grid("extremes","EXPOSURE, OPENING, ENDING AND LEAST CHANGE",selected.Select(f => (f,"")),5,3,180);
        var peaks = new List<int>();
        foreach (int f in fastest)
        {
            if (peaks.All(p => Math.Abs(f-p) > 7)) peaks.Add(f);
            if (peaks.Count == 5) break;
        }
        Grid("fast","LARGEST CHANGES BETWEEN CUTS     /     EACH FRAME",
            peaks.SelectMany(p => Enumerable.Range(p-2,5).Select(v => Math.Clamp(v,0,last)).Select(f => (f,f == p ? "peak" : ""))),5,5,162);
        var moments = new List<(int,string)>();
        foreach (var (actor,series) in input.Actors)
        {
            int[] visible = [..shots.Where(s => s["visible"].Strings().Contains(actor))
                .SelectMany(s => Enumerable.Range(s.I("start"),s.I("end")-s.I("start")))];
            if (visible.Length == 0) continue;
            for (int i = 0; i < input.Columns.Length; i++)
            {
                string channel = input.Columns[i];
                if (channel.ToLowerInvariant() is not ("smile" or "blink" or "brow" or "gazex" or "gazey" or "snore")) continue;
                int low = visible.MinBy(f => series[f][i]), high = visible.MaxBy(f => series[f][i]);
                if (series[high][i] > series[low][i])
                {
                    moments.Add((low,$"{actor} / {channel}"));
                    moments.Add((high,$"{actor} / {channel}"));
                }
            }
        }
        Grid("acting","VISIBLE PERFORMANCE EXTREMES",moments,5,5,153);
        Files.Save(input.Output("pages.json"),book);
        input.Log($"{input.Count} frames sampled for exposure, {book.Count} review pages at {input.Folder} and {input.Output("contact_sheet.jpg")}");
        return book;
    }
}
