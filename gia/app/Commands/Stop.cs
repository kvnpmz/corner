using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Stop
{
    [LibraryImport("libc",EntryPoint="pidfd_open",SetLastError=true)]
    private static partial int OpenPid(int pid,uint flags);
    [LibraryImport("libc",EntryPoint="pidfd_send_signal",SetLastError=true)]
    private static partial int Signal(int fd,int signal,nint info,uint flags);
    [LibraryImport("libc",EntryPoint="close")]
    private static partial int Close(int fd);

    static bool Ours(Context ctx,int n,int pid,string id)
    {
        if (pid<2 || id.Length!=32) return false;
        try
        {
            var words=Encoding.UTF8.GetString(File.ReadAllBytes($"/proc/{pid}/cmdline")).Split('\0');
            return words is [var exe,"--job-worker",var fd,var root,var number,var nonce,""] && exe==Jobs.Executable &&
                root==ctx.Root && number==n.ToString() && nonce==id && int.TryParse(fd,out var k) && k>=3 &&
                Locks.Held(ctx,Locks.FilmKey(n),out var holder) && holder==pid.ToString();
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException) { return false; }
    }

    /// Stop an ordinary job and all of its children. Never interrupt a delivery.
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse();
        args.Require(1);
        int n=ctx.Select(args[0]);
        string hint=$"gia status {n} --brief";
        var last=Jobs.Last(ctx,n);
        if (last==null || last.S("state")!="running")
            return new Result().Note($"Nothing is running for Part {n}"+(last==null ? "" : ". Last job: "+Jobs.Describe(last))).Suggest(hint);
        if (last.S("kind")=="release")
            throw Failure.Refuse($"Part {n} is being released, and a delivery is never cut short",last.S("command"));
        var seen=Progress.Look(ctx,last);
        int pid=last["pid"]?.Int() ?? 0;
        string run=last.O("resources").S("id");
        using (Locks.Take(ctx,"submit-"+n,-1))
        {
            int fd=pid>1 ? OpenPid(pid,0) : -1;
            try
            {
                if (fd<0 || !Ours(ctx,n,pid,run))
                    throw Failure.Refuse("The job is only just starting or has ended, ask again in a second",$"gia stop {n}");
                if (Signal(fd,15,0,0)!=0) throw Failure.Missing("Could not notify this job");
            }
            finally { if (fd>=0) Close(fd); }
            var clock=Stopwatch.StartNew();
            while (Locks.Held(ctx,Locks.FilmKey(n)))
            {
                if (clock.Elapsed.TotalSeconds>20)
                    throw new Failure($"The job did not end within 20 s (pid {pid})",4,hint);
                Thread.Sleep(50);
            }
            var fresh=Jobs.Read(Jobs.PathFor(ctx,n));
            if (fresh!=null && fresh.O("resources").S("id")==run) Jobs.Reported(ctx,n,fresh);
        }
        string command=last.S("command");
        bool kept=File.Exists(Files.Inside(ctx.Out,"candidate.mp4"));
        var result=new Result {Log=last.S("log")};
        result.Next.AddRange([hint,command]);
        return result.Note($"Stopped {command[4..]} while {seen.S("doing","it was starting")}, after {seen.I("elapsed")} s")
            .Note((kept ? "The newest finished movie is still in place. " : "")+"Checks that passed count again for unchanged files")
            .Note("NEXT change what you wanted to change, then "+command);
    }
}
