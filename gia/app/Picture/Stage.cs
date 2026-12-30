using Silk.NET.OpenGL;
using static System.Math;

namespace Gia;

/// Draw the first cast and its props with the early stage, close shadows and terrace pass.
public sealed unsafe partial class Stage : IDisposable
{
    public int Width { get; }
    public int Height { get; }
    public int Samples { get; }
    public string Device => context.Renderer;
    public Vec Direction { get; set; } = new(-.75, .77, .65);
    public Vec Ambient { get; set; } = new(.46, .475, .515);
    public Vec KeyColor { get; set; } = new(.485, .443, .37);
    public double Warmth { get; set; }
    public double Light { get; set; } = 1;
    public double Breeze { get; set; }
    public double Bend { get; set; }
    public int Interior { get; set; }
    public double Phase { get; set; }

    readonly HeadlessGL context;
    readonly GL gl;
    readonly PaintProgram stage, focus;
    readonly uint screen, resolved, focusBuffer, focusColor, triangle;
    readonly (uint Frame, uint Depth) close, terrace;
    readonly List<uint> surfaces = [], stores = [], textures = [];
    readonly Dictionary<string, uint> maps = new(StringComparer.Ordinal);
    readonly int thread = Environment.CurrentManagedThreadId;
    bool disposed;

    public Stage(int width, int height, int samples = 0, IReadOnlyDictionary<string, RawMap>? extra = null)
    {
        if (width <= 0 || height <= 0 || (long)width*height > 16_777_216 || samples < 0)
            throw new ArgumentException("Choose positive stage dimensions and a nonnegative sample count.");
        (Width, Height, Samples) = (width, height, samples);
        context = new HeadlessGL();
        gl = context.Gl;
        try
        {
            if (samples > gl.GetInteger(GLEnum.MaxSamples)) throw new ArgumentOutOfRangeException(nameof(samples));
            string Source(string name) => File.ReadAllText(Files.Inside(Program.Home, "shaders", "legacy-" + name + ".glsl"));
            stage = new(gl, "early stage", Source("stage-vertex"), Source("stage-fragment"));
            focus = new(gl, "background focus", Source("focus-vertex"), Source("focus-fragment"));
            triangle = gl.GenVertexArray();
            stage.Use();
            gl.Uniform1(stage["tex"], 0);
            gl.Uniform1(stage["shadowmap"], 1);
            gl.Uniform1(stage["gardenMap"], 2);
            gl.UniformMatrix4(stage["gardenVP"], 1, false, (ReadOnlySpan<float>)[0,0,0,4, 0,0,0,0, 0,0,0,0, 0,0,0,1]);
            gl.PixelStore(PixelStoreParameter.PackAlignment, 1);
            gl.PixelStore(PixelStoreParameter.UnpackAlignment, 1);
            resolved = Screen(0);
            screen = samples == 0 ? resolved : Screen(samples);
            (focusBuffer, focusColor) = FocusTarget();
            close = ShadowTarget(1536);
            terrace = ShadowTarget(2048);
            Bind(close.Depth, 1);
            Bind(terrace.Depth, 2);
            foreach (var (name, map) in StageMaps.Shared) Register(name, map);
            if (extra != null) foreach (var (name, map) in extra) Register(name, map);
            context.Check("opening the early stage");
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    void CheckThread()
    {
        ObjectDisposedException.ThrowIf(disposed, this);
        if (thread != Environment.CurrentManagedThreadId)
            throw new InvalidOperationException("Draw and close the stage on the thread that opened it.");
    }

    /// Clear the screen and retain depth for the background, the actors and their props.
    public void Start()
    {
        CheckThread();
        stage.Use();
        gl.BindFramebuffer(FramebufferTarget.Framebuffer, screen);
        gl.Viewport(0, 0, (uint)Width, (uint)Height);
        gl.Enable(EnableCap.DepthTest);
        gl.ClearColor(.68f, .81f, .91f, 1f);
        gl.Clear(ClearBufferMask.ColorBufferBit | ClearBufferMask.DepthBufferBit);
    }

    static Mat Axes(Vec direction)
    {
        var z = Batch.Unit(direction);
        var x = Batch.Unit(Vec.UnitY.Cross(z));
        return new(x, z.Cross(x), z);
    }

    static float[] Project(Vec pos, Mat turn, Vec scale, bool perspective)
    {
        var result = new float[16];
        for (int j = 0; j < 4; j++)
        {
            var row = turn[Min(j, 2)];
            double factor = j == 3 ? -1 : scale[j];
            for (int i = 0; i < 3; i++) result[4*i+j] = (float)(row[i] * factor);
            result[12+j] = (float)FusedMultiplyAdd(-row.Dot(pos), factor, j == 2 && perspective ? -.060008 : 0);
        }
        if (!perspective)
        {
            result[3] = result[7] = result[11] = 0;
            result[15] = 1;
        }
        return result;
    }

    void Vector(string name, Vec v) => gl.Uniform3(stage[name], (float)v.X, (float)v.Y, (float)v.Z);

    /// Aim the camera with the first renderer's lens and depth constants.
    public void Camera(Vec pos, Vec target, double fov, double aspect = .5625)
    {
        CheckThread();
        double h = 1 / Tan(Model.Rad(fov / 2));
        var projection = Project(pos, Axes(pos - target), new(h / aspect, h, -1.00025), true);
        stage.Use();
        gl.UniformMatrix4(stage["vp"], 1, false, (ReadOnlySpan<float>)projection);
        Vector("eye", pos);
        Vector("key", Direction);
        Vector("ambient", Ambient);
        Vector("keycolor", KeyColor);
        gl.Uniform1(stage["light"], (float)Light);
        gl.Uniform1(stage["warmth"], (float)Warmth);
    }

    /// Set the floor contacts. Each contact is a world position with a radius.
    public void Feet(ReadOnlySpan<(Vec At, double Radius)> feet)
    {
        CheckThread();
        if (feet.Length > 40) throw new ArgumentOutOfRangeException(nameof(feet));
        var data = new float[40*4];
        for (int i = 0; i < feet.Length; i++)
        {
            for (int j = 0; j < 3; j++) data[4*i+j] = (float)feet[i].At[j];
            data[4*i+3] = (float)feet[i].Radius;
        }
        stage.Use();
        gl.Uniform4(stage["feet"], 40, (ReadOnlySpan<float>)data);
    }

    void Cast(IEnumerable<(Batch Batch, Vec Offset)> batches, bool garden, Vec at)
    {
        CheckThread();
        var (frame, texture) = garden ? terrace : close;
        uint size = garden ? 2048u : 1536u;
        var vp = Project(at, Axes(Direction), garden ? (.076, .086, -.049) : (1.16, 1.16, -.48), false);
        stage.Use();
        gl.BindFramebuffer(FramebufferTarget.Framebuffer, frame);
        gl.Viewport(0, 0, size, size);
        gl.Clear(ClearBufferMask.DepthBufferBit);
        gl.UniformMatrix4(stage["vp"], 1, false, (ReadOnlySpan<float>)vp);
        gl.UniformMatrix4(stage[garden ? "gardenVP" : "sunVP"], 1, false, (ReadOnlySpan<float>)vp);
        gl.Uniform1(stage["casting"], 1);
        try
        {
            foreach (var (batch, offset) in batches) Draw(batch, offset);
        }
        finally { gl.Uniform1(stage["casting"], 0); }
        Bind(texture, garden ? 2 : 1);
        context.Check("casting early shadows");
    }

    public void Shadow(Batch batch, Vec at) => Shadow([(batch, Vec.Zero)], at);
    public void Shadow(IEnumerable<(Batch Batch, Vec Offset)> batches, Vec at) => Cast(batches, false, at);
    public void Terrace(IEnumerable<(Batch Batch, Vec Offset)> batches) => Cast(batches, true, (0, 1, 4));

    /// Resolve and soften the background only, leaving scene depth untouched.
    public void Soften(double radius)
    {
        CheckThread();
        CopyColor(focusBuffer);
        gl.BindFramebuffer(FramebufferTarget.Framebuffer, screen);
        gl.Disable(EnableCap.DepthTest);
        focus.Use();
        gl.Uniform1(focus["radius"], (float)radius);
        Bind(focusColor, 0);
        gl.BindVertexArray(triangle);
        gl.DrawArrays(PrimitiveType.Triangles, 0, 3);
        gl.Enable(EnableCap.DepthTest);
        stage.Use();
        context.Check("softening the early background");
    }

    /// Retrieve a top-down RGB24 picture, resolving anti-aliasing if enabled.
    public byte[] Read()
    {
        CheckThread();
        if (screen != resolved) CopyColor(resolved);
        gl.BindFramebuffer(FramebufferTarget.Framebuffer, resolved);
        int stride = 3 * Width;
        var rgb = new byte[stride * Height];
        gl.ReadPixels(0, 0, (uint)Width, (uint)Height, PixelFormat.Rgb, PixelType.UnsignedByte, rgb.AsSpan());
        context.Check("reading the early stage");
        var row = new byte[stride];
        for (int y = 0; y < Height / 2; y++)
        {
            var a = rgb.AsSpan(y*stride, stride);
            var b = rgb.AsSpan((Height-1-y)*stride, stride);
            a.CopyTo(row);
            b.CopyTo(a);
            row.CopyTo(b);
        }
        return rgb;
    }

    public static byte[] Portrait(Batch b, IReadOnlyDictionary<string, RawMap> maps, int width = 288, int samples = 4)
    {
        using var stage = new Stage(width, checked(width * 16) / 9, samples, maps);
        stage.Start();
        stage.Shadow(b, (0, 1, 0));
        stage.Start();
        stage.Camera((.26, 1.06, 1.28), (.04, .94, .02), 42);
        stage.Draw(b);
        return stage.Read();
    }

    public void Dispose()
    {
        if (disposed) return;
        CheckThread();
        foreach (var batch in geometry.Keys.ToArray()) Release(batch);
        foreach (uint f in surfaces) gl.DeleteFramebuffer(f);
        foreach (uint t in textures) gl.DeleteTexture(t);
        foreach (uint r in stores) gl.DeleteRenderbuffer(r);
        if (triangle != 0) gl.DeleteVertexArray(triangle);
        stage?.Dispose();
        focus?.Dispose();
        context.Dispose();
        disposed = true;
    }
}
