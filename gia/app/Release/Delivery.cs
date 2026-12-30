using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;
using static Gia.Repository;

namespace Gia;

/// Publish only the approved bytes, then make the local commit and its release tag recoverable.
internal sealed class Delivery(Context ctx,int n,string sha,Action<string>? reached)
{
    string Film => Master(ctx,n);
    string CardPath => Master(ctx,n,".md");
    string Checks => Master(ctx,n,".checks.json");
    string Draft => Part(ctx,n,"card.md");
    string Tag => $"refs/tags/part{n}";
    string[] Targets => [Film,CardPath,Checks];
    string[] Metadata => [Relative(ctx,CardPath),Relative(ctx,Checks)];
    string[] Changed => [..Metadata,Relative(ctx,Draft),Relative(ctx,Part(ctx,n,"notes.md"))];
    string[] Names => [Relative(ctx,Film),..Metadata];
    string Commit => Git(ctx,"log","-1","--format=%H","--diff-filter=A","--",Relative(ctx,Checks));
    string TagValue => Git(ctx,"for-each-ref","--format=%(objectname)",Tag);
    string Pending(string file) => PathIn(ctx,n,"publish-"+Path.GetFileName(file));

    void Mark(string step,JsonObject record)
    {
        Boundary(ctx,n,step,record);
        reached?.Invoke(step);
    }

    static bool Is(JsonObject record,JsonObject entry) =>
        entry.S("sha") == record.O("approval").S("approved_sha256") &&
        entry.S("manifest") == record.S("manifest_sha256");

    void CheckTargets()
    {
        Insist(!Targets.Any(Path.Exists) && Git(ctx,["ls-files","--",..Names]) == "","refusing to overwrite a released file");
        Insist(!Path.Exists(Finished(ctx,n)),"refusing an existing archive");
        Insist(TagValue == "" && Commit == "","conflicting release history");
        var trouble = Durable.Homes(ctx,n);
        if (trouble != null) throw Failure.Refuse(trouble);
    }

    void CheckStaging()
    {
        Insist(Git(ctx,["diff","--cached","--name-only","HEAD","--",..Changed]) == "","conflicting delivery index");
        Git(ctx,["reset","-q","HEAD","--",..Metadata]);
    }

    void WriteOnce(string path,string content)
    {
        if (Path.Exists(path)) Insist(Files.Sha(Ratchet.Local(path)) == Files.Digest(content),"conflicting delivery record "+path);
        else Write(ctx,path,content);
    }

    void CleanPublication()
    {
        if (Commit != "") return;
        CheckStaging();
        foreach (string path in Targets)
        {
            string source = path == Film ? Candidate(ctx,n) : Pending(path);
            if (Path.Exists(path)) Insist(Files.SameFile(source,path),"conflicting delivery file "+path);
        }
        foreach (string path in Targets)
            if (Path.Exists(path)) File.Delete(path);
        foreach (string path in new[] { Pending(CardPath),Pending(Checks) }) File.Delete(path);
    }

    /// Stop before publication if anything other than this release has used a target or changed its evidence.
    public void Publish(JsonObject verified)
    {
        var record = Ratchet.ReleaseRecord(ctx,n,verified);
        Revision(ctx,n,record.O("approval").S("commit"));
        CheckTargets();
        Ensure(ctx,ctx.PathTo("masters"));
        _ = Durable.Prepare(ctx,n,record);
        Mark("prepared",record);
        WriteOnce(Pending(CardPath),File.ReadAllText(Ratchet.Local(Draft)));
        WriteOnce(Pending(Checks),Text(record));
        var created = new List<string>();
        try
        {
            foreach (string path in Targets)
            {
                string source = path == Film ? Candidate(ctx,n) : Pending(path);
                Insist(Link(source,path),"refusing to overwrite "+path);
                created.Add(path);
                Files.Own(path,Path.GetDirectoryName(path)!);
            }
            Mark("published",record);
            Ratchet.Validate(record,n,Film,Relative(ctx,Film));
            Insist(Files.Sha(Draft) == Files.Sha(CardPath),"card changed during publication");
            Git(ctx,["add","-f","-N","--",..Changed]);
            Git(ctx,["commit","--only","-qm",$"Release {ctx.Settings.Text("series.name")} Part {n}","--",..Changed]);
        }
        catch (Exception error) when (error is Failure or IOException or UnauthorizedAccessException)
        {
            if (Commit == "")
            {
                CheckStaging();
                foreach (string path in created)
                {
                    string source = path == Film ? Candidate(ctx,n) : Pending(path);
                    if (Files.SameFile(source,path)) File.Delete(path);
                }
            }
            throw;
        }
        Mark("commit",record);
        Archive(record,false);
    }

    void Aside(string source,string target)
    {
        string folder = Path.GetDirectoryName(target)!;
        Ensure(ctx,folder);
        for (int number=1;;number++)
        {
            string place = number == 1 ? target :
                Files.Inside(folder,$"{Path.GetFileNameWithoutExtension(target)}-{number}{Path.GetExtension(target)}");
            if (!Link(source,place) && !Files.SameFile(source,place)) continue;
            reached?.Invoke("linked");
            Insist(Files.SameFile(source,place),"discard changed during cleanup");
            File.Delete(source);
            return;
        }
    }

    void AssertCommit(string commit)
    {
        Insist(commit.Length > 0 && (TagValue == "" || TagValue == commit),"conflicting release tag or missing release commit");
        Insist(Git(ctx,"ls-tree","HEAD","--",Relative(ctx,Film)) == "","the movie cannot be tracked by Git");
        foreach (string name in Changed)
        {
            var (_,hash) = Blob(ctx,commit,name);
            Insist(hash == Files.Sha(Ratchet.Local(ctx.PathTo(name))) &&
                Git(ctx,"diff","--name-only",commit,"HEAD","--",name) == "","changed release file "+name);
        }
        if (Git(ctx,["diff","--cached","--name-only","HEAD","--",..Changed]) != "")
        {
            Insist(Git(ctx,["diff","--cached","--name-only",commit+"^","--",..Changed]) == "",
                "conflicting release index");
            Git(ctx,["restore","--staged","--source=HEAD","--",..Changed]);
        }
    }

    void Archive(JsonObject record,bool done)
    {
        string commit = Commit;
        AssertCommit(commit);
        var data = Durable.Verify(ctx,n,record);
        var marker = Data.Object(new { episode = n,sha256 = sha,commit,manifest_sha256 = record.S("manifest_sha256") });
        if (done)
        {
            Insist(JsonNode.DeepEquals(marker,Ratchet.Read(Finished(ctx,n))),"missing or changed archive marker");
            Insist(TagValue == commit,"changed release tag");
            return;
        }
        foreach (string file in Targets)
        {
            string source = file == Film ? Candidate(ctx,n) : Pending(file);
            if (!Path.Exists(source)) continue;
            Insist(Files.SameFile(source,file),"delivery alias changed");
            File.Delete(source);
        }
        if (!Path.Exists(Finished(ctx,n)))
        {
            Mark("cleanup",record);
            foreach (var item in data.A("discarded").Select(Data.Obj))
            {
                string name = item.S("path"),path = Local(ctx.Film,name);
                if (!Path.Exists(path)) continue;
                Insist(item.S("storage") == "discarded" && Files.Regular(path) &&
                    new FileInfo(path).Length == item.N("size") && Files.Sha(path) == item.S("sha256"),
                    "changed work file "+name);
                Aside(path,Local(Work(ctx,n,"discard"),name));
            }
            Mark("rename",record);
            Write(ctx,Finished(ctx,n),Text(marker),readOnly:true);
        }
        Insist(JsonNode.DeepEquals(marker,Ratchet.Read(Finished(ctx,n))),"conflicting archive marker");
        _ = Durable.Verify(ctx,n,record);
        if (TagValue == "")
        {
            Mark("tag",record);
            Git(ctx,"update-ref",Tag,commit,new string('0',commit.Length));
        }
        Insist(TagValue == commit,"conflicting release tag");
        Mark("verified",record);
    }

    /// Return false only when an interrupted publication can safely restart at delivery.
    public bool Resume(JsonObject entry,JsonObject verified)
    {
        Insist(entry.S("sha") == sha,"release SHA mismatch");
        if (entry.S("step") is "prepared" or "published" && Commit == "")
        {
            var record = Ratchet.ReleaseRecord(ctx,n,verified);
            record["schema"] = 2;
            record["contract"] = Contracts.Identity(n);
            record["manifest_sha256"] = entry.S("manifest");
            Insist(Is(record,entry),"wrong approval for interrupted release");
            _ = Durable.Verify(ctx,n,record,true);
            var expected = new[] { (CardPath,File.ReadAllText(Ratchet.Local(Draft))),(Checks,Text(record)) };
            foreach (var (file,contents) in expected)
            {
                string path = Pending(file);
                if (Path.Exists(path)) Insist(Files.Sha(Ratchet.Local(path)) == Files.Digest(contents),"conflicting delivery record");
            }
            CleanPublication();
            return false;
        }
        var release = Ratchet.Read(Checks);
        Insist(Is(release,entry),"not a matching interrupted release");
        Ratchet.Validate(release,n,Film,Relative(ctx,Film));
        Archive(release,entry.S("step") == "verified");
        return true;
    }

    public string Withdraw()
    {
        Insist(!Path.Exists(Finished(ctx,n)) && !Targets.Any(Path.Exists) && Git(ctx,["ls-files","--",..Names]) == "" &&
            Commit == "","the film is already published, so its approval stands");
        string? approved = Recovery.Approved(ctx,n);
        Insist(approved != null,"no movie of this part is approved");
        Insist(sha == approved,$"the approved movie is {approved}, name exactly that one");
        string folder = Work(ctx,n,"checks/withdrawn",DateTime.UtcNow.ToString("yyyyMMddTHHmmssfffffffZ")+"-"+sha[..12]);
        Insist(!Path.Exists(folder),"withdrawal record already exists");
        Ensure(ctx,folder);
        var last = Last(ctx,n);
        if (last != null && last.S("step") != "withdrawn")
        {
            Insist(last.S("sha") == sha,"release SHA mismatch");
            Mark("withdrawn",Data.Object(new { verified = new { master_sha256 = sha },manifest_sha256 = last.S("manifest") }));
        }
        foreach (var path in new[] { Manifest(ctx,n),Pending(CardPath),Pending(Checks) })
            if (Path.Exists(path)) File.Move(path,Files.Inside(folder,Path.GetFileName(path)));
        Directory.Move(Work(ctx,n,"checks/release"),Files.Inside(folder,"release"));
        return Relative(ctx,folder);
    }
}
