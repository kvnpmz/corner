namespace Gia;

/// Finish the viewer step of a batch only after a real attempt, checking the result of each repair afresh.
public static class ViewingRepair
{
    public static string? Done(Context ctx,string folder,Func<string?> ready)
    {
        string mark=ctx.PathTo(folder,"done");
        bool released=Files.Regular(ctx.PathTo("masters",$"part{ctx.Episode}.mp4"));
        return released || Files.Singular(mark) && File.ReadAllText(mark).Trim()=="finished" ? ready() : null;
    }

    public static string Run(Context ctx,string folder,Func<Result> look,Func<string> notes,Func<string,string> prompt,
                             Action<string,string> chat,Func<string?> ready,Action<string> say,CancellationToken cancel=default)
    {
        int n=ctx.Episode ?? throw Failure.Usage("Choose a film for the viewer.");
        string mark=ctx.PathTo(folder,"done");
        Directory.CreateDirectory(Path.GetDirectoryName(mark)!);
        if (Path.Exists(mark) && !Files.Singular(mark)) throw Failure.Refuse("Use a regular completion marker.");
        if (File.Exists(mark)) File.Delete(mark);
        string hash=ready() ?? throw Failure.Refuse("the build chat ended without a finished review movie");
        for (int round=1; round<=3; round++)
        {
            cancel.ThrowIfCancellationRequested();
            var answer=look();
            cancel.ThrowIfCancellationRequested();
            string first=answer.Summary.FirstOrDefault() ?? answer.Errors.FirstOrDefault() ?? "no reply";
            say(answer.Code is 0 or 1 ? first : "nobody looked for broken bodies: "+first);
            if (answer.Code!=1) break;
            if (round==3) { say("something is still broken after two repairs"); break; }
            int count=Directory.EnumerateFiles(Path.GetDirectoryName(mark)!,"broken_*.txt").Count()+1;
            string file=ctx.PathTo(folder,$"broken_{count}.txt");
            string text=string.Join('\n',notes().ReplaceLineEndings("\n").Split('\n')
                .Where(line=>!line.StartsWith("RESULT",StringComparison.Ordinal))).Trim();
            Files.Write(file,text.Length>0 ? text+"\n" : "",false);
            Files.Own(file,ctx.Root);
            if (text.Length==0) { say("there is no list of what to repair"); break; }
            string message=prompt(file);
            if (!message.StartsWith("Continue ",StringComparison.Ordinal)) { say("it cannot go back for a repair now"); break; }
            string name=$"Continue {ctx.Settings.Text("series.name")} Part {n}"+(count==1 ? "" : $" repair {count}");
            cancel.ThrowIfCancellationRequested();
            chat(name,message);
            hash=ready() ?? throw Failure.Refuse("the repair chat ended without a finished review movie");
        }
        cancel.ThrowIfCancellationRequested();
        if (ready()!=hash) throw Failure.Refuse("the review movie changed during the look");
        Files.Write(mark,"finished\n",false);
        Files.Own(mark,ctx.Root);
        return hash;
    }
}
