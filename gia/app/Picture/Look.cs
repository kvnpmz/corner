using System.Diagnostics;
using Silk.NET.OpenGL;

namespace Gia;

/// Painted lighting, contact occlusion and the finishing chain on a single graphics context.
public sealed unsafe partial class Look : IDisposable
{
    const string Plane = """
        #version 330
        out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
        """;
    const string Resolve = """
        #version 330
        uniform sampler2DMS colour,surface;
        uniform int samples;
        layout(location=0)out vec4 result;
        layout(location=1)out float distance0;
        void main(){
            ivec2 p=ivec2(gl_FragCoord.xy);
            vec4 c=vec4(0.);
            for(int i=0;i<samples;i++)c+=texelFetch(colour,p,i);
            result=c/float(samples);
            distance0=texelFetch(surface,p,0).w;
        }
        """;
    const string Nothing = "#version 330\nvoid main(){}\n";
    readonly Surface fbo,lit,bright,across,glow,final;
    readonly Surface? many,steps,grade,soft,small;
    Surface? interior;
    readonly PaintProgram light,contact;
    readonly PaintProgram? first,resolve,reach,tile,compact;
    readonly PaintProgram?[] stages = new PaintProgram?[7];
    readonly uint plane;
    readonly int w,h,spare,tileRows;
    readonly bool owned;
    bool disposed;
    public int Width { get; }
    public int Height { get; }
    public int Samples { get; }
    public string Device => context.Renderer;
    public void Check(string name) => context.Check(name);
    public string[] Graphics => VideoCheck.Gpu(context);
    public bool Native { get; }
    public bool Tiled => tile != null;
    public Dictionary<string,double>? Clock { get; private set; }

    PaintProgram ProgramFor(string name,string vertex,string fragment)
    {
        var shader = new PaintProgram(gl,name,vertex,fragment);
        programs.Add(shader);
        return shader;
    }

    public Look(int width,int samples=0,string? episode=null,string[]? samplers=null,int? deliver=null,bool once=false,
                bool tiled=false,bool portable=false,HeadlessGL? display=null,string? portrait=null)
    {
        if (width < 1 || width > 4096 || deliver is < 1 or > 4096) throw new Failure("Choose a valid picture size");
        if (once && samples != 4) throw new Failure("V6 lighting requires four MSAA samples");
        w = width;
        h = width*16/9;
        Width = deliver ?? width;
        Height = Width*16/9;
        Samples = samples;
        Native = !portable;
        context = display ?? new HeadlessGL();
        owned = display == null;
        gl = context.Gl;
        try
        {
            samplers ??= [];
            string Source(string file) => File.ReadAllText(Files.Inside(Program.Home,"shaders",file+".glsl"));
            fbo = Target(w,h,0,samples == 0,true,InternalFormat.Rgba16f,samples == 0 ? InternalFormat.Rgba32f : InternalFormat.R32f);
            lit = Target(w,h,0,false,true,InternalFormat.Rgba16f);
            plane = gl.GenVertexArray();
            string vertex = once ? PaintProgram.Vertex.Replace("out ","centroid out ") : PaintProgram.Vertex;
            string source = Source("light");
            if (samples > 0)
            {
                many = Target(w,h,samples,true,false,InternalFormat.Rgba16f,InternalFormat.Rgba32f);
                if (once)
                {
                    var positions = new string[4];
                    float* values = stackalloc float[2];
                    for (uint i = 0; i < 4; i++)
                    {
                        gl.GetMultisample(GLEnum.SamplePosition,i,values);
                        positions[i] = FormattableString.Invariant($"vec2({values[0]-.5:R},{values[1]-.5:R})");
                    }
                    source = source.Replace("#version 330",$"#version 330\n#define ONCE\n#define SPOTS {string.Join(",",positions)}");
                }
            }
            if (episode != null)
            {
                if (!source.Contains("// EPISODE\n",StringComparison.Ordinal)) throw new Failure("Restore the light shader");
                if (portrait != null)
                {
                    const string face = "vec3 face(vec3 base,vec3 rest)";
                    const string sample = "vec3 art=mapAt(portrait,coord);";
                    if (!source.Contains(face) || !source.Contains(sample)) throw new Failure("Restore the series portrait shader");
                    source = source.Replace(face, "vec3 fitPortrait(vec3,vec2,float,float);\n" + face)
                        .Replace(sample, sample + "\n    art=fitPortrait(art,coord,u,v);");
                    episode += "\n" + portrait;
                }
                source = source.Replace("// EPISODE\n","#define EPISODE\n"+episode+"\n");
            }
            light = ProgramFor("light",vertex,source);
            tiled = tiled && samples == 4 && w is 720 or 1080 && Device.Contains("Iris") && Device.Contains("Xe") &&
                gl.GetInteger(GLEnum.MajorVersion)*10+gl.GetInteger(GLEnum.MinorVersion) >= 43;
            if (tiled && !once) compact = ProgramFor("compact",vertex,source.Replace("#version 330","#version 430\n#define COMPACT_SURFACE"));
            for (int i = 0; i < samplers.Length; i++) units[samplers[i]] = 6+i;
            foreach (var shader in programs)
            {
                shader.Use();
                foreach (var (name,unit) in units) gl.Uniform1(shader[name],unit);
            }
            string contactSource = Source("contact");
            contact = ProgramFor("contact",Plane,"#version 330\n"+(samples > 0 ? "#define MSAA\n" : "")+contactSource);
            contact.Use();
            gl.Uniform1(contact["src"],2);
            gl.Uniform1(contact["geo"],3);
            if (samples > 0)
            {
                spare = 6+samplers.Length;
                gl.Uniform1(contact["surface"],0);
                gl.Uniform1(contact["steps"],spare);
                first = ProgramFor("depth",vertex,Nothing);
                resolve = ProgramFor("resolve",Plane,Resolve);
                resolve.Use();
                gl.Uniform1(resolve["colour"],2);
                gl.Uniform1(resolve["surface"],3);
                gl.Uniform1(resolve["samples"],samples);
                reach = ProgramFor("contact reach",Plane,"#version 330\n#define STEPS\n"+contactSource);
                reach.Use();
                gl.Uniform1(reach["taps"],36);
                steps = Target(36,1,0,false,false,InternalFormat.Rgba32f);
            }
            context.Check("initializing lighting");
            string finish = Source("finish");
            for (int k = 0; k < stages.Length; k++)
            {
                if (tiled && k is 3 or 4 or 5) continue;
                var p = stages[k] = ProgramFor($"finish {k}",Plane,$"#version 330\n#define STAGE {k}\n"+finish);
                p.Use();
                gl.Uniform1(p["src"],2);
                gl.Uniform2(p["full"],w,h);
            }
            bright = Target(144,256,0,false,false,InternalFormat.Rgba32f);
            across = Target(144,256,0,false,false,InternalFormat.Rgba32f,InternalFormat.Rgba32f);
            glow = Target(144,256,0,false,false,InternalFormat.Rgba32f);
            final = Target(w,h,0,false,false,InternalFormat.Rgba8);
            var narrow = Gaussian(3);
            var wide = Gaussian(11);
            for (int k = 1; k <= 2; k++)
            {
                var p = stages[k]!;
                p.Use();
                gl.Uniform1(p["narrow"],64,(ReadOnlySpan<float>)narrow.Half);
                gl.Uniform1(p["wide"],64,(ReadOnlySpan<float>)wide.Half);
                gl.Uniform2(p["reach"],narrow.Radius,wide.Radius);
            }
            gl.Uniform1(stages[2]!["other"],3);
            var focus = Gaussian(w/720d*.82);
            if (tiled)
            {
                tileRows = w == 720 ? 32 : 30;
                int local = w == 720 ? 8 : 10;
                string defines = $"#define ROWS {tileRows}\n#define LOCAL {local}\n#define REACH {focus.Radius}\n";
                tile = new PaintProgram(gl,"combined grade",(ShaderType.ComputeShader,
                    "#version 430\n#define STAGE 3\n#define TILE\n"+defines+finish));
                programs.Add(tile);
                tile.Use();
                gl.Uniform1(tile["src"],2);
                gl.Uniform1(tile["glow"],3);
                gl.Uniform2(tile["full"],w,h);
                gl.Uniform1(tile["kernel"],(uint)(focus.Radius+1),(ReadOnlySpan<float>)focus.Half.AsSpan(0,focus.Radius+1));
                gl.Uniform1(tile["radius"],focus.Radius);
            }
            else
            {
                grade = Target(w,h,0,false,false,InternalFormat.Rgba32f);
                soft = Target(w,h,0,false,false,InternalFormat.Rgba32f);
                stages[3]!.Use();
                gl.Uniform1(stages[3]!["glow"],3);
                for (int k = 4; k <= 5; k++)
                {
                    var p = stages[k]!;
                    p.Use();
                    gl.Uniform1(p["kernel"],64,(ReadOnlySpan<float>)focus.Half);
                    gl.Uniform1(p["radius"],focus.Radius);
                }
            }
            if (Width != w)
            {
                small = Target(Width,Height,0,false,false,InternalFormat.Rgba8);
                stages[6]!.Use();
                gl.Uniform2(stages[6]!["small"],Width,Height);
            }
            context.Check("initializing post-processing");
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    void Screen(PaintProgram pass,Surface target)
    {
        Use(target);
        pass.Use();
        gl.BindVertexArray(plane);
        gl.DrawArrays(PrimitiveType.Triangles,0,3);
    }

    void Pass(int stage,Surface to,Surface from,Surface? second = null)
    {
        for (int i = 0; i < from.Textures.Length; i++) Bind(from.Textures[i],2+i);
        if (second != null) Bind(second.Textures[0],3);
        Screen(stages[stage]!,to);
    }

    public void Finish()
    {
        gl.Disable(EnableCap.DepthTest);
        Pass(0,bright,lit);
        Pass(1,across,bright);
        Pass(2,glow,across);
        if (tile != null)
        {
            Bind(lit.Textures[0],2);
            Bind(glow.Textures[0],3);
            tile.Use();
            gl.BindImageTexture(0,final.Textures[0],0,false,0,BufferAccessARB.WriteOnly,InternalFormat.Rgba8);
            gl.DispatchCompute((uint)(w/40),(uint)(h/tileRows),1);
            gl.MemoryBarrier(MemoryBarrierMask.TextureFetchBarrierBit|MemoryBarrierMask.FramebufferBarrierBit|MemoryBarrierMask.TextureUpdateBarrierBit);
        }
        else
        {
            Pass(3,grade!,lit,glow);
            Pass(4,soft!,grade!);
            Pass(5,final,soft!);
        }
        if (small != null) Pass(6,small,final);
    }

    public float[] Raw()
    {
        Use(lit);
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,0);
        var rgb = new float[w*h*3];
        gl.ReadPixels(0,0,(uint)w,(uint)h,PixelFormat.Rgb,PixelType.Float,rgb.AsSpan());
        var row = new float[3*w];
        for (int j = 0; j < h/2; j++)
        {
            var a = rgb.AsSpan(j*row.Length,row.Length);
            var b = rgb.AsSpan((h-j-1)*row.Length,row.Length);
            a.CopyTo(row); b.CopyTo(a); row.AsSpan().CopyTo(b);
        }
        return rgb;
    }

    public void Load(ReadOnlySpan<float> rgb)
    {
        if (rgb.Length != 3*w*h) throw new Failure("Supply a full lit frame");
        var rgba = new Half[4*w*h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int d = ((h-1-y)*w+x)*4, s = (y*w+x)*3;
                for (int c = 0; c < 3; c++) rgba[d+c] = (Half)rgb[s+c];
                rgba[d+3] = (Half)1;
            }
        Bind(lit.Textures[0],0);
        gl.TexSubImage2D(TextureTarget.Texture2D,0,0,0,(uint)w,(uint)h,PixelFormat.Rgba,PixelType.HalfFloat,(ReadOnlySpan<Half>)rgba);
    }

    public void Time(bool on = true) => Clock = on ? [] : null;
    long Tick(string name,long before)
    {
        if (Clock == null) return 0;
        gl.Finish();
        long now = Stopwatch.GetTimestamp();
        if (name != "") Clock[name] = Clock.GetValueOrDefault(name)+Stopwatch.GetElapsedTime(before,now).TotalSeconds;
        return now;
    }

    public void Dispose()
    {
        if (disposed) return;
        disposed = true;
        foreach (var program in programs) program.Dispose();
        foreach (uint id in buffers) gl.DeleteBuffer(id);
        foreach (uint id in framebuffers) gl.DeleteFramebuffer(id);
        foreach (uint id in textures) gl.DeleteTexture(id);
        foreach (uint id in stores) gl.DeleteRenderbuffer(id);
        gl.DeleteVertexArray(plane);
        if (owned) context.Dispose();
    }
}
