using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Repository;

namespace Gia;

internal static partial class ReleaseFiles
{
    [LibraryImport("libc",EntryPoint="link",StringMarshalling=StringMarshalling.Utf8,SetLastError=true)]
    private static partial int LinkTo(string from,string to);

    public static string Relative(Context ctx,string path) => Path.GetRelativePath(ctx.Root,ctx.PathTo(path));
    public static string Master(Context ctx,int n,string suffix=".mp4") => ctx.PathTo("masters",$"part{n}"+suffix);
    public static string Part(Context ctx,int n,params string[] parts) => ctx.PathTo(["films",n.ToString(),..parts]);
    public static string Work(Context ctx,int n,params string[] parts) => Part(ctx,n,["out",..parts]);
    public static string Record(Context ctx,int n,string file) => Work(ctx,n,"checks","release",file);
    public static string PathIn(Context ctx,int n,string file) => Work(ctx,n,"release",file);
    public static string Manifest(Context ctx,int n) => Work(ctx,n,"checks/delivery.json");
    public static string Finished(Context ctx,int n) => PathIn(ctx,n,"finished.json");
    public static string Journal(Context ctx,int n) => PathIn(ctx,n,"journal.jsonl");
    public static string Approval(Context ctx,int n) => Record(ctx,n,"approval.json");
    public static string Candidate(Context ctx,int n) => Work(ctx,n,ReviewName(Work(ctx,n),n));
    public static string Sidecar(Context ctx,int n) => Work(ctx,n,"candidate.sha256");

    [GeneratedRegex(@"\Acandidate(?:_\d+)?\.mp4\z",RegexOptions.CultureInvariant)]
    private static partial Regex ReviewNames();

    /// A review movie carries its part number. An earlier film that only has candidate.mp4 keeps that name, like its records.
    public static string ReviewName(string folder,int n)
    {
        string name = $"candidate_{n}.mp4",earlier = "candidate.mp4";
        return !Path.Exists(Path.Combine(folder,name)) && Path.Exists(Path.Combine(folder,earlier)) ? earlier : name;
    }

    public static bool IsCandidate(string path) => ReviewNames().IsMatch(Path.GetFileName(path));

    public static string Stamp() => DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ");
    public static string Text(JsonObject value) => value.ToJsonString(Files.Pretty)+"\n";

    public static string Local(string folder,string name)
    {
        Insist(name.Length > 0 && name != "." && !name.Any(c => c is '\\' or '\0' or '\n' or '\r' or ':'),
            "unsafe release path "+name);
        string path = Files.Inside(folder,name);
        Insist(name == Path.GetRelativePath(folder,path),"unsafe release path "+name);
        return path;
    }

    public static void Ensure(Context ctx,string folder)
    {
        folder = ctx.PathTo(folder);
        if (Directory.Exists(folder)) return;
        string parent = Path.GetDirectoryName(folder)!;
        Ensure(ctx,parent);
        Directory.CreateDirectory(folder);
        Files.Own(folder,parent);
    }

    public static void Write(Context ctx,string path,string text,bool replace=false,bool readOnly=false)
    {
        path = ctx.PathTo(path);
        string folder = Path.GetDirectoryName(path)!;
        Ensure(ctx,folder);
        Insist(!Path.Exists(path) || replace && Files.Singular(path),"refusing to overwrite "+path);
        string temp = Files.Inside(folder,"."+Path.GetRandomFileName());
        bool created = false;
        try
        {
            using (var output = new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
            {
                created = true;
                output.Write(Encoding.UTF8.GetBytes(text));
                output.Flush(true);
            }
            Files.Own(temp,folder);
            if (readOnly && OperatingSystem.IsLinux())
                File.SetUnixFileMode(temp,UnixFileMode.UserRead|UnixFileMode.GroupRead|UnixFileMode.OtherRead);
            File.Move(temp,path,replace);
        }
        finally { if (created) File.Delete(temp); }
    }

    public static bool Link(string source,string target)
    {
        Insist(Files.Regular(source),"expected regular file "+source);
        if (LinkTo(source,target) == 0) return true;
        int error = Marshal.GetLastPInvokeError();
        if (error == 17) return false;
        throw Failure.Refuse($"cannot link {source} to {target} ({error})");
    }

    public static JsonObject? Last(Context ctx,int n)
    {
        string path = Journal(ctx,n);
        if (!Path.Exists(path)) return null;
        string? row = File.ReadLines(Ratchet.Local(path)).LastOrDefault();
        try { return row == null ? null : JsonNode.Parse(row).Obj(); }
        catch (JsonException) { throw Failure.Refuse("damaged release journal "+path); }
    }

    public static void Boundary(Context ctx,int n,string step,JsonObject record)
    {
        string path = Journal(ctx,n);
        Ensure(ctx,Path.GetDirectoryName(path)!);
        Insist(!Path.Exists(path) || Files.Singular(path),"invalid release journal "+path);
        var item = new { step,sha = record.O("verified").S("master_sha256"),manifest = record.S("manifest_sha256"),
            head = Git(ctx,"rev-parse","HEAD") };
        using (var output = new FileStream(path,FileMode.Append,FileAccess.Write,FileShare.Read))
        {
            output.Write(Directed.Encode(item));
            output.Flush(true);
        }
        Files.Own(path,ctx.Film);
    }
}
