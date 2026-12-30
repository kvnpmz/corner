using System.Text.Json.Nodes;

namespace Gia;

/// Rebuild the car buffers only when the controls, placement, open panes or visibility change.
public sealed class Garage(Look look) : IDisposable
{
    static readonly HashSet<string> Panes = PinkCoupe.Parts.Where(k => k.StartsWith("glass_",StringComparison.Ordinal)).ToHashSet();
    static readonly HashSet<string> Others = PinkCoupe.Parts.Except(Panes).ToHashSet();
    sealed record Key(Controls Controls, Vec At, Mat Turn, string Omit, bool Glass, bool Opaque);
    Key? key;
    Look.Geometry? body;
    Look.Geometry? windows;
    Vec position;

    public (Look.Draw Body,Look.Draw? Glass) Park(JsonObject row,Dictionary<string,object> light)
    {
        var controls = Controls.From(row.O("controls"));
        position = row["pos"] is JsonArray point ? Vec.From(point) : Vec.Zero;
        var turn = row["rot"] == null ? Mat.Identity : Mat.From(row["rot"]);
        var omit = row.A("omit").Strings().Order().ToArray();
        bool opaque = row["glass"]?.IsString() == true && row.S("glass") == "opaque";
        double glass = opaque ? 0 : row["glass"] switch
        {
            null => .84, var item when item.IsNumber() => item.Num(), var flag => flag.Bool() ? 1 : 0
        };
        double shadow = row.N("shadow",.74);
        var next = new Key(controls,position,turn,string.Join('\n',omit),glass != 0,opaque);
        if (next != key)
        {
            Dispose();
            Look.Geometry Upload(IEnumerable<string> hidden) => look.Upload(PinkCoupe.Layers(controls,"",position,turn,
                omit:hidden.Union(omit))[0].Mesh!);
            body = Upload(opaque ? [] : Panes);
            if (glass != 0) windows = Upload(Others);
            key = next;
        }
        double angle = Math.Atan2(turn[0,2],turn[2,2]);
        light["carAt"] = (position.X,position.Y,position.Z,shadow);
        light["carTurn"] = Math.SinCos(angle);
        var car = new Look.Draw(new(Uniforms:new() { ["cabin"] = 0, ["coupeTransmission"] = 0.0 }),body);
        Look.Draw? panes = windows == null ? null : new(new(Bind:new() { ["coupeView"] = "coupe_interior" },
            Uniforms:new() { ["cabin"] = 0, ["coupeTransmission"] = glass }),windows);
        return (car,panes);
    }

    public bool InSight(CameraRow camera)
    {
        Vec axis = camera.Aim-camera.Eye;
        Vec way = axis/axis.Length, ahead = position+new Vec(0,.6,0)-camera.Eye;
        double corner = Math.Atan(1.15*Math.Tan(Model.Rad(camera.Fov/2)));
        double along = way.Dot(ahead);
        return (ahead-way*along).Length*Math.Cos(corner)-along*Math.Sin(corner) < 2.6;
    }

    public void Dispose()
    {
        body?.Dispose();
        windows?.Dispose();
        key = null;
        body = windows = null;
    }
}
