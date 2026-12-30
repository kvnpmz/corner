using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Timeline
{
    /// Check every authored offset against the saved edit without traversing the timing graph.
    public static void Anchors(ScenePlan plan)
    {
        void Verify(string name, JsonNode? anchor, int actual)
        {
            int expected = Directions.When(plan, anchor);
            Require(actual == expected, name, $"{anchor} expected frame {expected}, got {actual}");
        }
        var scene = plan.Setup.Scene;
        var shots = plan.Board.A("shots");
        Verify("end", scene["end"], plan.Frames);
        Require(scene.A("shots").Count == shots.Count, "shots", "check the number of shots");
        foreach (var (source, row) in scene.A("shots").Zip(shots))
        {
            var id = source.Obj().S("id");
            Require(id == row.Obj().S("id"), id, "shot order changed");
            Verify(id, source!["at"], row.Obj().I("start"));
        }
        foreach (var cue in Directions.ActionRows(scene.A("actions")).Select(Data.Obj))
        {
            var id = cue.S("id");
            Verify(id, cue["at"], plan.Beats.O(id)["peak"].Int());
        }
    }
}
