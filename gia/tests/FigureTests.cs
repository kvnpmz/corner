using System.Security.Cryptography;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public class FigureTests
{
    [Fact]
    public void Part66UsesMarvForTheHeadAndSharedRestCoordinates()
    {
        var cast = Ensemble.Register(["M", "G", "C", "F"], 66);
        Assert.Equal("marv.npz", cast["M"].Design.Head);
        Assert.Equal("marv.npz", new FigureDesign().Head);
        var head = new Npz(Path.Combine(Bones.Cast, "marv.npz"));
        Assert.Equal(head["base"].Vectors(), Figure.Create("M", 66).Base);
        Assert.Equal(new Npz(Path.Combine(Bones.Cast, "gus.npz"))["base"].Vectors(), cast["G"].Base);
        foreach (var key in new[] { "G", "C", "F" })
        {
            Assert.Equal("gus.npz", cast[key].Design.Head);
            Assert.Equal("marv.npz", cast[key].Design.Rest);
            Assert.Equal(cast["M"].Base, cast[key].Rest);
        }
        var files = RenderCut.Hashes(new Context(Program.Home, []));
        Assert.Equal("296c7d25f266cb2b962fc7cd8259d7f3caf8d38f4c88dfcccc19527a772df98d", files.S("library/cast/marv.npz"));
        Assert.DoesNotContain(files, entry => entry.Value?.ToString() == "241998f4d23fdec6f4403ab84ee983bcf61c24a0f0a8c261053332239e66a303");
        Assert.False(files.ContainsKey("library/cast/renzo.npz"));
        Assert.False(files.ContainsKey("library/cast_sh2/marv.glb"));
    }

    [Fact]
    public void MaterialCacheTracksTheCurrentMarvFile()
    {
        var original = Environment.GetEnvironmentVariable("GIA_ROOT");
        var home = Directory.CreateTempSubdirectory("gia-materials-");
        try
        {
            string cast = home.CreateSubdirectory("library/cast").FullName;
            foreach (string file in Directory.GetFiles(Bones.Cast))
                File.Copy(file, Path.Combine(cast, Path.GetFileName(file)));
            Environment.SetEnvironmentVariable("GIA_ROOT", home.FullName);
            var actors = Ensemble.Register(["M", "G"], 66).Values.ToArray();
            Assert.False(Ensemble.Materials(actors).Reused);
            Assert.True(Ensemble.Materials(actors).Reused);
            string path = Path.Combine(cast, "marv.npz");
            using (var zip = System.IO.Compression.ZipFile.Open(path, System.IO.Compression.ZipArchiveMode.Update))
                zip.Comment = "Same geometry, different asset fingerprint";
            Assert.Equal(actors.Single(a => a.Key == "M").Base, Figure.Create("M", 66).Base);
            Assert.False(Ensemble.Materials(actors).Reused);
            Assert.True(Ensemble.Materials(actors).Reused);
        }
        finally
        {
            Environment.SetEnvironmentVariable("GIA_ROOT", original);
            home.Delete(true);
        }
    }

    static Pose Sample() => Perform.Pose(Perform.Row(
        ("x", .1), ("y", .554), ("z", .3), ("bx", 3.1), ("by", 12), ("bz", 4), ("pitch", -12),
        ("yaw", 31), ("roll", -7), ("seat", 1), ("hips", 25), ("lx", .22), ("ly", .69), ("lz", .53),
        ("rx", -.21), ("ry", .72), ("rz", .68), ("jaw", .72), ("fric", .2), ("round", .33),
        ("lopen", .35), ("rcurl", .47)), 22);

    [Theory]
    [InlineData("M", "shirt", 24720)]
    [InlineData("G", "shirt", 22158)]
    [InlineData("C", "women", 22824)]
    [InlineData("F", "women", 22866)]
    [InlineData("M", "marv", 22488)]
    [InlineData("G", "gus", 22464)]
    [InlineData("M", "tux", 22998)]
    [InlineData("M", "formal", 22998)]
    [InlineData("G", "formal", 22158)]
    [InlineData("X", "study", 22500)]
    public void CompleteCostumesUseTheFittedHeadAndBothHands(string key, string adapter, int vertices)
    {
        var actor = Figure.Create(key, adapter: adapter);
        var pose = Sample();
        List<string> touched = [];
        pose.Touch = (side, points) =>
        {
            touched.Add(side);
            Assert.Equal(167, points.Length);
        };
        Mesh batch = new();
        actor.Draw(batch, pose, 22);
        var packed = batch.Pack();
        Assert.Equal(new[] { "L", "R" }, touched);
        Assert.Equal(vertices * Packed.Stride, packed.Values.Sum(x => x.Length));
        Assert.All(packed.Values, data => Assert.True(data.All(float.IsFinite)));
        Assert.Equal(10776 * Packed.Stride, packed[actor.Design.HeadMap].Length);
        if (actor.Design.Dress) return;
        Assert.Equal(743, pose.Coat.Length);
        Assert.Equal(1348, pose.CoatFaces.Length);
        Assert.NotEmpty(pose.ChestFaces);
        if (key != "M" || adapter != "shirt") return;
        Assert.True(batch.Wired);
        Assert.Equal(new[] { "head", "flat", "locks", "eyeM", "flesh", "cloth", "Mfront", "Mweave", "elm", "metal" }, packed.Keys);
        double[] first = [.13082618, 1.0912267, .46727663, .35384163, .13100901, .83618701, .53542715, 1.5298278,
            .065362312, .017734522, .58190888, -901];
        for (int i = 0; i < first.Length; i++) Assert.InRange(Math.Abs(first[i] - packed["Mfront"][i]), 0, .000001);
    }

    [Fact]
    public void ShirtsAreADefaultOnlyFromPart32AndExplicitCastingWins()
    {
        var original = Ensemble.Register(["M", "G"], 31);
        var series = Ensemble.Register(["M", "G"], 32, new JsonObject { ["M"] = "tux" });
        Assert.True(original["M"].Design.Crown);
        Assert.Equal("tie", original["G"].Design.Tie);
        Assert.True(series["G"].Design.Shirt);
        Assert.Equal("bow", series["M"].Design.Tie);
        Assert.Throws<Failure>(() => Ensemble.Register(["G"], 40, new JsonObject { ["M"] = "tux" }));
        Assert.Throws<Failure>(() => Ensemble.Register(["M"], 40, new JsonObject { ["M"] = "gus" }));
        Assert.Throws<Failure>(() => Ensemble.Register(["R"], 40));
        Assert.Throws<Failure>(() => Ensemble.Register([".."], 40, new JsonObject { [".."] = "women" }));
    }

    [Fact]
    public void FittingProjectsOntoTheNearestClothAndClonesOnlyEditedLayers()
    {
        Vec[] coat = [(0,0,.1), (1,0,.1), (0,1,.1), (0,0,.2), (1,0,.4), (0,1,.6)];
        Face[] triangles = [new(0,1,2), new(3,4,5), new(1,1,2)];
        var depth = Suit.CastOn([(.25,.25), (2,2)], coat, triangles);
        Assert.Equal(.35, depth[0], 12);
        Assert.Equal(double.NegativeInfinity, depth[1]);
        var actor = Figure.Create("G", adapter: "bare");
        var p = Sample();
        var m = new Mesh();
        actor.Draw(m, p, 22);
        var packed = m.Pack();
        var changed = Shirts.Printed("G", p, packed);
        Assert.Equal(-23, changed["jerseyG"][11]);
        Assert.NotEqual(-23, packed["Gfront"][11]);
        Assert.Same(packed["Gweave"], changed["Gweave"]);
        Assert.Throws<Failure>(() => Shirts.Printed("G", p, packed, 0));
    }

    [Fact]
    public void ASeatIsReusedOnlyForAnUnchangedLowerBody()
    {
        var actor = Figure.Create("G");
        var p = Sample();
        p.SeatKey = (new Surface(0,0,.8,.7,.4), .33);
        int visits = 0;
        p.Cushion = _ => visits++;
        var first = new Mesh();
        actor.Seated(first, p);
        Assert.Equal(18, visits);
        var second = new Mesh();
        actor.Seated(second, p);
        Assert.Equal(18, visits);
        Assert.Same(first.Batches["elm"][0], second.Batches["elm"][0]);
        p.P["foot.L"] += Vec.UnitY * .02;
        var third = new Mesh();
        actor.Seated(third, p);
        Assert.Equal(36, visits);
        Assert.NotSame(first.Batches["elm"][0], third.Batches["elm"][0]);
    }

    [Fact]
    public void SunDirectionAndBareSurfaceMaterialAreResolvedWithoutChangingTheInput()
    {
        var preset = Data.Object(new { cool = new[] { .1,.2,.3 }, warm = new[] { .3,.4,.5 }, sun = new[] { 3,4,0 },
            car = new[] { 1,1,1 }, haze = new[] { 0,0,0,0 }, sky = new[] { .55,.71,.87 }, far = new[] { 6,55 }, street = 1 });
        JsonObject lights = new() { ["street"] = preset };
        var (values, sky) = Studio.Lit("street", lights);
        Assert.Equal(new Vec(.55,.71,.87), sky);
        Assert.Equal(new Vec(.6,.8,0), values["stageSun"]);
        Assert.Equal(new Vec(6,55,1), values["stageAir"]);
        Assert.Throws<Failure>(() => Studio.Lit("nowhere", lights));
        var fixedRows = new float[12];
        fixedRows[11] = 3;
        var bare = new float[24];
        bare[23] = -1;
        var tagged = Studio.Plain(new Dictionary<string,float[]> { ["a"] = fixedRows, ["b"] = bare }, 30);
        Assert.Same(fixedRows, tagged["a"]);
        Assert.NotSame(bare, tagged["b"]);
        Assert.Equal(0, bare[11]);
        Assert.Equal(30, tagged["b"][11]);
        Assert.Equal(-1, tagged["b"][23]);
    }

    [Fact]
    public void TheOwnersNewLetteringReplacesJustThisShirtAndHasItsOwnCacheKey()
    {
        using var fixture=new MixFixture();
        Files.Write(fixture.FileName("checks.lua"),"""
            return {cast={M={adapter="shirt",words="OTHER\nWORDS"}}}
            """);
        using var lua=new FilmLua(fixture.Folder,Path.Combine(MixFixture.Root,"house"));
        var cast=Ensemble.Register(["M"],56,lua.Read("checks").Obj().O("cast"));
        Assert.Equal("OTHER\nWORDS",cast["M"].Design.Words);
        var plain=Figure.Create("M");
        var a=Ensemble.Materials([plain]).Plain["Mfront"].Data;
        var b=Ensemble.Materials([cast["M"]]).Plain["Mfront"].Data;
        Assert.False(a.AsSpan().SequenceEqual(b));
        Assert.Equal(Shirts.Artwork("M","OTHER\nWORDS").Data,b);
        Assert.Equal(a,Ensemble.Materials([plain]).Plain["Mfront"].Data);
        var moved=Figure.Create("M",adapter:"tux",fit:Data.Object(new { words="OTHER\nWORDS",print=new[] {.23,1.05} }));
        Assert.Equal(b,Ensemble.Materials([moved]).Plain["jerseyM"].Data);
        Assert.Throws<Failure>(()=>Figure.Create("M",adapter:"tux",fit:Data.Object(new {words="NO"})));
        Assert.Throws<Failure>(()=>Figure.Create("V",adapter:"women",fit:Data.Object(new {words="NO"})));
        Assert.Throws<Failure>(()=>Figure.Create("M",fit:Data.Object(new {words=" "})));
    }

    [Fact]
    public void PrintedShirtsAndEyesKeepTheOriginalByteColours()
    {
        static string Digest(RawMap map) => Convert.ToHexStringLower(SHA256.HashData(map.Data));
        Assert.Equal("c69e3e82b012a7a7fab50b6ed5107d946da2a4877845eb32638f1f14cc60208f", Digest(SeriesEyes.Eyes("M")));
        Assert.Equal("e3eec6e70d871fbc66b00fe72ebd1a0d7f522d6005074aa83c446c0237086db8", Digest(SeriesEyes.Eyes("G")));
        Assert.Equal("9190af81876f07ae1bdfcb2ec0bc161e69a047e10528eab39a8a8b7aba503713", Digest(SeriesEyes.Eyes("D")));
        Assert.Equal("4c46c86a8f913bf2d3be333d34a3399409324f82fa4a1dd8d0d8d5946ce139c3", Digest(Shirts.Artwork("M")));
        Assert.Equal("f872b2be33264390da68a5139d4ae1bf0c4f8a09017987de66f9c3e067c3b3d4", Digest(Shirts.Artwork("G")));
    }

    [Fact]
    public void WideLinesAndCrossingPolygonsKeepTheirOriginalRasterEdges()
    {
        var page = new Page(24,24,"000000");
        page.Line([10,1,10,20], "ffffff", 10);
        for (int x = 0; x < 24; x++) Assert.Equal(x is >= 6 and <= 15 ? 255 : 0, page.Bytes[3 * (24 * 5 + x)]);
        page = new Page(48,48,"000000");
        page.Polygon([[37,15], [0,39], [-3,34], [33,27], [2,39], [8,5], [8,50], [51,20], [20,-1]], "ffffff");
        Assert.Equal(255, page.Bytes[3 * (48 * 27 + 31)]);
        Assert.Equal(0, page.Bytes[3 * (48 * 27 + 32)]);
        Assert.Equal(255, page.Bytes[3 * (48 * 27 + 33)]);
    }
}
