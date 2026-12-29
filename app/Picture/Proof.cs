using SkiaSharp;
using System.Diagnostics;

namespace Gia;

public static class Proof
{
    /// Draw a five-column board at the requested width with one JPEG for each chosen frame.
    public static Result Sheet(Context ctx,IReadOnlyList<string> words,CancellationToken cancel=default)
    {
        RenderCut.Writable(ctx);
        var show = Directed.Prepared(ctx);
        int Number(string value) => int.TryParse(value,out int n) ? n : throw Failure.Usage($"Expected a whole number, got {value}");
        int w = words.Count == 0 ? 270 : Number(words[0]), h = checked(w*16/9);
        int[] frames = words.Count < 2 ? show.Plan.Board.A("shots").Select(Data.Obj)
            .Select(s => (s.I("start")+s.I("end"))/2).ToArray() : words.Skip(1).Select(Number).ToArray();
        int rows = (frames.Length+4)/5;
        if (w <= 0 || h <= 0 || rows == 0 || (long)w*h*5*rows > 64_000_000)
            throw Failure.Usage("Choose a positive board size up to 64 million pixels");
        foreach (var f in frames)
            if ((uint)f >= show.Plan.Frames) throw Failure.Usage($"Frame {f} outside the edit");
        string folder = Files.Inside(ctx.Out,"work","detail");
        var clock = Stopwatch.StartNew();
        var bundle = new Dictionary<string,byte[]>();
        int i=0;
        var page = new byte[3*w*5*h*rows];
        foreach (var (frame,rgb) in Movie.Studio(ctx,show,frames,w,w>=360 ? 4 : 0,cancel:cancel))
        {
            bundle[$"fit{frame}.jpg"] = Sheets.Encode(rgb,w,h,SKEncodedImageFormat.Jpeg,96);
            for (int j=0; j<h; j++)
                Buffer.BlockCopy(rgb,j*w*3,page,((i/5*h+j)*5+i%5)*w*3,w*3);
            i++;
        }
        bundle["board.jpg"] = Sheets.Encode(page,w*5,h*rows,SKEncodedImageFormat.Jpeg,92);
        RenderCut.Writable(ctx);
        Directed.Publish(folder,bundle);
        var result = new Result().Note($"PASS {frames.Length} frames {clock.Elapsed.TotalSeconds:F2}");
        result.Artifacts["board"] = Files.Inside(folder,"board.jpg");
        result.Artifacts["frames"] = frames.Select(f => Files.Inside(folder,$"fit{f}.jpg")).ToArray();
        return result;
    }
}
