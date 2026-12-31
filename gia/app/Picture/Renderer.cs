using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// Own the film's fixed scenery, light choices and second pass through the car windows.
public sealed class Renderer : IDisposable
{
    sealed record Room(Look.Geometry Geometry,Dictionary<string,object> Light,Vec Sky);
    readonly Dictionary<string,Room> rooms = [];
    readonly Play play;
    readonly Look scope;
    readonly Garage? garage;
    public Look Scope => scope;
    internal int InternalWidth { get; }
    internal bool Serves(Context ctx, Performance show) =>
        ReferenceEquals(play.Context,ctx) && ReferenceEquals(play.Show,show);
    public int Width => scope.Width;
    public int Height => scope.Height;
    public bool Native => scope.Native;
    public int Samples => scope.Samples;
    public string Device => scope.Device;
    public bool ReusedMaps { get; }
    public double Setup { get; }
    public Dictionary<string,double> Times { get; } = [];

    public Renderer(Play play,int width,int samples=4,bool reuse=true,int? deliver=null,bool portable=false)
    {
        var clock = Stopwatch.StartNew();
        this.play = play;
        InternalWidth = width;
        var set = play.Staging;
        bool car = set.HasCar;
        string shader = (car ? "#define COUPE\n"+PinkCoupe.Paint : File.ReadAllText(Path.Combine(PinkCoupe.Folder,"actors.glsl"))) +
            Studio.Shadows + File.ReadAllText(Files.Inside(Program.Home,"shaders","studio.glsl")) +
            (set.Paint == null ? Studio.Paint : File.ReadAllText(Files.Inside(play.Context.Film,set.Paint)));
        scope = new Look(width,samples,shader,car ? PinkCoupe.Samplers : ["key"],deliver,once:samples == 4,
            portable:portable,portrait:play.Crew.RoleFit?.Portrait);
        try
        {
            Times["shaders"] = clock.Elapsed.TotalSeconds;
            if (car)
            {
                foreach (var (name,image) in PinkCoupe.Maps()) scope.Plain(name,image);
                garage = new(scope);
            }
            var materials = Ensemble.Materials(play.Cast.Values,reuse);
            ReusedMaps = materials.Reused;
            scope.Maps(materials.Library);
            foreach (var (name,image) in materials.Plain) scope.Plain(name,image);
            scope.Maps(MarvPistol.Maps());
            if (set.Street) scope.Maps(StreetLife.Maps());
            Times["library"] = clock.Elapsed.TotalSeconds;
            scope.Maps(set.Maps(Portrait));
            Times["signs"] = clock.Elapsed.TotalSeconds;
            Setup = clock.Elapsed.TotalSeconds;
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    RawMap Portrait(Figure actor,Pose p,Mesh m,CameraRow lens,Vec clear,int size)
    {
        var (light,_) = Studio.Lit("day",play.Lights);
        var shades = Studio.Shades([]);
        light["shadeCount"] = shades.Count;
        light["shadeAt"] = shades.At;
        light["shadeShape"] = shades.Shape;
        light["time"] = 0d;
        light["carAt"] = (0d,0d,0d,0d);
        light["carTurn"] = (0d,1d);
        var layer = new Layer(Printed.Pack(actor,p,m),actor.Bind,new()
        {
            ["cabin"] = 2, ["artist"] = play.Artist(actor.Key), ["anchor"] = p.S, ["speech"] = 0d
        });
        scope.Render([new(layer)],lens,light,clear);
        int edge = Math.Min(Width,Height);
        var square = Sheets.Crop(scope.Read(),Width,Height,((Width-edge)/2,(Height-edge)/2,edge,edge));
        return new(size,size,Sheets.Resize(square,edge,edge,size,size));
    }

    Room Build(string name)
    {
        if (rooms.TryGetValue(name,out var room)) return room;
        var (light,sky) = Studio.Lit(play.Staging.Light(name),play.Lights);
        var geometry = scope.Upload(play.Build(name));
        return rooms[name] = new(geometry,light,sky);
    }

    internal static object Uniform(JsonNode? value) => value switch
    {
        JsonArray a when a.All(x => x is JsonArray) => a.Select(x => x.Doubles()).ToArray(),
        JsonArray a => a.Doubles(),
        JsonValue v when v.IsNumber() => v.Num(),
        JsonValue v => v.Bool(),
        _ => throw new Failure("Use scalar or vector uniforms")
    };

    void Draw(PictureFrame picture)
    {
        var room = Build(picture.Set);
        var common = new Dictionary<string,object>(room.Light)
        {
            ["time"] = picture.Frame/30d, ["carAt"] = (0d,0d,0d,0d), ["carTurn"] = (0d,1d)
        };
        foreach (var (name,value) in picture.Values) common[name] = Uniform(value);
        var layers = new List<Look.Draw> { new(picture.Layers[0],room.Geometry) };
        for (int i = 1; i < picture.Layers.Length; i++) layers.Add(new(picture.Layers[i]));
        Vec sky = picture.Car?["sky"] is JsonArray colour ? Vec.From(colour) : room.Sky;
        if (picture.Car != null && garage != null)
        {
            var (body,panes) = garage.Park(picture.Car,common);
            layers.Add(body);
            if (panes != null && garage.InSight(picture.Camera))
            {
                scope.Render(layers,picture.Camera,common,sky);
                scope.SaveCabin();
                layers.Add(panes);
            }
        }
        scope.Render(layers,picture.Camera,common,sky);
    }

    public byte[] Render(PictureFrame picture)
    {
        Draw(picture);
        return scope.Read();
    }

    public void Queue(PictureFrame picture,int slot)
    {
        Draw(picture);
        scope.Queue(slot);
    }

    public byte[] Receive(int slot) => scope.Receive(slot);

    public void Dispose()
    {
        foreach (var room in rooms.Values) room.Geometry.Dispose();
        garage?.Dispose();
        scope.Dispose();
    }
}
