using Microsoft.Data.Sqlite;

namespace Gia.Tests;

public sealed class FirefoxProfileTests
{
    [Fact]
    public void NamedAbsoluteAndOverrideProfilesRequireACookieStore()
    {
        using var f=new NumbersFixture();
        var home=f.Project;
        string root=Path.Combine(home,".mozilla","firefox");
        string path=Path.Combine(root,"owner");
        Directory.CreateDirectory(path);
        File.WriteAllText(Path.Combine(root,"profiles.ini"),
            $"[Profile0]\nName=Wrong\nPath=missing\n[Profile1]\nName=Fixture\nPath=owner\n[Profile2]\nName=Absolute\nIsRelative=0\nPath={path}\n");
        Assert.Null(FirefoxProfile.Find(home,"Fixture",null));
        File.WriteAllText(Path.Combine(path,"cookies.sqlite"),"fixture");
        Assert.Equal(path,FirefoxProfile.Find(home,"Fixture",null));
        Assert.Equal(path,FirefoxProfile.Find(home,"Absolute",null));
        Assert.Equal(path,FirefoxProfile.Find(home,"Wrong","~/.mozilla/firefox/owner"));
        Assert.Null(FirefoxProfile.Find(home,"Fixture",Path.Combine(home,"missing")));
        Assert.Null(FirefoxProfile.Find(home,"Not present",null));
    }

    [Fact]
    public void SnapshotUsesOnlyPrivateDashboardDataAndSkipsLinksAndCaches()
    {
        using var f=new NumbersFixture();
        string original=f.Folder("source"),copy=f.Folder("temporary");
        string source=Path.Combine(original,"cookies.sqlite");
        using var db=new SqliteConnection(new SqliteConnectionStringBuilder {DataSource=source,Pooling=false}.ToString());
        db.Open();
        using var query=db.CreateCommand();
        query.CommandText="PRAGMA journal_mode=WAL; CREATE TABLE moz_cookies (id INTEGER); INSERT INTO moz_cookies VALUES (42);";
        query.ExecuteNonQuery();
        string before=Files.Sha(source);
        string site="storage/default/https+++www.tiktok.com/";
        foreach (string file in new[]{site+"data",site+"cache/data","storage/default/https+++other.invalid/data","logins.json","key4.db"})
            Files.Write(Path.Combine(original,file),"fixture");
        File.CreateSymbolicLink(Path.Combine(original,site+"link"),source);
        Assert.Throws<CaptureProblem>(()=>FirefoxProfile.Snapshot(original,original,default));
        FirefoxProfile.Snapshot(original,copy,default);
        Assert.Equal(before,Files.Sha(source));
        Assert.True(File.Exists(Path.Combine(copy,site+"data")));
        foreach (string file in new[]{site+"link",site+"cache/data","storage/default/https+++other.invalid/data","logins.json","key4.db"})
            Assert.False(File.Exists(Path.Combine(copy,file)));
        using var clone=new SqliteConnection(new SqliteConnectionStringBuilder {DataSource=Path.Combine(copy,"cookies.sqlite"),Pooling=false}.ToString());
        clone.Open();
        using var verify=clone.CreateCommand();
        verify.CommandText="SELECT id FROM moz_cookies";
        Assert.Equal(42L,verify.ExecuteScalar());
    }
}
