using Microsoft.Data.Sqlite;
using System.Text.Json.Nodes;
using static Gia.NumbersStore;

namespace Gia;

/// Rebuild the private SQL tables from verified files. Reports and history always read the files.
public static class NumbersIndex
{
    static readonly Dictionary<string,string[]> Tables=new()
    {
        ["youtube"]=["account","profile","recent_video_analytics","all_video_analytics_90d","posts_90d","changes"],
        ["instagram"]=["account_90d","account_30d","profile","reels_90d","posts_90d","top5_by_plays","inventory_window","changes"],
        ["tiktok"]=["account_90d","profile","video_metrics_90d","posts_90d","video_insights","traffic_sources","changes"]
    };

    public static Result Refill(Context ctx)
    {
        var store=new NumbersStore(ctx,new NumbersDesktop(ctx));
        using var hold=store.Claim();
        string target=store.At("numbers.sqlite"),tmp=store.At("."+Path.GetRandomFileName());
        _=Has(target);
        foreach (string ending in new[]{"-shm","-wal","-journal"})
            if (Has(target+ending)) throw Failure.Refuse("Close other readers of the numbers database before refilling it.");
        try
        {
            using (store.Create(tmp)) {}
            Result result=Fill(store,tmp);
            File.Move(tmp,target,true);
            result.Artifacts["index"]=target;
            return result;
        }
        finally { File.Delete(tmp); }
    }

    static Result Fill(NumbersStore store,string temp)
    {
        using var db=new SqliteConnection(new SqliteConnectionStringBuilder
        {
            DataSource=temp,Mode=SqliteOpenMode.ReadWrite,Pooling=false,Cache=SqliteCacheMode.Private
        }.ToString());
        db.Open();
        using var cmd=db.CreateCommand();
        cmd.CommandText="""
            PRAGMA journal_mode=OFF;
            PRAGMA temp_store=MEMORY;
            PRAGMA trusted_schema=OFF;
            CREATE TABLE runs (run TEXT PRIMARY KEY, day TEXT, status TEXT);
            CREATE TABLE channels (run TEXT, site TEXT, source TEXT, observed TEXT, through TEXT,
                views INTEGER, followers INTEGER, PRIMARY KEY (run,site));
            CREATE TABLE posts (source TEXT, site TEXT, url TEXT, published TEXT, title TEXT, views INTEGER,
                reading TEXT, PRIMARY KEY (source,site,url));
            CREATE INDEX by_post ON posts(site,url,source);
            CREATE TABLE exports (source TEXT, site TEXT, name TEXT, position INTEGER, fields TEXT,
                PRIMARY KEY(source,site,name,position));
            CREATE TABLE files (path TEXT PRIMARY KEY, sha256 TEXT);
            """;
        cmd.ExecuteNonQuery();
        using var write=db.BeginTransaction();
        cmd.Transaction=write;
        void Insert(string table,params object?[] values)
        {
            cmd.Parameters.Clear();
            var names=Enumerable.Range(0,values.Length).Select(i=>"$v"+i).ToArray();
            cmd.CommandText=$"INSERT INTO {table} VALUES ({string.Join(',',names)})";
            for (int i=0;i<names.Length;i++) cmd.Parameters.AddWithValue(names[i],values[i] ?? DBNull.Value);
            cmd.ExecuteNonQuery();
        }
        var hashes=new Dictionary<string,string>();
        string Name(string path) => Path.GetRelativePath(store.Root,path);
        void Remember(string path)
        {
            string hash=Files.Sha(path);
            hashes.Add(path,hash);
            Insert("files",Name(path),hash);
        }
        int count=0,channels=0,posts=0,entries=0;
        void Export(string source,string folder,string site,string file)
        {
            string path=store.At(folder,file+".csv");
            if (!Has(path)) return;
            Remember(path);
            int index=0;
            foreach (var row in SavedNumbers.Read(path))
            {
                Insert("exports",source,site,file,++index,Data.Object(row).ToJsonString(Files.Json));
                entries++;
            }
        }
        var used=new HashSet<string>();
        void Index(string folder,bool initial)
        {
            string name=initial ? Baseline : Name(folder);
            if (!initial) Remember(store.At(folder,"status.json"));
            JsonObject status=initial ? [] : State(folder);
            Insert("runs",name,initial ? Baseline : DayOf(folder),status.ToJsonString(Files.Json));
            count++;
            Export(name,folder,"all","matched_posts");
            foreach (string site in Sites)
            {
                var information=status.O(site);
                if (!initial && information.S("status")!="ok") continue;
                string location=initial ? store.At(site) : Site(store.Root,folder,site);
                if (initial && !Has(store.At(site,SavedNumbers.Raw[site]))) continue;
                string source=initial ? Baseline : Name(Path.GetDirectoryName(location)!);
                bool add=used.Add(location);
                if (add)
                    foreach (string file in Tables[site]) Export(source,location,site,file);
                var (views,followers,through)=NumbersReport.Account(location);
                string? observed=information["profile_observed"]?.Str() ?? information["verified"]?.Str();
                Insert("channels",name,site,source,observed,through,views,followers);
                channels++;
                if (!add) continue;
                foreach (var (url,data) in SavedNumbers.Posts(location))
                {
                    Insert("posts",source,site,url,data.S("date"),data.S("title"),data["views"]?.Int(),data.ToJsonString(Files.Json));
                    posts++;
                }
            }
        }
        if (Sites.Any(site=>Has(store.At(site,SavedNumbers.Raw[site])))) Index(store.Root,true);
        foreach (string run in store.Runs().Reverse()) Index(run,false);
        foreach (var (path,hash) in hashes)
            if (!Files.Singular(path) || Files.Sha(path)!=hash) throw Failure.Refuse("The saved tables changed during indexing. Retry.");
        write.Commit();
        cmd.Transaction=null;
        cmd.Parameters.Clear();
        cmd.CommandText="PRAGMA quick_check";
        if (cmd.ExecuteScalar() as string!="ok") throw new Failure("The new numbers index failed its integrity check.");
        var result=new Result().Note($"Reindexed {count} runs, {channels} channels, {posts} post readings and {entries} exported rows.");
        result.Data["runs"]=count;
        result.Data["channels"]=channels;
        result.Data["posts"]=posts;
        result.Data["rows"]=entries;
        return result;
    }
}
