using Silk.NET.OpenGL;

namespace Gia;

public sealed unsafe partial class Look
{
    public sealed record Part(string Texture,uint Buffer,uint Array,uint Depth,uint Count);

    public sealed class Geometry(GL gl, Part[] parts,bool compact) : IDisposable
    {
        public Part[] Parts { get; } = parts;
        public bool Compact { get; } = compact;
        bool disposed;

        public void Dispose()
        {
            if (disposed) return;
            disposed = true;
            foreach (var p in Parts)
            {
                gl.DeleteVertexArray(p.Array);
                if (p.Depth != 0) gl.DeleteVertexArray(p.Depth);
                gl.DeleteBuffer(p.Buffer);
            }
        }
    }

    public sealed record Draw(Layer Layer,Geometry? Fixed = null);

    /// Bind the painted layout and the position-only pass to one vertex buffer.
    public Geometry Upload(IReadOnlyDictionary<string,float[]> mesh,bool useCompact=false)
    {
        var parts = new List<Part>(mesh.Count);
        var program = useCompact ? compact ?? light : light;
        try
        {
            foreach (var (name,v) in mesh)
            {
                if (v.Length == 0) continue;
                if (v.Length%(3*Packed.Stride) != 0) throw new Failure($"{name}: unfinished triangle");
                uint buffer = gl.GenBuffer(), array = gl.GenVertexArray(), depth = first != null ? gl.GenVertexArray() : 0;
                parts.Add(new(name,buffer,array,depth,(uint)(v.Length/Packed.Stride)));
                gl.BindBuffer(BufferTargetARB.ArrayBuffer,buffer);
                gl.BufferData(BufferTargetARB.ArrayBuffer,(ReadOnlySpan<float>)v,BufferUsageARB.StaticDraw);
                gl.BindVertexArray(array);
                program.PackedLayout();
                if (first != null)
                {
                    gl.BindVertexArray(depth);
                    first.PackedLayout(true);
                }
            }
            return new(gl,parts.ToArray(),program == compact);
        }
        catch
        {
            new Geometry(gl,parts.ToArray(),false).Dispose();
            throw;
        }
    }

    void Vector(PaintProgram shader,string key,Vec v) => gl.Uniform3(shader[key],(float)v.X,(float)v.Y,(float)v.Z);

    void Set(PaintProgram shader, IReadOnlyDictionary<string,object>? values)
    {
        if (values == null) return;
        foreach (var (name,value) in values)
        {
            int at = shader[name];
            if (at < 0) continue;
            switch (value)
            {
                case int i: gl.Uniform1(at,i); break;
                case bool b: gl.Uniform1(at,b ? 1 : 0); break;
                case double d: gl.Uniform1(at,(float)d); break;
                case float f: gl.Uniform1(at,f); break;
                case Vec v: Vector(shader,name,v); break;
                case ValueTuple<double,double> p: gl.Uniform2(at,(float)p.Item1,(float)p.Item2); break;
                case ValueTuple<double,double,double,double> q:
                    gl.Uniform4(at,(float)q.Item1,(float)q.Item2,(float)q.Item3,(float)q.Item4); break;
                case double[] { Length: 2 } a: gl.Uniform2(at,(float)a[0],(float)a[1]); break;
                case double[] { Length: 3 } a: gl.Uniform3(at,(float)a[0],(float)a[1],(float)a[2]); break;
                case double[] { Length: 4 } a: gl.Uniform4(at,(float)a[0],(float)a[1],(float)a[2],(float)a[3]); break;
                case double[][] a:
                {
                    var flat = new float[a.Length*4];
                    for (int i = 0; i < a.Length; i++)
                        for (int j = 0; j < 4; j++) flat[i*4+j] = (float)a[i][j];
                    gl.Uniform4(at,(uint)a.Length,(ReadOnlySpan<float>)flat);
                    break;
                }
                default: throw new Failure($"Unsupported shader value for {name}");
            }
        }
    }

    void Bind(string name, int unit)
    {
        if (!atlas.TryGetValue(name,out uint id)) throw new Failure($"Missing painting {name}");
        Bind(id,unit);
    }

    /// Establish depth before shading. A winning fragment consumes the stencil mark on the first tie.
    void Settle(List<(Layer Layer,Geometry Geometry)> batches,ReadOnlySpan<float> vp)
    {
        gl.Enable(EnableCap.StencilTest);
        gl.StencilMask(255);
        gl.ClearStencil(0);
        gl.Clear(ClearBufferMask.StencilBufferBit);
        gl.StencilFunc(StencilFunction.Always,1,255);
        gl.StencilOp(StencilOp.Keep,StencilOp.Keep,StencilOp.Replace);
        gl.ColorMask(false,false,false,false);
        first!.Use();
        gl.UniformMatrix4(first["vp"],1,false,vp);
        foreach (var (_,geometry) in batches)
            foreach (var p in geometry.Parts)
            {
                gl.BindVertexArray(p.Depth);
                gl.DrawArrays(PrimitiveType.Triangles,0,p.Count);
            }
        gl.ColorMask(true,true,true,true);
        gl.DepthMask(false);
        gl.DepthFunc(DepthFunction.Equal);
        gl.StencilFunc(StencilFunction.Equal,1,255);
        gl.StencilOp(StencilOp.Keep,StencilOp.Keep,StencilOp.Zero);
    }

    void Shade(IReadOnlyList<Draw> layers,ViewLens view,IReadOnlyDictionary<string,object>? common,Vec clear)
    {
        var vp = view.Transposed();
        var batches = new List<(Layer Layer,Geometry Geometry)>();
        var fresh = new List<Geometry>();
        gl.Enable(EnableCap.DepthTest);
        Use(many ?? fbo);
        gl.ClearColor((float)clear.X,(float)clear.Y,(float)clear.Z,0);
        gl.Clear(ClearBufferMask.ColorBufferBit|ClearBufferMask.DepthBufferBit);
        try
        {
            foreach (var layer in layers)
            {
                if (layer.Fixed != null) batches.Add((layer.Layer,layer.Fixed));
                if (layer.Layer.Mesh != null || layer.Fixed == null)
                {
                    var g = Upload(layer.Layer.Mesh ?? []);
                    fresh.Add(g);
                    batches.Add((layer.Layer,g));
                }
            }
            if (first != null) Settle(batches,vp);
            void Initialize(PaintProgram program)
            {
                program.Use();
                gl.UniformMatrix4(program["vp"],1,false,(ReadOnlySpan<float>)vp);
                Vector(program,"eye",view.Eye);
                Set(program,common);
            }
            if (compact != null) Initialize(compact);
            Initialize(light);
            foreach (var (layer,geometry) in batches)
            {
                if (compact != null)
                {
                    light.Use();
                    Set(light,layer.Uniforms);
                    compact.Use();
                    Set(compact,layer.Uniforms);
                    if (!geometry.Compact) light.Use();
                }
                else Set(light,layer.Uniforms);
                if (layer.Bind != null)
                    foreach (var (sampler,name) in layer.Bind) Bind(name,units[sampler]);
                foreach (var p in geometry.Parts)
                {
                    Bind(p.Texture,0);
                    gl.BindVertexArray(p.Array);
                    gl.DrawArrays(PrimitiveType.Triangles,0,p.Count);
                }
            }
        }
        finally
        {
            if (first != null)
            {
                gl.Disable(EnableCap.StencilTest);
                gl.DepthFunc(DepthFunction.Less);
                gl.DepthMask(true);
                gl.ColorMask(true,true,true,true);
            }
            foreach (var item in fresh) item.Dispose();
            gl.Disable(EnableCap.DepthTest);
        }
    }

    /// Paint and shade the picture without a transfer. The caller can queue a read or copy the car interior.
    public void Render(IReadOnlyList<Draw> layers,CameraRow camera,IReadOnlyDictionary<string,object>? common=null,Vec? clear=null)
    {
        long start = Tick("",0);
        var view = View(camera,(double)w/h);
        Shade(layers,view,common,clear ?? new Vec(.21,.24,.35));
        if (many != null)
        {
            Bind(many.Textures[0],2,true);
            Bind(many.Textures[1],3,true);
            Screen(resolve!,fbo);
            Bind(many.Textures[1],0,true);
            reach!.Use();
            Vector(reach,"dx",view.RayX);
            Vector(reach,"dy",view.RayY);
            Screen(reach,steps!);
            Bind(steps!.Textures[0],spare);
        }
        contact.Use();
        Vector(contact,"dx",view.RayX);
        Vector(contact,"dy",view.RayY);
        Vector(contact,"front",view.RayZ);
        Bind(fbo.Textures[0],2);
        Bind(fbo.Textures[1],3);
        Screen(contact,lit);
        start = Tick("light",start);
        Finish();
        Tick("finish",start);
        context.Check("drawing the film");
    }
}
