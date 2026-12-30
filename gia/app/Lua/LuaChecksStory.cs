using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    private JsonNode CheckLens(JsonNode?[] a)
    {
        CheckScope();
        int frame = a[0].Int();
        Data.Require((uint)frame < show.Cameras.Length,"lens","choose a frame in this cut");
        var row = show.Cameras[frame];
        return new JsonArray(row.Eye.ToJson(),row.Aim.ToJson(),row.Fov);
    }

    /// Run the film's story check and named tests against the same cut and poses used to draw it.
    public void Story() => Story(null);

    public void Story(ISet<string>? scheduled)
    {
        if (!lua.Present("checks")) return;
        var names = Call(Drawing,"tests").Strings();
        foreach (string name in names)
            if (name=="check" || scheduled?.Contains(name)!=true) Test(name);
    }

    public string? Test(string name,params JsonNode?[] extra)
    {
        HeadlessGL? counter=null;
        JsonNode? Crowd(JsonNode?[] args)
        {
            CheckScope();
            if (args[0].Str()=="start")
            {
                Data.Require(mesh==null,"crowd","finish the previous picture");
                mesh=new Mesh();
                return null;
            }
            Data.Require(args[0].Str()=="end" && mesh!=null && placements.Count==0 && parts.Count==0,
                "crowd","finish the drawing and close every placement");
            var people=mesh;
            mesh=null;
            if (!args[1].Bool()) return null;
            int frame=args[2].Int();
            Data.Require((uint)frame<show.Cameras.Length,"crowd","choose a frame in this cut");
            int pixels=args.Length>=4 && args[3]!=null ? args[3].Int() : 15;
            return StreetLife.Crowd(counter??=new HeadlessGL(),show.Cameras[frame],[people.Pack()],minPixels:pixels);
        }
        try
        {
            lua.Bind("check.crowd",Crowd);
            if (!lua.Present("checks") || !lua.Has("checks",name)) throw new Failure("missing test function");
            var result = Call(Drawing,"story",[name,show.Plan.Board,show.Plan.Beats,show.Plan.Events,..extra]);
            if (result.IsString()) return result.Str();
            if (result != null && !result.Bool()) throw new Failure("returned false");
            return null;
        }
        catch (Exception e) when (e is Failure or InvalidDataException)
        {
            throw new Failure($"checks.{name}: {e.Message}");
        }
        finally
        {
            lua.Unbind("check.crowd");
            counter?.Dispose();
        }
    }
}
