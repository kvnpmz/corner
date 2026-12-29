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
        try
        {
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
    }
}
