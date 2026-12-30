using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

/// Make a local Git snapshot with a private index and no change to HEAD or the author's staging area.
public static class Saves
{
    public const int Limit = 25*1024*1024;
    public static readonly string[] Steps = ["approve","prep","workprint","candidate"];

    private static IEnumerable<string> Sources(string folder)
    {
        foreach (var path in Directory.EnumerateFileSystemEntries(folder).Order(StringComparer.Ordinal))
        {
            string name = Path.GetFileName(path);
            if (name is "out" or "__pycache__" or ".git" or ".recovery.json" or "candidate.sha256" ||
                Path.GetExtension(name) is ".pyc" or ".mp4") continue;
            var local = Files.Inside(folder,path);
            if (Directory.Exists(local))
            {
                foreach (var child in Sources(local)) yield return child;
            }
            else yield return local;
        }
    }

    public static string Save(Context ctx,int n,string step)
    {
        if (!Steps.Contains(step)) throw Failure.Refuse("Unknown milestone");
        Contracts.Guard(ctx,n);
        Contracts.Validate(ctx,n);
        if (step == "approve") Inputs.CaptureLarge(ctx);
        string folder = Contracts.Slot(ctx,n);
        string rel = Path.GetRelativePath(ctx.Root,folder);
        string work = ctx.PathTo(".build","tmp","milestone-"+Guid.NewGuid().ToString("N"));
        using var hold = Locks.Take(ctx,$"save-{n}",-1);
        Directory.CreateDirectory(work);
        try
        {
            string index = Path.Combine(work,"index");
            string Git(params string[] args) => Repository.Run(ctx,args,index).Require("git "+args[0]).Trim();
            string prefix=Git("rev-parse","--show-prefix");
            void Add(string name,byte[] data,bool executable = false)
            {
                string oid = Repository.Run(ctx,["hash-object","-w","--stdin"],index,stream => stream.Write(data))
                    .Require("git hash-object").Trim();
                Git("update-index","--add","--cacheinfo",executable ? "100755" : "100644",oid,prefix+rel+"/"+name);
            }
            Git("read-tree","HEAD");
            string reference = $"refs/gia/part{n}/{step}";
            string prior = Git("for-each-ref","--format=%(objectname)",reference);
            string parent = prior.Length > 0 ? prior : Git("rev-parse","HEAD");
            Git("rm","-qr","--cached","--ignore-unmatch","--",rel);
            var saved = new JsonObject();
            bool local=Repository.PrivateEdits(ctx);
            var visible=local ? Git("ls-files","-z","-co","--exclude-standard","--",rel)
                .Split('\0',StringSplitOptions.RemoveEmptyEntries).ToHashSet(StringComparer.Ordinal) : null;
            var retained = new[] { "approved.json","take-decisions.json","saved-times.json" }
                .Select(name => Contracts.PathFor(ctx,n,"out",name)).Where(Path.Exists);
            foreach (var path in Sources(folder).Concat(retained))
            {
                var name = Path.GetRelativePath(folder,path);
                if (!Files.Singular(path)) throw Failure.Refuse($"Expected a plain film source at {name}");
                if (local && (!Repository.SourceFile(name) || !visible!.Contains(rel+"/"+name)))
                {
                    string digest=Files.Sha(path);
                    Inputs.Store(Files.Inside(ctx.Out,"checks","direction-inputs"),name,path,digest);
                    saved[name]=Data.Node(new { sha256=digest,source="out/checks/direction-inputs/"+digest });
                    continue;
                }
                if (new FileInfo(path).Length > Limit || name.StartsWith("media/",StringComparison.Ordinal) &&
                    Path.GetFileName(name) != "manifest.json")
                {
                    var sha = Files.Sha(path);
                    var blob = Contracts.PathFor(ctx,n,"out","checks","direction-inputs",sha);
                    if (!Files.Singular(blob) || Files.Sha(blob) != sha)
                        throw Failure.Refuse($"No recovery blob for omitted {name}");
                    saved[name] = Data.Node(new { sha256=sha,source=Path.GetRelativePath(folder,blob) });
                }
                else
                {
                    var data = Contracts.Read(path);
                    bool executable = !OperatingSystem.IsWindows() && ((int)File.GetUnixFileMode(path)&73) != 0;
                    Add(name,data,executable);
                    saved[name] = Data.Node(new { sha256=Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(data)),source="git" });
                }
            }
            var meta = Data.Object(new { stamp=Contracts.Identity(n),step,files=saved });
            string title=$"Local Part {n} {step} milestone";
            if (local) title+=" "+Repository.KeepManifest(ctx,meta,true);
            else Add(".recovery.json",Encoding.UTF8.GetBytes(Contracts.Encode(meta)));
            string tree = Git("write-tree");
            if (prior.Length != 0 && Git("rev-parse",prior+"^{tree}") == tree &&
                (!local || Git("log","-1","--format=%s",prior)==title)) return prior;
            string commit = Git("commit-tree",tree,"-p",parent,"-m",title);
            Git("update-ref",reference,commit,prior.Length != 0 ? prior : new string('0',parent.Length));
            return commit;
        }
        finally { Directory.Delete(work,true); }
    }
}
