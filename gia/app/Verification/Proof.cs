using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Verification
{
    public static string Receipt(Context ctx,bool full=true) =>
        Files.Inside(ctx.Out,"checks",full ? "evidence-index.json" : "pre-render.json");

    internal static string Hash(string path)
    {
        if (!Files.Regular(path)) throw Failure.Refuse("Restore the regular file "+path);
        return Files.Sha(path);
    }

    static string Relative(Context ctx,string path) => Path.GetRelativePath(ctx.Root,path);
    static bool Missing(Exception e) => e is Failure or IOException or ArgumentException or InvalidOperationException or
        UnauthorizedAccessException or JsonException or InvalidDataException or KeyNotFoundException or FormatException or OverflowException;

    /// Bind the edit to live source files, selected takes, compiled tracks and a usable independent copy of untracked inputs.
    public static JsonObject Sources(Context ctx)
    {
        Inputs.Built(ctx);
        string file(string name) => Files.Inside(ctx.Out,name);
        string direction=file("direction.json"),prepared=file("prepared.json");
        var result=new JsonObject
        {
            [Relative(ctx,direction)]=Hash(direction),
            [Relative(ctx,prepared)]=Hash(prepared)
        };
        var receipt=Ratchet.Read(direction);
        var mix=Ratchet.Read(prepared);
        Require(JsonNode.DeepEquals(mix,Directed.Binding(ctx)) &&
            mix.O("stems").Keys().ToHashSet().SetEquals(Mixer.Layers.Where(k=>k!="mix")),prepared,"stale preparation or missing stem receipts");
        var current=Inputs.Fingerprint(ctx);
        var inputs=receipt.O("inputs");
        foreach (string name in current.Keys().Union(inputs.Keys()))
            Require(JsonNode.DeepEquals(current[name],inputs[name]),name,$"changed, run gia build {ctx.Episode} prep");
        var tools=Object(inputs.Where(p=>Inputs.Tool(p.Key)).ToDictionary());
        Require(JsonNode.DeepEquals(receipt["tooling"],tools),"direction","stale tool or receipt");
        Inputs.Verify(ctx,receipt);
        string[] outputs=["cues.json","voices.json","performance.json","shots.json","cameras.json","animation.json",
                          "articulation.json","candidate.srt"];
        Require(receipt.O("outputs").Keys().ToHashSet().SetEquals(outputs),"direction","missing compiled output");
        foreach (string name in outputs)
            Require(Hash(file(name))==receipt.O("outputs").S(name),name,$"changed, run gia build {ctx.Episode} prep");
        result["checker"]=Kept.Digest(Object(inputs.Where(p=>p.Key.StartsWith("app/Checks/") || p.Key.StartsWith("compiled/")).ToDictionary()));
        return result;
    }

    /// Check every pose and the exact stills and sheets produced for the selected movie.
    public static JsonObject Evidence(Context ctx,string? movie)
    {
        string FileAt(string name) => Files.Inside(ctx.Out,name);
        string Check(string name) => FileAt("checks/"+name);
        var result=new JsonObject();
        string Keep(string path)
        {
            string key=Relative(ctx,path);
            if (!result.ContainsKey(key)) result[key]=Hash(path);
            return result.S(key);
        }
        JsonObject Read(string name)
        {
            string path=Check(name+".json");
            Keep(path);
            return Ratchet.Read(path);
        }
        bool Has(JsonNode? value) => value is JsonArray {Count:>0} or JsonObject {Count:>0};
        Keep(Check("poses/source.json"));
        var poses=Files.Load(Check("poses/source.json")).Arr();
        var models=Read("poses/blender").A("checks");
        var validation=Read("poses/validation");
        string direction=Hash(FileAt("direction.json"));
        Require(poses.Count>0 && poses.Count==models.Count && validation.I("poses")==poses.Count &&
            validation.S("direction")==direction && validation.O("randomAccess").B("exact") &&
            Read("captions").S("sha256")==Hash(FileAt("candidate.srt")),"poses","incomplete Blender or caption evidence");
        var clearance=Read("clearance");
        Require(clearance["findings"] is JsonArray {Count:0} && clearance.S("direction")==direction,
            "clearance","failed or stale clearance evidence");
        foreach (var (record,answer) in poses.Zip(models))
        {
            var row=record.Obj();
            var model=answer.Obj();
            string name=row.S("name");
            Require(name.Length>0 && Path.GetFileName(name)==name && model.B("boundsOK") && name==model.S("name") &&
                model.S("sha256")==row.S("sha256") && Keep(Check("poses/"+name))==row.S("sha256"),name,"bad pose");
        }
        if (movie!=null)
        {
            foreach (string check in Production.Reviews)
                Require(Read(check).S("sha256")==movie,check,"stale report");
            foreach (var name in new[]{"candidate-engine.json","render.json","pages.json","workprint-look.jpg",
                "streams.json","loudness.txt","speech.csv","master.csv"}) Keep(Check(name));
            string early="work/early/night/";
            string sha=Keep(FileAt(early+"workprint.mp4"));
            foreach (var name in new[]{"render.json","checks/checks.json","checks/audio-review.json"})
            {
                string path=FileAt(early+name);
                Keep(path);
                Require(Ratchet.Read(path).S(name=="render.json" ? "movie" : "sha256")==sha,name,"stale workprint evidence");
            }
            Keep(FileAt(early+"candidate-engine.json"));
            Keep(FileAt(early+"inputs/engine.json"));
            Keep(FileAt("candidate.sha256"));
            var matches=Read("matched");
            var edges=matches.A("edges").Select(Data.Int).ToArray();
            Require(edges.Length>0,"matched","missing cut edges");
            var frames=edges.Union(matches.O("frames").Keys().Select(int.Parse)).ToHashSet();
            int fast=matches.I("fastest");
            foreach (int f in new[]{fast-1,fast+1}) if (f>=0 && f<=edges.Max()) frames.Add(f);
            foreach (int frame in frames.Order()) Keep(FileAt($"work/detail/full_{frame:0000}.png"));
            foreach (var shot in Ratchet.Read(FileAt("shots.json")).A("shots").Select(Data.Obj))
                Keep(Check("sequence-"+shot.S("id")+".jpg"));
            if (Has(Read("eyes")["shots"])) Keep(Check("eye-pairs.png"));
            if (Has(Read("performance")["lines"])) Keep(Check("mouths.jpg"));
        }
        if (File.Exists(Files.Inside(ctx.Film,"checks.lua")))
        {
            var named=VideoCheck.Dependencies(ctx);
            foreach (var mode in new[]{"normal","deep"})
            {
                var extra=Read("video-"+mode+"-inputs");
                Require(JsonNode.DeepEquals(named,extra),"video-"+mode,"changed video check inputs");
                foreach (var (name,value) in extra)
                    Require(Hash(ctx.PathTo(name))==value.Str(),name,"changed video check input");
            }
        }
        foreach (var (key,value) in VerifyCache.Declared(ctx,"outputs")) result[key]=value?.DeepClone();
        return result;
    }

    internal static JsonObject Runtime(Context ctx)
    {
        var assembly=new[]{typeof(CsCheck.PCG),typeof(KeraLua.Lua),typeof(Silk.NET.OpenGL.GL),typeof(SkiaSharp.SKImage),typeof(JsonObject)}
            .ToDictionary(type=>type.Assembly.GetName().Name!,type=>type.Assembly.ManifestModule.ModuleVersionId.ToString());
        string[] tools=["/usr/bin/ffmpeg","/usr/bin/ffprobe","/usr/lib/x86_64-linux-gnu/libfreetype.so.6"];
        var dependencies=tools.Where(File.Exists).ToDictionary(name=>name,Files.Sha);
        string blender=ctx.Settings.Text("paths.blender");
        var version=File.Exists(blender) ? new FileInfo(blender) : null;
        var fonts=new[]{"DejaVuSans-Bold.ttf","DejaVuSansMono-Bold.ttf","DejaVuSerif-Bold.ttf"}
            .Select(name=>Path.Combine("/usr/share/fonts/TTF",name)).Where(Files.Regular).ToDictionary(name=>name,Files.Sha);
        return Object(new { runtime=RuntimeInformation.FrameworkDescription,platform=RuntimeInformation.OSDescription,assembly,
            dependencies,fonts,blender,blenderBytes=version?.Length,blenderChanged=version?.LastWriteTimeUtc.Ticks,
            listener=ctx.Settings.Text("listener.name","nano"),backend=ctx.Settings.Text("listener.backend","vulkan"),
            drawing=ctx.Settings.Text("drawing.path","native"),gpu=VideoCheck.Gpu() });
    }

    internal static JsonArray Choices(JsonObject plan) =>
        Data.Array(plan.A("steps").Select(Data.Obj).Where(s=>s.S("name")!="candidate-sidecar")
            .Select(s=>new[]{s["group"],s["name"],s["argv"],s["prefix"],s["skip"],s["blocked"]}));

    public static string VerificationInputs(Context ctx,JsonObject plan,JsonObject? runtime=null)
    {
        var extra=new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach (var file in Directory.EnumerateFiles(ctx.Film))
            if (Path.GetFileName(file) is not ("card.md" or "notes.md") && !Path.GetFileName(file).StartsWith('.'))
                extra[Relative(ctx,file)]=Hash(file);
        return Kept.Digest(new {plan=Choices(plan),runtime=runtime ?? Runtime(ctx),extra,inputs=VerifyCache.Declared(ctx,"inputs")});
    }

    public static string? Movie(Context ctx)
    {
        string path=Files.Inside(ctx.Out,ReleaseFiles.ReviewName(ctx.Out,ctx.Episode!.Value));
        return Files.Regular(path) ? Files.Sha(path) : null;
    }

    internal static void Quality(Context ctx,string movie)
    {
        int n=ctx.Episode!.Value;
        var (checks,render)=Ratchet.CandidateRecord(ctx,n);
        Require(render.S("preset")==Presets.Preset(ctx,"candidate"),"delivery preset","render a new candidate");
        var (metrics,failures)=Ratchet.Measure(checks,render,n);
        Require(failures.Length==0 && metrics.S("sha256")==movie,"quality gate",string.Join(", ",failures));
    }

    /// Recompute the bindings before any reuse. A missing check, stale source, changed picture or lost report invalidates the proof.
    public static JsonObject Proof(Context ctx,bool full=true)
    {
        try
        {
            int n=ctx.Episode!.Value;
            var index=Ratchet.Read(Receipt(ctx,full));
            Contracts.Validate(ctx,n);
            var plan=Plan(ctx,full ? Groups : Before);
            var steps=plan.A("steps").Select(Data.Obj).ToArray();
            Require(!steps.Any(s=>s["blocked"]!=null),"verification","blocked check in current plan");
            var required=Standard.ToHashSet();
            string? movie=null;
            if (full)
            {
                movie=Movie(ctx) ?? throw new Failure("Missing review movie");
                Quality(ctx,movie);
                required.UnionWith(Contracts.ReleaseChecks);
                required.Add("preflight");
            }
            required.UnionWith(steps.Where(s=>s["skip"]==null).Select(s=>s.S("name")));
            Require(index.I("episode")==n && index["sha256"]?.Str()==movie,"verification","episode or movie SHA changed");
            Require(JsonNode.DeepEquals(index["sources"],Sources(ctx)),"proof","production sources changed");
            Require(index.S("verification_inputs")==VerificationInputs(ctx,plan),"proof","verification plan, inputs or runtime changed");
            Require(JsonNode.DeepEquals(index["evidence"],Evidence(ctx,movie)),"proof","verification evidence changed");
            string[] missing=required.Except(index.A("passed").Strings()).Order().ToArray();
            Require(missing.Length==0,"proof","unverified checks "+string.Join(", ",missing));
            SceneReuse.Checksum(index);
            return index;
        }
        catch (Exception ex) when (Missing(ex))
        {
            throw Failure.Refuse("Production evidence missing or stale: "+ex.Message,
                $"gia verify {ctx.Episode}"+(full ? "" : " --only standard,episode"));
        }
    }

    public static void Validate(Context ctx) => _=Proof(ctx);
}
