using Microsoft.Data.Sqlite;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// A new immutable database replaces the old one only after every film has been verified.
internal static class FilmIndex
{
    const int Schema=1;
    const string Next="gia index refill";
    static string Folder(Context ctx) => ctx.PathTo(".build","history");
    static string Current(Context ctx) => Files.Inside(Folder(ctx),"current");
    static string Database(Context ctx,string sha) => Files.Inside(Folder(ctx),sha+".sqlite");

    static SqliteConnection Open(string path,bool create)
    {
        foreach (var suffix in new[]{"-wal","-shm","-journal"})
            if (Path.Exists(path+suffix) || new FileInfo(path+suffix).LinkTarget!=null)
                throw Failure.Refuse("Unexpected files beside the search database",Next);
        var db=new SqliteConnection(new SqliteConnectionStringBuilder {
            DataSource=path,Mode=create ? SqliteOpenMode.ReadWriteCreate : SqliteOpenMode.ReadOnly,Pooling=false,Cache=SqliteCacheMode.Private
        }.ToString());
        try
        {
            db.Open();
            using var cmd=db.CreateCommand();
            cmd.CommandText="PRAGMA temp_store=MEMORY; PRAGMA trusted_schema=OFF; "+
                (create ? "PRAGMA journal_mode=MEMORY" : "PRAGMA query_only=ON");
            cmd.ExecuteNonQuery();
            return db;
        }
        catch { db.Dispose(); throw; }
    }

    static void Build(Context ctx,SqliteConnection db,IEnumerable<FilmSources> files)
    {
        using var tx=db.BeginTransaction();
        using var cmd=db.CreateCommand();
        cmd.Transaction=tx;
        cmd.CommandText=$"""
            PRAGMA user_version={Schema};
            CREATE TABLE films (id INTEGER PRIMARY KEY,part INTEGER NOT NULL,source TEXT NOT NULL,
                title TEXT NOT NULL,frames INTEGER NOT NULL,shots INTEGER NOT NULL,lines INTEGER NOT NULL,
                doc TEXT NOT NULL,UNIQUE(part,source));
            CREATE VIRTUAL TABLE words USING fts5(body,film UNINDEXED,kind UNINDEXED,label UNINDEXED,frame UNINDEXED,
                tokenize='porter unicode61');
            """;
        cmd.ExecuteNonQuery();
        cmd.CommandText="INSERT INTO films VALUES($id,$part,$source,$title,$frames,$shots,$lines,$doc)";
        foreach (string key in new[]{"id","part","frames","shots","lines"}) cmd.Parameters.Add("$"+key,SqliteType.Integer);
        foreach (string key in new[]{"source","title","doc"}) cmd.Parameters.Add("$"+key,SqliteType.Text);
        using var text=db.CreateCommand();
        text.Transaction=tx;
        text.CommandText="INSERT INTO words(body,film,kind,label,frame) VALUES($body,$film,$kind,$label,$frame)";
        var body=text.Parameters.Add("$body",SqliteType.Text);
        var film=text.Parameters.Add("$film",SqliteType.Integer);
        var kind=text.Parameters.Add("$kind",SqliteType.Text);
        var label=text.Parameters.Add("$label",SqliteType.Text);
        var frame=text.Parameters.Add("$frame",SqliteType.Integer);
        void Line(string source,string where,string value,int? at=null)
        {
            if (string.IsNullOrWhiteSpace(value)) return;
            body.Value=value.Trim();
            kind.Value=source;
            label.Value=where;
            frame.Value=(object?)at ?? DBNull.Value;
            text.ExecuteNonQuery();
        }
        int id=0;
        foreach (var source in files)
        {
            var row=source.Document(ctx);
            cmd.Parameters["$id"].Value=++id;
            cmd.Parameters["$part"].Value=source.Part;
            cmd.Parameters["$source"].Value=source.Series;
            cmd.Parameters["$title"].Value=row.S("title");
            cmd.Parameters["$frames"].Value=row.I("frames");
            cmd.Parameters["$shots"].Value=row.A("shots").Count;
            cmd.Parameters["$lines"].Value=row.A("lines").Count;
            cmd.Parameters["$doc"].Value=row.ToJsonString(Files.Json);
            cmd.ExecuteNonQuery();
            film.Value=id;
            Line("title","",row.S("title"));
            foreach (var entry in row.A("lines").Select(Data.Obj))
                Line("line",entry.S("id"),entry.S("speaker")+" • "+entry.S("text"),entry.I("start"));
            foreach (var shot in row.A("shots").Select(Data.Obj))
                Line("shot",shot.S("id"),string.Join(" ",shot.S("id"),shot.S("set"),shot.S("action")),shot.I("start"));
            foreach (string key in new[]{"card","script"})
            {
                int number=0;
                foreach (string value in row.S(key).Split('\n')) Line(key,(++number).ToString(),value);
            }
        }
        cmd.Parameters.Clear();
        cmd.CommandText="INSERT INTO words(words) VALUES('integrity-check')";
        cmd.ExecuteNonQuery();
        tx.Commit();
        cmd.Transaction=null;
        cmd.CommandText="PRAGMA integrity_check";
        if (!Equals("ok",cmd.ExecuteScalar())) throw Failure.Refuse("The new database failed its check",Next);
    }

    static (string Sha,string Inputs)? Pointer(Context ctx)
    {
        string path=Current(ctx);
        if (!Files.Singular(path) || new FileInfo(path).Length!=130) return null;
        string[] parts=File.ReadAllText(path).TrimEnd('\n').Split(' ');
        if (parts.Length!=2 || parts.Any(p=>!Regex.IsMatch(p,@"\A[0-9a-f]{64}\z"))) return null;
        return (parts[0],parts[1]);
    }

    /// Publish a checked database and keep the last good answers on any input error.
    public static Result Refill(Context ctx)
    {
        using var held=Locks.Take(ctx,"film-index");
        var (sources,inputs)=FilmSources.Capture(ctx);
        var folder=Folder(ctx);
        Directory.CreateDirectory(folder);
        Files.Own(folder,ctx.Root);
        var previous=Pointer(ctx);
        string temp=Files.Inside(folder,"."+Path.GetRandomFileName());
        try
        {
            using (File.Open(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None)) { }
            Result summary;
            using (var db=Open(temp,true))
            {
                Build(ctx,db,sources);
                summary=Status(db);
            }
            if (FilmSources.Capture(ctx).Digest!=inputs) throw Failure.Refuse("A film changed while reading the releases",Next);
            string sha=Files.Sha(temp);
            string file=Database(ctx,sha);
            if (Path.Exists(file) && !Files.Singular(file)) throw Failure.Refuse("Expected a regular search file");
            if (Directory.Exists(ctx.PathTo("realkevbase_analytics")))
            {
                var numbers=NumbersIndex.Refill(ctx);
                summary.Data["numbers"]=numbers.Data;
                summary.Artifacts["numbers"]=numbers.Artifacts["index"];
                summary.Summary.AddRange(numbers.Summary);
            }
            Files.Own(temp,ctx.Root);
            File.Move(temp,file,true);
            Files.Write(Current(ctx),sha+" "+inputs+"\n");
            Files.Own(Current(ctx),ctx.Root);
            if (previous is { } old && old.Sha!=sha)
            {
                string stale=Database(ctx,old.Sha);
                if (Files.Singular(stale) && Files.Sha(stale)==old.Sha) File.Delete(stale);
            }
            summary.Artifacts["index"]=file;
            return summary;
        }
        finally { File.Delete(temp); }
    }

    /// Open only the byte-checked cache for the current cards, scripts and movie files.
    public static Result Read(Context ctx,Func<SqliteConnection,Result> query)
    {
        using var held=Locks.Take(ctx,"film-index",5);
        var pointer=Pointer(ctx) ?? throw Failure.Refuse("The film index is missing or damaged",Next);
        string file=Database(ctx,pointer.Sha);
        if (!Files.Singular(file) || Files.Sha(file)!=pointer.Sha) throw Failure.Refuse("The film index has changed",Next);
        if (FilmSources.Capture(ctx).Digest!=pointer.Inputs) throw Failure.Refuse("The releases have changed since the last refill",Next);
        using var db=Open(file,false);
        using var check=db.CreateCommand();
        check.CommandText="PRAGMA user_version";
        if (Convert.ToInt32(check.ExecuteScalar())!=Schema) throw Failure.Refuse("This version needs a new film index",Next);
        var result=query(db);
        result.Artifacts["index"]=file;
        return result;
    }

    public static Result Status(SqliteConnection db)
    {
        using var cmd=db.CreateCommand();
        cmd.CommandText="SELECT count(*),total(source='history'),total(frames),total(shots),total(lines) FROM films";
        using var read=cmd.ExecuteReader();
        read.Read();
        int films=read.GetInt32(0),history=read.GetInt32(1),shots=read.GetInt32(3),lines=read.GetInt32(4);
        long frames=read.GetInt64(2);
        var result=new Result().Note($"{films} films • {history} from the earlier series • {films-history} local")
            .Note($"{frames} frames • {shots} timed shots • {lines} timed lines");
        result.Data["films"]=films;
        result.Data["history"]=history;
        result.Data["local"]=films-history;
        result.Data["frames"]=frames;
        result.Data["shots"]=shots;
        result.Data["lines"]=lines;
        return result;
    }
}
