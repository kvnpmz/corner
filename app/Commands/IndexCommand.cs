using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Microsoft.Data.Sqlite;

namespace Gia;

/// Refill a disposable search index or use it to locate a finished film and its frames.
public static class IndexCommand
{
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("local","episode");
        string verb=args.Count==0 ? "status" : args[0];
        bool local=args.Has("local");
        if (args.Has("episode") && verb!="find" || local && verb is not ("find" or "film" or "frames"))
            throw Failure.Usage("Use --episode with find and --local with find, film or frames");
        Contracts.Between(ctx);
        try
        {
            switch (verb)
            {
                case "status":
                    args.Require(0,1);
                    return FilmIndex.Read(ctx,FilmIndex.Status);
                case "refill":
                    args.Require(1);
                    return FilmIndex.Refill(ctx);
                case "find":
                    args.Require(2,int.MaxValue);
                    if (args.Has("episode")) ctx.Select(args.Get("episode"));
                    string query=Query(args.Words.Skip(1));
                    return FilmIndex.Read(ctx,db=>Find(db,query,ctx.Episode,local));
                case "film":
                    args.Require(2);
                    int number=ctx.Select(args[1]);
                    return FilmIndex.Read(ctx,db=>Film(ctx,db,number,local));
                case "frames":
                    args.Require(3);
                    var source=FilmSources.Select(ctx,ctx.Select(args[1]),local);
                    if (source.Local) Durable.Complete(ctx,source.Part);
                    return Reference.Frames(ctx,args,source.Movie);
                default: throw Failure.Usage("Choose status, refill, find, film or frames");
            }
        }
        catch (SqliteException ex)
        {
            throw Failure.Refuse("Cannot read or build the index. "+ex.Message,"gia index refill");
        }
        catch (JsonException)
        {
            throw Failure.Refuse("Invalid saved data. Check the files before rebuilding the index","gia index refill");
        }
    }

    static string Query(IEnumerable<string> terms)
    {
        string[] words=Regex.Matches(string.Join(' ',terms),@"[\p{L}\p{N}]+")
            .Select(m=>m.Value).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
        if (words.Length is <1 or >32 || words.Any(w=>w.Length>200)) throw Failure.Usage("Give between one and 32 words to find");
        return string.Join(" AND ",words.Select(word=>"\""+word+"\""));
    }

    static Result Find(SqliteConnection db,string query,int? number,bool local)
    {
        using var cmd=db.CreateCommand();
        cmd.CommandText="""
            SELECT part,source,title,kind,label,frame,body FROM words JOIN films ON films.id=words.film
            WHERE words MATCH $query AND ($number=0 OR part=$number) AND ($local=0 OR source='local')
            ORDER BY CASE kind WHEN 'title' THEN 0 WHEN 'line' THEN 1 WHEN 'shot' THEN 2 WHEN 'card' THEN 3 ELSE 4 END,
                     rank,part DESC,source,words.rowid
            """;
        cmd.Parameters.AddWithValue("$query",query);
        cmd.Parameters.AddWithValue("$number",number??0);
        cmd.Parameters.AddWithValue("$local",local?1:0);
        using var read=cmd.ExecuteReader();
        var found=new JsonArray();
        var seen=new HashSet<(int,string)>();
        var result=new Result();
        while (read.Read())
        {
            int part=read.GetInt32(0);
            string source=read.GetString(1);
            if (!seen.Add((part,source))) continue;
            string title=read.GetString(2),kind=read.GetString(3),label=read.GetString(4),text=read.GetString(6);
            int? frame=read.IsDBNull(5) ? null : read.GetInt32(5);
            found.Add(Data.Object(new { part,source,title,kind,label,frame,text }));
            if (found.Count>11) continue;
            string where=frame.HasValue ? "f"+frame : kind+(label.Length==0 ? "" : " "+label);
            string excerpt=text.Length<=180 ? text : text[..180]+"…";
            result.Note($"Part {part} • {title}{(source=="local" ? " (local)" : "")} • {where} • {excerpt}");
        }
        if (found.Count==0) result.Note("No released film matches those words.");
        else
        {
            if (found.Count>11) result.Note($"{found.Count-11} more films in --json");
            result.Note("See the whole card with gia index film N or view frames with gia index frames N FRAME,FRAME");
        }
        result.Data["matches"]=found;
        return result;
    }

    static Result Film(Context ctx,SqliteConnection db,int n,bool local)
    {
        var source=FilmSources.Select(ctx,n,local);
        using var cmd=db.CreateCommand();
        cmd.CommandText="SELECT doc FROM films WHERE part=$part AND source=$source";
        cmd.Parameters.AddWithValue("$part",n);
        cmd.Parameters.AddWithValue("$source",source.Series);
        string data=cmd.ExecuteScalar() as string ?? throw Failure.Refuse($"No record of Part {n}","gia index refill");
        var film=JsonNode.Parse(data).Obj();
        if (source.Verify(ctx).Sha!=film.S("sha256")) throw Failure.Refuse("The master has changed","gia index refill");
        var result=new Result();
        result.Summary.AddRange(film.S("card").TrimEnd().Split('\n'));
        result.Note($"Movie • {source.Movie}");
        if (source.Script!=null) result.Note($"Script • {source.Script}");
        result.Note($"{film.A("shots").Count} timed shots • {film.A("lines").Count} timed lines • see --json");
        result.MaxLines=result.Summary.Count+1;
        result.Data["film"]=film;
        result.Artifacts["movie"]=source.Movie;
        result.Artifacts["card"]=source.Card;
        if (source.Script!=null) result.Artifacts["script"]=source.Script;
        return result;
    }
}
