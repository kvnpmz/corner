using System.Diagnostics;
using System.Security.Cryptography;

namespace Gia;

/// Keep every Git operation tied to the selected project's own repository and index.
public static partial class Repository
{
    internal static void Insist(bool ok,string reason,string? next=null)
    {
        if (!ok) throw Failure.Refuse(reason,next);
    }

    static string Top(Context ctx)
    {
        if (ctx.Root!=ctx.Home || Path.Exists(ctx.PathTo(".git"))) return ctx.Root;
        for (var dir=Directory.GetParent(ctx.Root); dir!=null; dir=dir.Parent)
            if (Directory.Exists(Path.Combine(dir.FullName,".git"))) return dir.FullName;
        return ctx.Root;
    }

    public static bool Present(Context ctx) => Directory.Exists(Path.Combine(Top(ctx),".git"));

    static Dictionary<string,string?> EnvironmentFor(Context ctx,string? index)
    {
        foreach (string key in new[] { "GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_COMMON_DIR",
                     "GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_NAMESPACE" })
            Insist(Environment.GetEnvironmentVariable(key) == null,"use the normal workspace checkout");
        var git=Path.Combine(Top(ctx),".git");
        Insist(ctx.Root == Files.Inside(ctx.Home,ctx.Root) && Directory.Exists(git) &&
            Directory.Exists(Path.Combine(git,"objects")) && Files.Regular(Path.Combine(git,"HEAD")),
            "expected the project's own Git checkout");
        return new()
        {
            ["GIT_CEILING_DIRECTORIES"] = Path.GetDirectoryName(Top(ctx)),
            ["GIT_CONFIG_NOSYSTEM"] = "1", ["GIT_CONFIG_GLOBAL"] = OperatingSystem.IsWindows() ? "NUL" : "/dev/null",
            ["GIT_CONFIG_COUNT"] = "0", ["GIT_CONFIG_PARAMETERS"] = null,
            ["GIT_INDEX_FILE"] = index == null ? null : ctx.PathTo(index), ["GIT_TERMINAL_PROMPT"] = "0",
            ["GIT_ALLOW_PROTOCOL"] = "", ["LC_ALL"] = "C"
        };
    }

    static (string[] Prefix,Dictionary<string,string?> Env) Checkout(Context ctx,string? index)
    {
        var env = EnvironmentFor(ctx,index);
        string[] prefix = ["--no-optional-locks","--literal-pathspecs","-c","safe.directory="+Top(ctx),"-c","diff.relative=true"];
        var top = ProcessTool.Run("git",[..prefix,"rev-parse","--show-toplevel"],ctx.Root,env:env);
        Insist(top.Code == 0 && top.Stdout.TrimEnd('\r','\n') == Top(ctx),"expected the project's own Git checkout");
        if (Top(ctx)!=ctx.Root)
            Insist(ProcessTool.Run("git",[..prefix,"ls-files","--error-unmatch","--","gia.toml"],ctx.Root,
                env:EnvironmentFor(ctx,null)).Code==0,"expected GIA in the workspace checkout");
        return (prefix,env);
    }

    /// Use a private index when supplied and refuse any checkout that resolves to a different working tree.
    public static ToolOutput Run(Context ctx,IEnumerable<string> args,string? index=null,Action<Stream>? send=null)
    {
        var (prefix,env) = Checkout(ctx,index);
        return ProcessTool.Run("git",[..prefix,..args],ctx.Root,seconds:120,send:send,env:env);
    }

    public static string Git(Context ctx,params string[] args)
    {
        var result = Run(ctx,args);
        if (result.Code != 0)
        {
            string detail = result.Stderr.Trim();
            throw Failure.Refuse($"git {args[0]} failed: {(detail.Length > 0 ? detail : result.Stdout.Trim())}");
        }
        return result.Stdout.TrimEnd('\r','\n');
    }

    static bool ObjectId(string id) => id.Length is 40 or 64 && id.All(char.IsAsciiHexDigitLower);

    /// Resolve the recorded source through the history map while keeping the original release record intact.
    public static string Source(Context ctx,string commit)
    {
        string path = ctx.PathTo("history","commits.json");
        string today = File.Exists(path) && Ratchet.Read(path)[commit] is { } renamed ? renamed.Str() : commit;
        Insist(ObjectId(commit) && ObjectId(today) && Run(ctx,["cat-file","-e",today+"^{commit}"]).Code == 0,
            $"this repository has no commit {commit[..Math.Min(12,commit.Length)]}, see guides/history/README.md");
        return today;
    }

    internal static (long Size,string Sha) Blob(Context ctx,string commit,string name)
    {
        Insist(ObjectId(commit) && name == Path.GetRelativePath(ctx.Root,ctx.PathTo(name)),"invalid Git source path "+name);
        var (prefix,env) = Checkout(ctx,null);
        string path=Top(ctx)!=ctx.Root && Run(ctx,["cat-file","-e",commit+":gia/gia.toml"]).Code==0 ? "gia/"+name : name;
        var info = ProcessTool.Info("git",[..prefix,"cat-file","blob",commit+":"+path],ctx.Root);
        foreach (var pair in env) info.Environment[pair.Key] = pair.Value;
        using var reader = Process.Start(info) ?? throw Failure.Missing("cannot start Git");
        reader.StandardInput.Close();
        var errors = reader.StandardError.ReadToEndAsync();
        using var digest = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        var buffer = new byte[65536];
        long size = 0;
        int count;
        while ((count = reader.StandardOutput.BaseStream.Read(buffer)) > 0)
        {
            digest.AppendData(buffer,0,count);
            size += count;
        }
        reader.WaitForExit();
        _ = errors.GetAwaiter().GetResult();
        Insist(reader.ExitCode == 0,"missing source blob "+name);
        return (size,Convert.ToHexStringLower(digest.GetHashAndReset()));
    }
}
