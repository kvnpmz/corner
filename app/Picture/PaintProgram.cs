using Silk.NET.OpenGL;

namespace Gia;

/// Link the film's shaders and report errors with the name of the failing pass.
sealed class PaintProgram : IDisposable
{
    public const string Vertex = """
        #version 330
        in vec3 P,N,C;in vec2 T;in float S;
        out vec3 pos,nor,col;out vec2 uv;out float tag;
        uniform mat4 vp;
        void main(){pos=P;nor=N;col=C;uv=T;tag=S;gl_Position=vp*vec4(P,1);}
        """;

    readonly GL gl;
    readonly string name;
    readonly Dictionary<string, int> locations = new(StringComparer.Ordinal);
    public uint Id { get; private set; }

    public PaintProgram(GL gl, string name, params (ShaderType Type, string Source)[] shaders)
    {
        this.gl = gl;
        this.name = name;
        Id = gl.CreateProgram();
        try
        {
            foreach (var (type, source) in shaders)
            {
                uint shader = gl.CreateShader(type);
                try
                {
                    gl.ShaderSource(shader, source);
                    gl.CompileShader(shader);
                    gl.GetShader(shader, ShaderParameterName.CompileStatus, out int compiled);
                    if (compiled == 0)
                        throw new InvalidDataException($"{name} {type} failed to compile. {gl.GetShaderInfoLog(shader)}");
                    gl.AttachShader(Id, shader);
                }
                finally
                {
                    gl.DeleteShader(shader);
                }
            }
            gl.LinkProgram(Id);
            gl.GetProgram(Id, ProgramPropertyARB.LinkStatus, out int linked);
            if (linked == 0)
                throw new InvalidDataException($"{name} failed to link. {gl.GetProgramInfoLog(Id)}");
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    public PaintProgram(GL gl, string name, string vertex, string fragment)
        : this(gl, name, (ShaderType.VertexShader, vertex), (ShaderType.FragmentShader, fragment)) { }

    public void Use() => gl.UseProgram(Id);

    public int this[string key]
    {
        get
        {
            if (!locations.TryGetValue(key, out int location))
                locations.Add(key, location = gl.GetUniformLocation(Id, key));
            return location;
        }
    }

    public unsafe void PackedLayout(bool positionOnly = false)
    {
        Attribute("P", 3, 0);
        if (positionOnly) return;
        Attribute("N", 3, 3);
        Attribute("T", 2, 6);
        Attribute("C", 3, 8);
        Attribute("S", 1, 11);

        void Attribute(string key, int count, int offset)
        {
            int index = gl.GetAttribLocation(Id, key);
            if (index < 0) throw new InvalidDataException($"{name} has no active attribute {key}.");
            gl.EnableVertexAttribArray((uint)index);
            gl.VertexAttribPointer((uint)index, count, VertexAttribPointerType.Float, false, 12 * sizeof(float), (void*)(offset * sizeof(float)));
        }
    }

    public void Dispose()
    {
        if (Id == 0) return;
        gl.DeleteProgram(Id);
        Id = 0;
    }
}
