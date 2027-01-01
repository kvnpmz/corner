using System.Text.Json.Nodes;
namespace Gia.Tests;

internal sealed class ReleaseProject : IDisposable
{
    public string Root { get; }
    public Context Film(int n) => new(Root,["release",n.ToString()]) { Episode = n };
    public string At(params string[] parts) => Path.Combine([Root,..parts]);
    public string Git(params string[] args) => Repository.Git(Film(16),args);

    public ReleaseProject()
    {
        string home = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        Root = Directory.CreateDirectory(Files.Inside(home,".build","tmp",Path.GetRandomFileName())).FullName;
        var env = new Dictionary<string,string?>
        {
            ["GIT_CEILING_DIRECTORIES"] = Path.GetDirectoryName(Root),["GIT_CONFIG_NOSYSTEM"] = "1",
            ["GIT_CONFIG_GLOBAL"] = "/dev/null",["GIT_DIR"] = null,["GIT_INDEX_FILE"] = null,
            ["GIT_WORK_TREE"] = null,["GIT_COMMON_DIR"] = null,["GIT_OBJECT_DIRECTORY"] = null,
            ["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = null,["GIT_CONFIG_COUNT"] = "0",["GIT_CONFIG_PARAMETERS"] = null
        };
        ProcessTool.Run("git",["init","-q","--template="],Root,env:env).Require("git init");
        Files.Write(At("gia.toml"),"[series]\nname = \"GIA\"\n");
        Files.Write(At(".gitignore"),"**/out/\n**/media/\n*.mp4\n.build/\n");
        Files.Write(At("app/demo.cs"),"original engine");
        Files.Write(At("house/common.lua"),"return {}\n");
        Files.Write(At("unrelated"),"original text");
        Git("config","user.name","Local tests");
        Git("config","user.email","local@invalid.example");
        Git("add","--",".");
        Git("commit","-qm","initial");
    }

    public Context Start(int n)
    {
        var ctx = Film(n);
        Files.Write(Path.Combine(ctx.Film,"script.md"),$"Script {n}");
        Files.Write(Path.Combine(ctx.Film,"card.md"),Card.Heading(ctx,n,"Rubber stamp")+"\n"+
            "Story • A frog signs a lease.\nCast • Marv\nWardrobe • Suit\nEnding • The lease croaks.\n"+
            "Worth copying • marsh, swamp (set.lua swamp); stamp, rubber seal (set.lua seal)\n");
        Files.Write(Path.Combine(ctx.Film,"checks.lua"),"return {}\n");
        Files.Write(Path.Combine(ctx.Film,"set.lua"),"return { swamp = {}, seal = {} }\n");
        Files.Write(Path.Combine(ctx.Film,"notes.md"),$"## Candidate {Sha(n)}\nThe bounce lands on the beat.\n");
        Files.Save(Contracts.Contract(ctx,n),Contracts.Identity(n));
        Files.Save(Contracts.Installation(ctx,n),new { episode = n,contract = Contracts.Current,schema = 1,force = true,deep = true,
            reviews = Contracts.Reviews.Select(name => new { name,required = true }).ToArray() });
        return ctx;
    }

    public static string Sha(int n) => Files.Digest("candidate"+n);

    public static void Conform(Context ctx)
    {
        var before = Inputs.Fingerprint(ctx);
        var (saved,recovery) = Inputs.Manifest(ctx,before);
        var tooling = before.Where(p => Inputs.Tool(p.Key)).ToDictionary(x => x.Key,x => x.Value.Str());
        var direction = Data.Object(new { version = 2,inputs = before,saved,recovery,tooling });
        string path = Path.Combine(ctx.Out,"direction.json");
        Files.Save(path,direction);
        Files.Save(Path.Combine(ctx.Out,"prepared.json"),new { direction = Files.Sha(path) });
        Files.Write(Path.Combine(ctx.Out,"candidate.srt"),"A lease\n");
    }

    public Context Ready(int n,Action<Context>? setup=null,byte[]? movie=null,string? file=null)
    {
        var ctx = Start(n);
        setup?.Invoke(ctx);
        Prepare.Record(ctx,n,() => Conform(ctx),_ => {});
        string path = Path.Combine(ctx.Out,file ?? $"candidate_{n}.mp4");
        if (movie==null) Files.Write(path,"candidate"+n);
        else File.WriteAllBytes(path,movie);
        string sha = Files.Sha(path),name = Path.GetRelativePath(Root,path);
        Files.Write(Path.Combine(ctx.Out,"candidate.sha256"),sha+"  "+name+"\n");
        var (checks,render) = RatchetTests.Sample();
        checks["file"] = name;
        checks["sha256"] = sha;
        checks["bytes"] = new FileInfo(path).Length;
        render["movie"] = sha;
        render["gpu"] = "fixture";
        Files.Save(Path.Combine(ctx.Out,"checks/checks.json"),checks);
        Files.Save(Path.Combine(ctx.Out,"checks/render.json"),render);
        string proof = Path.Combine(ctx.Out,"checks/evidence-index.json");
        string[] passed = ["engine-check","video-normal","video-deep",..Contracts.Reviews.Select(s => "review-"+s),"review-custom"];
        Files.Save(proof,new { episode = n,passed,sha256 = sha });
        var packet = Data.Object(new { episode = n,candidate = new { path = name,sha256 = sha },
            evidence = new { path = Path.GetRelativePath(Root,proof),sha256 = Files.Sha(proof),passed },
            measurements = new {},history = new {},listening = new {},comparison = new {},
            coverage = new {},warnings = new object[0],speech = new object[0] });
        Files.Save(Path.Combine(ctx.Out,"checks",Packet.Record),packet);
        Files.Write(Path.Combine(ctx.Out,"checks",Packet.Page),Packet.Render(packet));
        Packet.Insist(ctx,n,sha);
        return ctx;
    }

    public void Dispose() => Directory.Delete(Root,true);
}
