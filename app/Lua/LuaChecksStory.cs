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
    public void Story()
    {
        if (!lua.Present("checks")) return;
        var names = Call(Drawing,"tests").Strings();
        foreach (string name in names)
        {
            try
            {
                var result = Call(Drawing,"story",name,show.Plan.Board,show.Plan.Beats,show.Plan.Events);
                if (result != null && !result.Bool()) throw new Failure("returned false");
            }
            catch (Exception e) when (e is Failure or InvalidDataException)
            {
                throw new Failure($"checks.{name}: {e.Message}");
            }
        }
    }
}
