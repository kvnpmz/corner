using System.Text;
using System.Security.Cryptography;

namespace Gia;

public static class Inspect
{
    static string Source(Context ctx,string file)
    {
        string path=ctx.PathTo(file);
        string rel=Path.GetRelativePath(ctx.Root,path);
        if(!Catalog.Source(rel) || !Files.Singular(path))
            throw Failure.Refuse("Expected a source file inside the project");
        return path;
    }

    static string Baseline(Context ctx,string file,string? @base)
    {
        if(@base!=null) return Contracts.Text(Source(ctx,@base));
        try
        {
            var result=Repository.Run(ctx,["show","HEAD:./"+file]);
            if(result.Code==0) return result.Stdout;
        }
        catch(Failure) { }
        throw Failure.Usage("No Git baseline for this file, supply --base FILE");
    }

    static string[] Contents(Context ctx,Arguments args,string path,string file,string text)
    {
        if (args.Has("changed"))
        {
            string? @base=args.Get("base");
            return InspectDiff.Lines(@base??"HEAD",Symbols.Rows(Baseline(ctx,file,@base)),file,Symbols.Rows(text));
        }
        var symbols=Symbols.Read(path,file,args.Has("callers"),text);
        if (args.Get("callers") is string name) return InspectCalls.Find(ctx,symbols,name);
        if (args.Get("symbol") is string key)
        {
            var matches=symbols.Items.Where(item=>item.Name==key).ToArray();
            if(matches.Length==0) matches=symbols.Items.Where(item=>item.Name.EndsWith("."+key,StringComparison.Ordinal)).ToArray();
            if(matches.Length==0) throw Failure.Usage("definition not found, use --outline");
            if(matches.Length>1)
            {
                string detail=string.Join(", ",matches.Select(item=>item.Name+"@"+item.Line));
                throw Failure.Usage("ambiguous name: "+detail[..Math.Min(250,detail.Length)]);
            }
            var chosen=matches[0];
            return Enumerable.Range(chosen.First,chosen.Last-chosen.First+1).Select(i=>$"{i} {symbols.Lines[i-1]}").ToArray();
        }
        var lines=new List<string>();
        if (args.Has("imports"))
            lines.AddRange(symbols.Imports.Select(item=>$"{item.Line} {item.Text}").Distinct());
        else
        {
            bool shortForm=args.Has("summary");
            if(shortForm && symbols.About!="") lines.Add(symbols.About[..Math.Min(220,symbols.About.Length)]);
            foreach(var item in symbols.Items)
                if(!shortForm || !item.Nested && (symbols.Language==".lua" || !item.Name.Contains('.')))
                    lines.Add($"{item.Line} {item.Signature}");
        }
        return lines.Count>0 ? lines.ToArray() : ["No matches"];
    }

    static List<List<string>> Pages(string[] lines,int budget,bool text)
    {
        int cap=3*budget,left=cap;
        var pages=new List<List<string>> { new() };
        foreach(string line in lines)
        for(int at=0;at<Math.Max(1,line.Length);)
        {
            int count=Math.Min(cap,line.Length-at);
            if(count>0 && char.IsHighSurrogate(line[at+count-1])) count--;
            if(left<count || text && pages[^1].Count>=12)
            {
                pages.Add([]);
                left=cap;
            }
            pages[^1].Add(line.Substring(at,count));
            left-=count+1;
            at+=Math.Max(1,count);
        }
        return pages;
    }

    /// Inspect source, a named declaration, matching calls, changed lines or a map of one film.
    public static Result Run(Context ctx)
    {
        if (ctx.Arguments is ["batch"]) return new Result().Note(BatchShelf.Route);
        var args=ctx.Parse("outline summary imports changed map","symbol callers base if-sha budget page");
        int budget=args.Integer("budget",600),page=args.Integer("page",1);
        if(budget is <64 or >4000 || page<1) throw Failure.Usage("expected --budget 64..4000 and --page >= 1");
        if(args.Has("base") && !args.Has("changed")) throw Failure.Usage("--base needs --changed");
        if(new[] { "outline","summary","imports","changed","symbol","callers","map" }.Count(args.Has)>1)
            throw Failure.Usage("Choose one inspection mode");
        bool map=args.Has("map");
        args.Require(map ? 0 : 1,1);
        var result=new Result();
        string file,sha,path="",text;
        if(map)
        {
            int? n=args.Count==1 ? ctx.Select(args[0]) : null;
            var index=RepoMap.Build(ctx,n);
            file=index.Slot==null ? "GIA" : "GIA + "+index.Slot;
            result.Data["tokens"]=index.Tokens;
            result.Data["slot"]=index.Slot;
            text=index.Text;
            sha=Files.Digest(text);
        }
        else
        {
            path=Source(ctx,args[0]);
            file=Path.GetRelativePath(ctx.Root,path);
            var raw=Contracts.Read(path);
            sha=Convert.ToHexStringLower(SHA256.HashData(raw));
            try { text=new UTF8Encoding(false,true).GetString(raw); }
            catch(DecoderFallbackException) { throw Failure.Refuse("Expected UTF-8 source"); }
        }
        result.Data["file"]=file;
        result.Data["sha256"]=sha;
        if(args.Get("if-sha") is string prefix)
        {
            if(prefix.Length is <12 or >64 || !prefix.All(char.IsAsciiHexDigit))
                throw Failure.Usage("expected a 12–64 digit SHA-256 prefix");
            if(sha.StartsWith(prefix,StringComparison.OrdinalIgnoreCase))
            {
                result.Data["unchanged"]=true;
                return result.Note($"{file} unchanged {sha[..12]}");
            }
        }
        var pages=Pages(map ? Symbols.Rows(text) : Contents(ctx,args,path,file,text),budget,!ctx.Json);
        if(page>pages.Count) throw Failure.Usage($"only {pages.Count} page(s)");
        result.Data["page"]=page;
        result.Data["pages"]=pages.Count;
        result.Note($"{file} {sha[..12]} page {page}/{pages.Count}");
        if(ctx.Json) result.Data["content"]=string.Join('\n',pages[page-1]);
        else result.Summary.AddRange(pages[page-1]);
        if(page<pages.Count) result.Suggest("--page "+(page+1));
        return result;
    }
}
