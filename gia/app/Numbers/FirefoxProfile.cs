using Microsoft.Data.Sqlite;

namespace Gia;

/// Only the temporary copy is opened as a database or passed to Firefox.
public static class FirefoxProfile
{
    static readonly string[] Sites=["studio.youtube.com","www.youtube.com","www.instagram.com","www.tiktok.com"];

    public static string? Find(string home,string name,string? selected)
    {
        static string? Existing(string folder) => Path.IsPathFullyQualified(folder) && Directory.Exists(folder) &&
            Files.Regular(Path.Combine(folder,"cookies.sqlite")) ? Path.GetFullPath(folder) : null;
        if (!string.IsNullOrWhiteSpace(selected))
            return Existing(selected.StartsWith("~/",StringComparison.Ordinal) ? Path.Combine(home,selected[2..]) : selected);
        string root=Path.Combine(home,".mozilla","firefox"),file=Path.Combine(root,"profiles.ini");
        if (!File.Exists(file)) return null;
        var fields=new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase);
        foreach (string line in File.ReadLines(file).Append("[]").Select(s=>s.Trim()))
        {
            if (line.StartsWith('['))
            {
                if (fields.GetValueOrDefault("Name")==name && fields.TryGetValue("Path",out string? path) && path.Length>0)
                {
                    string location=fields.GetValueOrDefault("IsRelative")=="0" ? path : Path.Combine(root,path);
                    if (Existing(location) is string found) return found;
                }
                fields.Clear();
            }
            else if (line.IndexOf('=') is int split && split>0) fields[line[..split].Trim()]=line[(split+1)..].Trim();
        }
        return null;
    }

    static void CopyFile(string source,string target,string name)
    {
        string file=Path.Combine(source,name);
        if (Files.Regular(file)) File.Copy(file,Path.Combine(target,name));
    }

    static void CopySite(string source,string target)
    {
        if (!Directory.Exists(source) || new DirectoryInfo(source).LinkTarget!=null) return;
        Directory.CreateDirectory(target);
        foreach (var file in new DirectoryInfo(source).EnumerateFileSystemInfos())
        {
            if (file.LinkTarget!=null || file.Name=="cache") continue;
            if (file is DirectoryInfo) CopySite(file.FullName,Path.Combine(target,file.Name));
            else CopyFile(source,target,file.Name);
        }
    }

    public static void Snapshot(string source,string destination,CancellationToken cancel)
    {
        if (!Directory.Exists(destination) || Directory.EnumerateFileSystemEntries(destination).Any())
            throw new CaptureProblem("Expected an empty temporary profile.");
        for (int attempt=1;;attempt++)
        {
            cancel.ThrowIfCancellationRequested();
            try
            {
                foreach (string suffix in new[]{"","-wal","-shm"}) CopyFile(source,destination,"cookies.sqlite"+suffix);
                using var db=new SqliteConnection(new SqliteConnectionStringBuilder
                {
                    DataSource=Path.Combine(destination,"cookies.sqlite"),Mode=SqliteOpenMode.ReadWrite,Pooling=false,DefaultTimeout=2
                }.ToString());
                db.Open();
                using var check=db.CreateCommand();
                check.CommandText="PRAGMA trusted_schema=OFF; SELECT 1 FROM moz_cookies LIMIT 1";
                check.ExecuteScalar();
                break;
            }
            catch (Exception e) when (e is SqliteException or IOException)
            {
                if (attempt==4) throw new CaptureProblem("Could not snapshot the signed-in Firefox profile.");
                foreach (string suffix in new[]{"","-wal","-shm","-journal"}) File.Delete(Path.Combine(destination,"cookies.sqlite"+suffix));
                Task.Delay(200,cancel).GetAwaiter().GetResult();
            }
        }
        foreach (string name in new[]{"storage.sqlite","permissions.sqlite","content-prefs.sqlite"}) CopyFile(source,destination,name);
        string storage=Path.Combine(source,"storage");
        if (new DirectoryInfo(storage).LinkTarget!=null || new DirectoryInfo(Path.Combine(storage,"default")).LinkTarget!=null) return;
        foreach (string host in Sites)
        {
            cancel.ThrowIfCancellationRequested();
            string relative=Path.Combine("storage","default","https+++"+host);
            CopySite(Path.Combine(source,relative),Path.Combine(destination,relative));
        }
    }
}
