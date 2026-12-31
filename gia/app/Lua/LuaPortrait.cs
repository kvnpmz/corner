using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    public delegate RawMap Photographer(Figure actor, Pose pose, Mesh m, CameraRow lens, Vec clear, int size);
    private readonly Dictionary<int, RawMap> photos = [];
    private (Figure Actor, Pose Pose)? sitting;
    private Photographer? shoot;

    /// Build a studio portrait for a page with the same actor and rig used in the scene.
    private JsonNode Portrait(JsonNode?[] a)
    {
        CheckScope();
        if (shoot == null) throw new Failure("Take portraits in the set's maps callback");
        if (a[0].Str() == "start")
        {
            if (mesh != null || sitting != null) throw new Failure("Finish one portrait before starting another");
            if (photos.Count >= 32) throw new Failure("Use fewer portraits on the set");
            var actor = Resolve?.Invoke(a[1].Str()) ?? throw new Failure("Choose an actor in the cast for this portrait");
            var pose = a[2] is JsonObject values ? Accept(values) : Lookup(a[2]);
            pose = FitPose(actor.Key, pose);
            Reserve(60_000);
            mesh = new Mesh();
            sitting = (actor,pose);
            if (actor.Guest is Guest guest)
                return new JsonObject { ["module"] = guest.Module, ["adapter"] = guest.Adapter.DeepClone() };
            actor.Build(mesh,pose);
            if (!actor.Design.CustomDress) actor.Dress(mesh,pose);
            return actor.Design.CustomDress;
        }
        if (a[0].Str() != "finish" || mesh == null || sitting is not {} subject || placements.Count != 0 || parts.Count != 0)
            throw new Failure("Complete the costume before taking the portrait");
        int size = a[5].Int();
        ReservePage(size,size);
        var lens = new CameraRow("portrait",Vec.From(a[1]),Vec.From(a[2]),a[3].Num());
        Data.Require(lens.Fov is > 0 and < 180 && (lens.Aim-lens.Eye).Length > 1e-6, "portrait", "give a valid eye, aim and lens");
        var image = shoot(subject.Actor,subject.Pose,mesh,lens,Vec.From(a[4]),size);
        int id = lua.NextDrawing();
        photos.Add(id,image);
        sitting = null;
        mesh = null;
        return id;
    }
}
