using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Gia;

/// Hold each job and admission slot on an open descriptor, keeping the name after release.
public static partial class Locks
{
    const int Create=64, ReadWrite=2, Nonblock=2048, NoFollow=131072, CloseOnExec=524288, Exclusive=2, TryNow=4;
    [LibraryImport("libc",EntryPoint="open",SetLastError=true,StringMarshalling=StringMarshalling.Utf8)]
    private static partial int Open(string path,int flags,uint mode);
    [LibraryImport("libc",EntryPoint="flock",SetLastError=true)]
    private static partial int Lock(int fd,int op);

    public static string Folder(Context ctx)
    {
        string path=ctx.Settings.Text("limits.lock_dir",ctx.PathTo(".build","locks"));
        if (!Path.IsPathFullyQualified(path)) throw Failure.Usage("lock_dir must be an absolute path");
        return Files.Inside(ctx.Home,path);
    }

    internal static Context PoolOwner(Context ctx) => ctx.Home==ctx.Root ? ctx : new Context(ctx.Home,["status"]);

    static bool Slot(string key) => key.Split('-') is ["render" or "voice" or "transcribe",var index] &&
        index.Length>0 && index.All(char.IsAsciiDigit);

    static string FileAt(Context ctx,string key)
    {
        if (key.Length == 0 || key.Length > 112 || key.Any(c=>!char.IsAsciiLetterOrDigit(c) && c is not ('-' or '_' or '.')))
            throw Failure.Usage("Invalid lock name");
        return Files.Inside(Folder(Slot(key) ? PoolOwner(ctx) : ctx),key+".lock");
    }

    sealed class Borrowed(Action finish) : IDisposable
    {
        Action? done=finish;
        public void Dispose() => Interlocked.Exchange(ref done,null)?.Invoke();
    }

    sealed class Entry(IDisposable handle)
    {
        internal readonly IDisposable Handle=handle;
        internal int References=1;
    }

    [ThreadStatic] static Dictionary<string,Entry>? nested;

    static SafeFileHandle? Acquire(string path,bool create,bool inherit,out string holder)
    {
        holder="";
        if (!create && !File.Exists(path)) return null;
        if (create) Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        int flags=Nonblock|NoFollow|(create ? Create|ReadWrite : 0)|(inherit ? 0 : CloseOnExec);
        int raw = Open(path,flags,420);
        if (raw < 0)
        {
            var code=Marshal.GetLastPInvokeError();
            if (code==2 && !create) return null;
            throw Failure.Refuse($"Cannot open {path} ({code})");
        }
        var fd=new SafeFileHandle(raw,true);
        try
        {
            if (!Files.Singular(path)) throw Failure.Refuse("Use a regular unlinked lock file at "+path);
            if (Lock(raw,Exclusive|TryNow) == 0) return fd;
            var code=Marshal.GetLastPInvokeError();
            if (code!=11) throw Failure.Refuse($"Cannot lock {path} ({code})");
            Span<byte> buffer=stackalloc byte[64];
            int got=RandomAccess.Read(fd,buffer,0);
            if (got>0) holder=Encoding.UTF8.GetString(buffer[..got]).Trim();
            fd.Dispose();
            return null;
        }
        catch { fd.Dispose(); throw; }
    }

    internal static SafeFileHandle? TryLock(Context ctx,string key,string subject,out string holder,bool inherit=false)
    {
        string path=FileAt(ctx,key);
        var fd=Acquire(path,true,inherit,out holder);
        if (fd==null) return null;
        try
        {
            RandomAccess.SetLength(fd,0);
            RandomAccess.Write(fd,Encoding.UTF8.GetBytes(subject),0);
            Files.Own(path,Slot(key) ? ctx.Home : ctx.Root);
            return fd;
        }
        catch { fd.Dispose(); throw; }
    }

    public static bool Held(Context ctx,string key) => Held(ctx,key,out _);

    public static bool Held(Context ctx,string key,out string holder)
    {
        string path=FileAt(ctx,key);
        holder="";
        if (!File.Exists(path)) return false;
        using var available=Acquire(path,false,false,out holder);
        return available==null && File.Exists(path);
    }

    /// Exclude writers in this checkout, allowing nested calls on the same thread.
    public static IDisposable Take(Context ctx,string key,int wait=0,CancellationToken cancel=default)
    {
        string path=FileAt(ctx,key);
        var active=nested ??= new(StringComparer.Ordinal);
        void Drop()
        {
            var item=active[path];
            if (--item.References!=0) return;
            active.Remove(path);
            item.Handle.Dispose();
        }
        if (active.TryGetValue(path,out var prior))
        {
            prior.References++;
            return new Borrowed(Drop);
        }
        long start=Stopwatch.GetTimestamp();
        while (true)
        {
            cancel.ThrowIfCancellationRequested();
            var file=TryLock(ctx,key,Environment.ProcessId.ToString(),out string owner);
            if (file!=null)
            {
                active[path]=new(file);
                return new Borrowed(Drop);
            }
            if (wait>=0 && Stopwatch.GetElapsedTime(start).TotalSeconds>=wait)
                throw Failure.Refuse($"{key} is in use"+(owner.Length!=0 ? $" (pid {owner})" : ""));
            cancel.WaitHandle.WaitOne(50);
        }
    }

    /// Take responsibility for a parent's lock without ever releasing it between processes.
    public static IDisposable Adopt(Context ctx,int n,int raw,bool holder)
    {
        string path=FileAt(ctx,FilmKey(n));
        if (raw<3 || !Files.Singular(path) || !Files.SameDescriptor(raw,path) || Lock(raw,Exclusive|TryNow)!=0)
            throw Failure.Refuse("Missing inherited episode lock");
        var fd=new SafeFileHandle(raw,true);
        if (holder)
        {
            RandomAccess.SetLength(fd,0);
            RandomAccess.Write(fd,Encoding.UTF8.GetBytes(Environment.ProcessId.ToString()),0);
        }
        var active=nested ??= new(StringComparer.Ordinal);
        active.Add(path,new Entry(fd));
        return new Borrowed(()=>
        {
            active.Remove(path);
            fd.Dispose();
        });
    }

    public static string FilmKey(int n) => "part"+n;

    public static IDisposable Film(Context ctx,int n,int wait=0,CancellationToken cancel=default) =>
        Take(ctx,FilmKey(n),wait,cancel);
}
