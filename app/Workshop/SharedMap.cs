using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Gia;

public static partial class Locks
{
    internal static SafeFileHandle LockDirectory(string path, bool write)
    {
        int raw = Open(path, 65536 | NoFollow | CloseOnExec, 0);
        if (raw < 0) throw new Failure($"Cannot open {path} ({Marshal.GetLastPInvokeError()})");
        var fd = new SafeFileHandle(raw,true);
        int code;
        do
        {
            if (Lock(raw,write ? Exclusive : 1) == 0) return fd;
            code = Marshal.GetLastPInvokeError();
        } while (code == 4);
        fd.Dispose();
        throw new Failure($"Cannot lock {path} ({code})");
    }
}

/// Keep a deterministic copy of the shared engine map outside film output folders.
public static class SharedMap
{
    const string Name = "REPO_MAP.txt";
    const string Update = "gia workshop map";

    static void Save(string folder,string path,byte[] data,bool replace)
    {
        string temp = Files.Inside(folder,$".{Name}.{Path.GetRandomFileName()}.tmp");
        try
        {
            using (var stream = new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
            {
                stream.Write(data);
                stream.Flush(true);
            }
            if (!OperatingSystem.IsWindows())
                File.SetUnixFileMode(temp,replace ? File.GetUnixFileMode(path) & (UnixFileMode)511 : (UnixFileMode)420);
            Files.Own(temp,replace ? path : folder);
            File.Move(temp,path,replace);
        }
        finally { File.Delete(temp); }
    }

    static string Range(int start,int count) => count switch
    {
        0 => start + ",0",
        1 => (start+1).ToString(),
        _ => $"{start+1},{count}"
    };

    static IEnumerable<string> Changes(string[] before,string[] after)
    {
        if (before.SequenceEqual(after)) yield break;
        yield return $"--- {Name} (on disk)";
        yield return $"+++ {Name} (from source)";
        int row = 0, col = 0;
        foreach (var (i,j,size) in Similarity.Blocks(before,after).Append((before.Length,after.Length,0)))
        {
            if (row < i || col < j) yield return $"@@ -{Range(row,i-row)} +{Range(col,j-col)} @@";
            while (row < i) yield return "-" + before[row++];
            while (col < j) yield return "+" + after[col++];
            row = i + size;
            col = j + size;
        }
    }

    static Result Compare(Context ctx,bool check)
    {
        using var held = Locks.LockDirectory(ctx.Home,!check);
        string path = Files.Inside(ctx.Home,Name);
        var (text,tokens,_) = RepoMap.Build(ctx);
        if (text.Split('\n')[1].StartsWith("0 files ",StringComparison.Ordinal)) throw new Failure("No shared engine files to map");
        var data = Encoding.UTF8.GetBytes(text);
        bool exists = Path.Exists(path);
        var before = exists ? Contracts.Read(path) : [];
        bool changed = !before.AsSpan().SequenceEqual(data);
        var result = new Result();
        result.Data["file"] = Name;
        result.Data["bytes"] = data.Length;
        result.Data["tokens"] = tokens;
        result.Data["changed"] = changed;
        string detail = $"{data.Length} bytes, ~{tokens} tokens";
        if (!check)
        {
            if (changed) Save(ctx.Home,path,data,exists);
            return result.Note($"{(changed ? "wrote" : "unchanged")} {Name}: {detail}");
        }
        if (!changed) return result.Note($"{Name} is current: {detail}");
        string message = $"{Name} is {(exists ? "out of date" : "missing")}. Run {Update}";
        result.Code = 1;
        result.MaxLines = 44;
        result.Errors.Add(message);
        var diff = Changes(Symbols.Rows(Encoding.UTF8.GetString(before)),Symbols.Rows(text)).Take(40).ToArray();
        result.Data["diff"] = diff;
        if (!ctx.Json) result.Summary.AddRange(diff);
        return result.Note(message).Suggest(Update);
    }

    internal static Result Run(Context ctx,bool check)
    {
        try { return Compare(ctx,check); }
        catch (Exception error) when (error is Failure or IOException or UnauthorizedAccessException or InvalidDataException)
        {
            return Result.From(new Failure($"{Name}: {error.Message}"));
        }
    }

    /// Report a missing, unreadable, stale or over-budget map without replacing it.
    public static string[] Check(Context ctx) => Run(ctx,true).Errors.ToArray();
}
