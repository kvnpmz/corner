using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Reuse only a declared film test with unchanged inputs and outputs. Development results never grant production evidence.
public sealed class VerifyCache(Context ctx)
{
    readonly JsonObject rules=Rules(ctx);

    public static JsonObject Rules(Context ctx)
    {
        string path=Files.Inside(ctx.Film,"checks.lua");
        if (!File.Exists(path)) return [];
        var (source,code,_)=Verification.Declarations(ctx);
        string? entries=Verification.Table(source,code,"verify");
        if (entries==null) return [];
        string masked=Verification.Table(code,code,"verify")!;
        var result=new JsonObject();
        foreach (Match mark in Regex.Matches(masked,@"\b(test_\w+|smoke|gates|exhaustive)\s*=\s*\{"))
        {
            string name=mark.Groups[1].Value;
            string row=Verification.Table(entries,masked,name)!;
            string keys=Verification.Table(masked,masked,name)!;
            if (result.ContainsKey(name)) throw Failure.Refuse("Duplicate declared test "+name);
            string[] Paths(string key)
            {
                string? items=Verification.Table(row,keys,key);
                if (items==null) throw Failure.Refuse($"checks.verify.{name} needs {key}");
                return items.Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries)
                    .Select(word=>word.Length>2 && word[0]==word[^1] && word[0] is '"' or '\''
                        ? word[1..^1] : throw Failure.Refuse("Use literal paths in checks.verify")).ToArray();
            }
            var gpu=Regex.Match(keys,@"\bgpu\s*=\s*(true|false)\b");
            var inputs=Paths("inputs");
            Require(inputs.Length>0 && gpu.Success,name,"list inputs and specify gpu=true or gpu=false");
            result[name]=Object(new {inputs,outputs=Paths("outputs"),gpu=gpu.Groups[1].Value=="true"});
        }
        if (entries.Trim().Length>0 && result.Count==0) throw Failure.Refuse("Name a test_ function in checks.verify");
        return result;
    }

    static string Fingerprint(Context ctx,IEnumerable<string> names)
    {
        var hashes=new SortedDictionary<string,string>(StringComparer.Ordinal);
        void Add(string path)
        {
            var local=Files.Inside(ctx.Film,path);
            string key=Path.GetRelativePath(ctx.Root,local);
            if (Directory.Exists(local))
            {
                hashes[key+"/"]="";
                foreach (var child in Directory.EnumerateFileSystemEntries(local)) Add(child);
            }
            else hashes[key]=Verification.Hash(local);
        }
        foreach (string raw in names)
        {
            string path=raw.Replace("{n}",ctx.Episode.ToString());
            if (string.IsNullOrWhiteSpace(path) || Path.IsPathRooted(path) || path.Split('/').Any(p=>p is ".." or "." or ""))
                throw Failure.Refuse("Use a local film path for "+raw);
            Add(Files.Inside(ctx.Film,path));
        }
        return Kept.Digest(hashes);
    }

    public static JsonObject Declared(Context ctx,string field)
    {
        var data=new JsonObject();
        foreach (var (name,rule) in Rules(ctx)) data[field+"/"+name]=Fingerprint(ctx,rule.Obj().A(field).Strings());
        return data;
    }

    string FileFor(JsonObject step) => Files.Inside(ctx.Out,"cache","verify",Kept.Digest(new[]{step.S("group"),step.S("name")})+".json");

    public string? Key(JsonObject step,bool preview=false)
    {
        string name=step.S("name");
        if (step.S("group")=="release" || step["skip"]!=null || step["blocked"]!=null || step.S("kind")!="command" ||
            rules[name] is not JsonObject spec || step.B("movie_review") || name.StartsWith("review-") ||
            name.StartsWith("video-") || name.StartsWith("direction-")) return null;
        try
        {
            if (spec.B("gpu") && preview) return null;
            string? gpu=spec.B("gpu") ? Kept.Digest(VideoCheck.Gpu()) : null;
            var local=Directory.EnumerateFiles(ctx.Film).Where(p=>Path.GetExtension(p) is ".lua" or ".md" or ".glsl")
                .Order(StringComparer.Ordinal).ToDictionary(p=>Path.GetFileName(p),Verification.Hash);
            var direction=Jobs.Read(Files.Inside(ctx.Out,"direction.json"));
            var extra=Fingerprint(ctx,spec.A("inputs").Strings());
            var engine=RenderCut.Hashes(ctx);
            if (direction!=null)
            {
                foreach (var (k,path) in Inputs.Sources(ctx))
                    if (Verification.Hash(path)!=direction.O("inputs").S(k)) return null;
            }
            return Kept.Digest(new {version=1,ctx.Root,name,argv=step["argv"],prefix=step["prefix"],gpu,local,direction,extra,engine});
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    string Outputs(JsonObject step) => Fingerprint(ctx,rules.O(step.S("name")).A("outputs").Strings());

    public bool Hit(JsonObject step,string? key)
    {
        if (key==null || Kept.Fresh) return false;
        try
        {
            var saved=Jobs.Read(FileFor(step));
            return saved!=null && saved.S("status")=="pass" && saved.S("key")==key && saved.S("outputs")==Outputs(step);
        }
        catch (Exception ex) when (ReviewFiles.Missing(ex)) { return false; }
    }

    public bool DeclaredStep(string name) => rules.ContainsKey(name);

    public void Invalidate(JsonObject step)
    {
        string path=FileFor(step);
        if (File.Exists(path)) File.Delete(path);
    }

    public void Remember(JsonObject step,string? key)
    {
        if (key==null || key!=Key(step)) return;
        Files.Save(FileFor(step),new {status="pass",key,outputs=Outputs(step)});
    }
}
