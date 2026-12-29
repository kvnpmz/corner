using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class FirefoxPage
{
    public bool Script(string name,object arguments)
    {
        if (name is not ("calendar" or "instagram" or "panels" or "tiktok")) throw new CaptureProblem("Unknown dashboard script");
        string path=Files.Inside(store.Context.Home,"scripts",name+".js");
        return Truth(Read(NumbersStore.Read(path)+"("+Quote(arguments)+")"));
    }

    /// Wait for a complete grid and read it in small batches without trusting a changing row count.
    public JsonArray Grid(double timeout=310)
    {
        Front(4);
        double deadline=desktop.Seconds+timeout;
        int count;
        while (true)
        {
            var state=Read("[window.__reelRead?.done,window.__reelRead?.error,Object.keys(window.__reelRead?.rows||{}).length]").Arr();
            if (state[1]?.ToString()=="signin") throw new DashboardSignIn("Verification needed in Firefox");
            if (Truth(state[1])) throw new CaptureProblem("Dashboard interrupted the grid");
            count=state[2].Int();
            if (Truth(state[0]))
            {
                if (count<1) throw new CaptureProblem("No readable posts in the dashboard grid");
                break;
            }
            Front();
            if (desktop.Seconds>=deadline) throw new CaptureProblem("Grid did not finish loading");
            Pause(7);
        }
        var result=new JsonArray();
        for (int n=0;n<count;n+=180)
            foreach (var item in Read($"Object.values(window.__reelRead.rows).slice({n},{n+180})").Arr())
                result.Add(item?.DeepClone());
        if (result.Count!=count) throw new CaptureProblem("Grid changed during the read");
        return result;
    }

    /// Move only a new, finished export whose entire archive passed the size and CRC checks.
    public void Download(string folder,string filename,string member,Func<bool> click)
    {
        string path=store.At(folder,filename);
        string directory=desktop.Downloads;
        IEnumerable<string> Candidates() => Directory.Exists(directory) ?
            Directory.EnumerateFiles(directory,"*.zip").Where(f=>Path.GetFileName(f).Contains(NumbersStore.Handle,StringComparison.OrdinalIgnoreCase)
                && Files.Singular(f)) : [];
        var before=Candidates().ToHashSet();
        if (!click()) throw new CaptureProblem("Export control unavailable for "+filename);
        double deadline=desktop.Seconds+40;
        while (true)
        {
            foreach (var file in Candidates().Where(p=>!before.Contains(p)))
            {
                if (Path.Exists(file+".part")) continue;
                try
                {
                    if (NumbersCsv.Native(file,member).Count==0) continue;
                }
                catch (FileNotFoundException) { continue; }
                catch (CaptureProblem) { continue; }
                if (NumbersStore.Has(path)) throw new CaptureProblem("Refusing to replace a captured ZIP");
                if (!Files.Singular(file)) continue;
                store.Folder(folder);
                File.Move(file,path,false);
                if (OperatingSystem.IsLinux()) File.SetUnixFileMode(path,UnixFileMode.UserRead|UnixFileMode.UserWrite);
                Files.Own(path,store.Context.Root);
                _=NumbersCsv.Native(path,member);
                return;
            }
            if (desktop.Seconds>=deadline) throw new CaptureProblem("Missing native download "+filename);
            Pause(.45);
        }
    }
}
