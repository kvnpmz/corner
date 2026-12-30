using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Microsoft.Data.Sqlite;
using static Gia.SessionSources;

namespace Gia;

internal interface IGooseReader : ISessionReader
{
    Dictionary<string,GooseWindow> Windows(Context ctx,HashSet<string>? ids);
    (int Said,double Cost,string[] Models) Spending(Context ctx,string[] ids,double start,double end);
    double AstraCost(Context ctx,string[] ids);
}

internal sealed record GooseWindow(string Id,string Name,string Created,string Updated,long[] Times,
    (long At,int Count)[] Human,string First);

/// Read the configured message store without creating a database or permitting a write.
internal sealed class GooseSessions : IGooseReader
{
    static readonly Regex Turn=new("<turn-context>.*?</turn-context>",RegexOptions.Singleline | RegexOptions.NonBacktracking);

    static SqliteConnection Connect(Context ctx)
    {
        string path=Source(ctx,"goose_db");
        if (!Files.Regular(path)) throw Failure.Missing($"Goose session database is missing: {path}");
        var db=new SqliteConnection(new SqliteConnectionStringBuilder
        {
            DataSource=path,Mode=SqliteOpenMode.ReadOnly,Pooling=false,Cache=SqliteCacheMode.Private,DefaultTimeout=60
        }.ToString());
        try
        {
            db.Open();
            using var command=db.CreateCommand();
            command.CommandText="PRAGMA query_only = 1; PRAGMA temp_store = MEMORY";
            command.ExecuteNonQuery();
            return db;
        }
        catch { db.Dispose(); throw; }
    }

    static IEnumerable<object[]> Rows(SqliteConnection db,string sql,params (string Name,object Value)[] values)
    {
        using var command=db.CreateCommand();
        command.CommandText=sql;
        foreach (var (name,value) in values) command.Parameters.AddWithValue("$"+name,value);
        using var rows=command.ExecuteReader();
        while (rows.Read())
        {
            var row=new object[rows.FieldCount];
            rows.GetValues(row);
            yield return row;
        }
    }

    static string[] Human(object content)
    {
        if (content is not string text) return [];
        JsonNode? value;
        try { value=JsonNode.Parse(text,documentOptions:new JsonDocumentOptions { AllowDuplicateProperties=false }); }
        catch (JsonException) { return []; }
        return Blocks(value).Where(b=>Text(b["type"])=="text").Select(b=>Turn.Replace(Text(b["text"]),"").Trim())
            .Where(s=>s.Length>0 && !s.StartsWith("Conversation context from goose",StringComparison.Ordinal)).ToArray();
    }

    static IEnumerable<(string Id,string Name,string Created,string Updated)> Sessions(SqliteConnection db,string cutoff)
    {
        const string sql="SELECT id,name,created_at,updated_at FROM sessions WHERE created_at >= $cutoff ORDER BY created_at";
        return Rows(db,sql,("cutoff",cutoff)).Select(row=>(row[0].ToString()!,row[1].ToString()!,row[2].ToString()!,row[3].ToString()!));
    }

    public Dictionary<string,GooseWindow> Windows(Context ctx,HashSet<string>? ids)
    {
        var data=new Dictionary<string,GooseWindow>();
        if (ids is { Count:0 }) return data;
        using var db=Connect(ctx);
        const string sql="""
            SELECT created_timestamp,role,CASE WHEN role='user' THEN content_json END
            FROM messages WHERE session_id=$id ORDER BY created_timestamp,id
            """;
        foreach (var (id,name,created,updated) in Sessions(db,Cutoff(ctx)))
        {
            if (ids!=null && !ids.Contains(id)) continue;
            var times=new SortedSet<long>();
            var human=new List<(long At,int Count)>();
            string? first=null;
            foreach (var row in Rows(db,sql,("id",id)))
            {
                if (row[0] is DBNull) continue;
                long at=(long)Convert.ToDouble(row[0],System.Globalization.CultureInfo.InvariantCulture);
                times.Add(at);
                if (row[1] as string!="user") continue;
                var words=Human(row[2]);
                if (words.Length==0) continue;
                human.Add((at,words.Length));
                first??=words[0];
            }
            data[id]=new(id,name,created,updated,[..times],[..human],first ?? "");
        }
        return data;
    }

    internal static double Overlap(double a,double b,double c,double d) => Math.Max(0,Math.Min(b,d)-Math.Max(a,c));

    internal static (long Start,long End)[] Busy(IEnumerable<GooseWindow> data)
    {
        var spans=data.SelectMany(s=>s.Times.Zip(s.Times.Skip(1))).Where(p=>p.Second-p.First is >0 and <300).Order();
        var merged=new List<(long Start,long End)>();
        foreach (var (a,b) in spans)
        {
            if (merged.Count>0 && a<=merged[^1].End) merged[^1]=(merged[^1].Start,Math.Max(merged[^1].End,b));
            else merged.Add((a,b));
        }
        return [..merged];
    }

    internal static (double Hours,int Human) Stats(IEnumerable<GooseWindow> data,(long Start,long End)[] busy,double start,double end)
    {
        double seconds=busy.Sum(s=>Overlap(s.Start,s.End,start,end));
        int messages=data.SelectMany(s=>s.Human).Where(m=>m.At>=start && m.At<end).Sum(m=>m.Count);
        return (Round(seconds/3600,2),messages);
    }

    public IEnumerable<SessionOpening> Openings(Context ctx)
    {
        using var db=Connect(ctx);
        const string prompt="SELECT content_json FROM messages WHERE session_id=$id AND role='user' ORDER BY id";
        const string links="""
            SELECT json_extract(metadata_json,'$.inference.provider'),
              json_extract(metadata_json,'$.inference.providerSessionId'), min(id)
            FROM messages WHERE session_id=$id AND role='assistant' AND json_valid(metadata_json)
              AND metadata_json LIKE '%providerSessionId%' GROUP BY 1,2 ORDER BY 3
            """;
        bool metadata=Rows(db,"PRAGMA table_info(messages)").Any(c=>c[1].ToString()=="metadata_json");
        foreach (var (id,name,_,_) in Sessions(db,Cutoff(ctx)))
        {
            string first=Rows(db,prompt,("id",id)).SelectMany(row=>Human(row[0])).FirstOrDefault() ?? "";
            var threads=new List<(string,string)>();
            if (metadata)
                foreach (var row in Rows(db,links,("id",id)))
                    if (row[1] is string thread && Identifier(thread))
                        threads.Add((row[0].ToString()!.Contains("claude",StringComparison.Ordinal) ? "claude" : "codex",thread));
            yield return new(id,first,name,Threads:threads.ToArray());
        }
    }

    public (int Said,double Cost,string[] Models) Spending(Context ctx,string[] ids,double start,double end)
    {
        int said=0;
        double cost=0;
        var models=new SortedSet<string>(StringComparer.Ordinal);
        if (ids.Length==0) return (0,0,[]);
        using var db=Connect(ctx);
        const string user="SELECT content_json FROM messages WHERE session_id=$id AND role='user' AND created_timestamp BETWEEN $a AND $b";
        const string ledger="SELECT model,cost FROM usage_ledger WHERE session_id=$id AND created_timestamp BETWEEN $a AND $b";
        foreach (string id in ids)
        {
            said+=Rows(db,user,("id",id),("a",start),("b",end)).Count(r=>Human(r[0]).Length>0);
            foreach (var row in Rows(db,ledger,("id",id),("a",start),("b",end)))
            {
                if (row[0] is string name) models.Add(name);
                if (row[1] is not DBNull) cost+=Convert.ToDouble(row[1],System.Globalization.CultureInfo.InvariantCulture);
            }
        }
        return (said,cost,models.ToArray());
    }

    public double AstraCost(Context ctx,string[] ids)
    {
        if (ids.Length==0) return 0;
        using var db=Connect(ctx);
        var binds=ids.Distinct().Select((id,i)=>(Name:"sid"+i,Value:(object)id)).ToArray();
        string marks=string.Join(',',binds.Select(bind=>"$"+bind.Name));
        string sql=$"SELECT coalesce(sum(cost),0) FROM usage_ledger WHERE model='gpt-6.3-astra' AND session_id IN ({marks})";
        return Round(Convert.ToDouble(Rows(db,sql,binds).Single()[0],System.Globalization.CultureInfo.InvariantCulture),2);
    }
}
