using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Identify the film facts used to match posts without opening the movie when its length is on record.
public sealed partial class BatchFilm
{
    internal string? MatchKey()
    {
        if (Movie==null) return null;
        var length=GivenSeconds();
        string key=length?.ToString("R",System.Globalization.CultureInfo.InvariantCulture) ?? Files.Sha(Movie);
        return string.Join('\0',Movie,State,Finished(),key,card,lines==null ? "" : Files.Sha(lines));
    }
}

/// Reuse post matches only while all of their inputs still agree with the files.
internal sealed class BatchView(BatchStore store,BatchCapture[] captures)
{
    public string PathName => store.PathAt(".readings");

    internal string Key()
    {
        var key=new StringBuilder();
        void Add(string? value) => key.Append(value?.Length ?? -1).Append(':').Append(value);
        void Source(string path) => Add(BatchStore.Existing(path)==null ? null : Files.Sha(path));
        Add(typeof(BatchView).Module.ModuleVersionId.ToString());
        string path=Environment.GetEnvironmentVariable("PATH") ?? "";
        Add(path);
        foreach (var folder in path.Split(Path.PathSeparator))
        {
            string probe=Path.Combine(folder,"ffprobe");
            if (File.Exists(probe)) Add(File.GetLastWriteTimeUtc(probe).Ticks.ToString());
        }
        Source(store.PathAt(BatchLinks.FileName));
        foreach (var capture in captures)
        {
            Add(capture.Site);
            Add(capture.Name);
            Add(BatchStore.Iso(capture.Observed));
            Add(capture.Through);
            Source(Files.Inside(capture.Folder,SavedNumbers.Raw[capture.Site]));
            if (SavedNumbers.Panel(capture.Site) is string file) Source(Files.Inside(capture.Folder,file));
        }
        var records=new BatchRecords(store);
        foreach (int n in BatchFilm.Parts(store.Context))
        {
            var film=new BatchFilm(store.Context,n);
            var record=records.Load(n);
            Add(n.ToString());
            Add(film.Accepts(record) ? film.MatchKey() : null);
            Add(record?["film"]?.ToJsonString());
            Add(record?["described"]?.ToJsonString());
        }
        return Files.Digest(key.ToString());
    }

    internal BatchData? Read(string key)
    {
        if (BatchStore.Existing(PathName)==null) return null;
        try
        {
            string[] parts=File.ReadAllText(PathName).Split('\n',3);
            if (parts is not [var expected,var hash,var payload] || expected!=key || hash!=Files.Digest(key+payload)) return null;
            var data=JsonNode.Parse(payload).Obj();
            var posts=data.A("posts").Select(Data.Obj).ToDictionary(p=>(p.S("platform"),p.S("id")));
            static Dictionary<int,JsonObject> Rows(JsonObject items) => items.ToDictionary(k=>int.Parse(k.Key),k=>k.Value.Obj());
            return new(captures,posts,Rows(data.O("matches")),Rows(data.O("table")));
        }
        catch (Exception e) when (e is JsonException or IOException or FormatException or Failure or ArgumentException)
        {
            return null;
        }
    }

    internal void Store(string key,BatchData data)
    {
        if (key!=Key()) return;
        string text=JsonSerializer.Serialize(new { posts=data.Posts.Values,matches=data.Matches,table=data.Table },Files.Json);
        store.Write(PathName,key+"\n"+Files.Digest(key+text)+"\n"+text);
    }
}
