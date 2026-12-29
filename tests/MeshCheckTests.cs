using System.Text.Json.Nodes;
using static Gia.Tests.ClearanceScenes;

namespace Gia.Tests;

public sealed class MeshCheckTests
{
    [Fact]
    public void TouchingCoplanarAndBoundaryOnlyFacesAreAllowedByDefault()
    {
        Tri[] face = [new((0, 0, 0), (1, 0, 0), (0, 1, 0))];
        Tri[] poke = [new((.2, .2, -1), (.2, .2, 1), (.5, .6, 1))];
        Tri[] rim = [new((0, .2, -1), (0, .2, 1), (0, .6, 1))];
        Assert.Equal(2, MeshChecks.Hits(face, poke));
        MeshChecks.Separate(face, face, 0, "touch");
        MeshChecks.Separate(face, rim, 0, "rim");
        Assert.Contains("frame 0 rim", Assert.Throws<Failure>(() => MeshChecks.Separate(face, rim, 0, "rim", true)).Message);
        Assert.Single(MeshChecks.Raised([.. face, .. poke], .7));
        Assert.Contains("frame 3 lid: empty mesh", Assert.Throws<Failure>(() => MeshChecks.Separate(face, [], 3, "lid")).Message);
    }

    [Fact]
    public void DepthFollowsOverlapAndStoredNormalsTakePrecedence()
    {
        var wall = Box(Vec.Zero, Vec.One);
        foreach (double overlap in new[] { .0005, .003, .02, .08 })
        {
            var box = Box((.55 - overlap, 0, 0), new Vec(.1));
            var hit = MeshChecks.Penetration(wall, box);
            Assert.NotNull(hit);
            Assert.Equal(overlap, hit.Depth, 6);
            Assert.Equal("vertex", hit.Measured);
            Assert.True(hit.Count > 0);
        }
        Assert.Null(MeshChecks.Penetration(wall, Box((.6, 0, 0), new Vec(.1))));
        Assert.Null(MeshChecks.Penetration(wall, Box((.1, 0, 0), new Vec(.1))));
        var pole = Box(Vec.Zero, (.02, 2, .02));
        Assert.Equal(.19, MeshChecks.Penetration(Box(Vec.Zero, (.4, .5, .4)), pole)!.Depth, 5);
        var tin = Box((.546, 0, 0), new Vec(.1));
        var error = Assert.Throws<Failure>(() => MeshChecks.Separate(wall, tin, 812, "hand and tin"));
        Assert.Matches(@"frame 812 hand and tin: overlap 4\.0 mm, \d+ edge crossings", error.Message);
        foreach (var vertices in MeshChecks.Blocks(wall))
            for (int i = 0; i < vertices.Length; i += Packed.Stride)
                for (int axis = 3; axis < 6; axis++) vertices[i + axis] *= -1;
        Assert.True(MeshChecks.Penetration(wall, tin)!.Depth > .09);
    }

    [Fact]
    public void ClosestPointIsAtLeastAsNearAsADenseSearch()
    {
        var rng = new Rng(3);
        Vec Next() => new(rng.StandardNormal(), rng.StandardNormal(), rng.StandardNormal());
        var points = Enumerable.Range(0, 40).Select(_ => Next()).ToArray();
        foreach (var p in points)
        {
            Tri t = new(Next(), Next(), Next());
            var closest = MeshChecks.Closest(p, t);
            double best = double.PositiveInfinity;
            for (int i = 0; i <= 300; i++)
                for (int j = 0; j <= 300 - i; j++)
                {
                    Vec q = t.A + (t.B - t.A) * (i / 300d) + (t.C - t.A) * (j / 300d);
                    best = Math.Min(best, (p - q).Length);
                }
            Assert.True((closest - p).Length <= best + 1e-12);
        }
        Assert.Equal(Vec.Zero, MeshChecks.Closest(Vec.One, new Tri()));
    }

    [Fact]
    public void ACostumeAuditTracksASeamSolesAndDamagedOrRepeatedTriangles()
    {
        var stage = Studio(4, [3], true) with { Visible = f => f == 1 ? ["F"] : ["M", "F"] };
        Assert.Equal(2, MeshChecks.Audit(stage, [0, 1]).O("F").I("frames"));
        var issue = Assert.Throws<Failure>(() => MeshChecks.Audit(stage, [0], pairs: (_, _) =>
            [("M", "hand and tin", Wall, Grip(.006).Left)]));
        Assert.Contains("hand and tin", issue.Message);
        var info = MeshChecks.Audit(stage, strict: false).O("M");
        Assert.Equal(3, info.I("frames"));
        var worst = info.O("worst");
        Assert.Equal(new double[] { 2, 3 }, worst.A("zero").Doubles());
        Assert.Equal(new double[] { 1, 3 }, worst.A("duplicates").Doubles());
        Assert.True(worst.A("join")[0].Num() > .0039);
        Assert.True(worst.A("sole")[0].Num() < -.49);
        Assert.Throws<Failure>(() => MeshChecks.Audit(stage));
    }

    [Fact]
    public void CostumeDataCannotHideMissingOrBrokenParts()
    {
        var stage = Studio();
        var (pose, mesh) = stage.Person("F", 0);
        var design = stage.Cast["F"]!;
        var hands = MeshChecks.Hands(mesh, design.SkinMap);
        Assert.Equal(2, hands.Length);
        foreach (var hand in hands)
            for (int i = 11; i < hand.Length; i += Packed.Stride) Assert.Equal(5, hand[i]);
        Assert.Throws<Failure>(() => MeshChecks.Hands(new Mesh(), design.SkinMap));
        Assert.Throws<Failure>(() => MeshChecks.Examine(pose, mesh, design with { HeadMap = "absent" }));
        Assert.Throws<Failure>(() => MeshChecks.Examine(pose, mesh, design, ground: _ => []));
        Assert.Throws<Failure>(() => MeshChecks.Examine(pose, mesh, design, ground: _ => [double.NaN]));
        mesh.Batches[design.HeadMap][0][10] = float.NaN;
        Assert.Contains("non-finite costume", Assert.Throws<Failure>(() => MeshChecks.Examine(pose, mesh, design)).Message);
        var triangle = new Tri(Vec.Zero, Vec.UnitX, Vec.UnitY);
        Assert.Throws<Failure>(() => MeshChecks.Boundary([triangle, triangle, triangle]));
        Assert.Throws<Failure>(() => MeshChecks.Boundary([triangle, new(Vec.Zero, Vec.UnitZ, Vec.One)]));
    }

    [Fact]
    public void ReportsKeepAllStretchesEvenWhenOnlyOneProblemRowIsSaved()
    {
        var report = MeshChecks.Sweep(Pairs(6, (f, _) =>
            [Grip(f switch { 0 => .002, 2 => .005, 3 => .003, _ => -.001 })]));
        Assert.Equal(2, MeshChecks.Findings(report).Length);
        var summary = MeshChecks.Summary(report, 1);
        Assert.Single(summary.A("problems"));
        Assert.Equal(3, report.A("problems").Count);
        var one = Assert.Single(summary.A("cases")).Obj();
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse("[[0,0],[2,3]]"), one["on"]));
        Assert.Equal(2, one.I("worst"));
        Assert.Equal(.005, one.N("value"), 6);
        Assert.StartsWith("frames 0-3: M hand and glass overlap 5.0 mm", one.S("text"));
        Assert.EndsWith("worst at 2, in 2 stretches", one.S("text"));
    }

    [Fact]
    public void ACustomFloorAndExplicitTestCanClearAnOtherwiseBrokenFrame()
    {
        var stage = Studio(6, [3]);
        var report = MeshChecks.Sweep(stage);
        Assert.Equal(6, report.I("frames"));
        Assert.Equal(6, report.O("figures").O("F").I("frames"));
        Assert.Equal(3, report.O("figures").O("M").I("frames"));
        Assert.Equal(6, report.I("pairs"));
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse("""{"F":[[0,5]],"M":[[1,1],[3,3],[5,5]]}"""), report["visible"]));
        var lines = MeshChecks.Findings(report);
        Assert.Equal(4, lines.Length);
        Assert.StartsWith("frames 1-2: M hand and glass overlap 3.0 mm", lines[0]);
        Assert.EndsWith("worst at 1", lines[0]);
        Assert.Contains("M costume join", lines[1]);
        Assert.Contains("F shoes and floor", lines[2]);
        Assert.Contains("M shoes and floor", lines[3]);
        Assert.Contains("4 clearance problems", Assert.Throws<Failure>(() => MeshChecks.Require(report)).Message);
        Assert.Contains("skipped P (no ensemble costume maps)", MeshChecks.Summary(report).S("headline"));
        var changed = stage with
        {
            Ground = (_, frame, _) => [frame == 3 ? -.6 : 0],
            Crossings = null,
            Skip = new Dictionary<string, string> { ["M"] = "custom tests" }
        };
        var now = MeshChecks.Sweep(changed);
        Assert.False(now.O("figures").ContainsKey("M"));
        Assert.Contains("M (custom tests)", MeshChecks.Headline(now));
        MeshChecks.Require(now);
    }
}
