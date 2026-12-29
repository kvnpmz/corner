using Silk.NET.OpenGL;

namespace Gia;

public static partial class StreetLife
{
    const string CrowdVertex = """
        #version 330
            uniform mat4 vp;
            in vec3 p;
            in float label;
            flat out float id;
            void main(){ id=label/255.; gl_Position=vp*vec4(p,1); }
        """;
    const string CrowdFragment = """
        #version 330
            flat in float id;
            out float color;
            void main(){ color=id; }
        """;

    /// Count distinct visible pedestrians after the scenery and traffic have obscured them.
    public static unsafe int Crowd(HeadlessGL context, CameraRow lens, IEnumerable<IReadOnlyDictionary<string,float[]>> meshes,
                                    int width = 360,int height = 640,int minPixels = 15)
    {
        if (width <= 0 || height <= 0 || minPixels < 1) throw new Failure("Use a positive picture size and pixel minimum");
        var gl = context.Gl;
        var w = (uint)width;
        var h = (uint)height;
        var view = Look.View(lens,(double)width/height);
        using var shader = new PaintProgram(gl,"crowd",CrowdVertex,CrowdFragment);
        uint frame = gl.GenFramebuffer(), color = gl.GenRenderbuffer(), depth = gl.GenRenderbuffer();
        uint array = gl.GenVertexArray(), buffer = gl.GenBuffer();
        try
        {
            gl.BindFramebuffer(FramebufferTarget.Framebuffer,frame);
            gl.BindRenderbuffer(RenderbufferTarget.Renderbuffer,color);
            gl.RenderbufferStorage(RenderbufferTarget.Renderbuffer,InternalFormat.R8,w,h);
            gl.FramebufferRenderbuffer(FramebufferTarget.Framebuffer,FramebufferAttachment.ColorAttachment0,RenderbufferTarget.Renderbuffer,color);
            gl.BindRenderbuffer(RenderbufferTarget.Renderbuffer,depth);
            gl.RenderbufferStorage(RenderbufferTarget.Renderbuffer,InternalFormat.DepthComponent24,w,h);
            gl.FramebufferRenderbuffer(FramebufferTarget.Framebuffer,FramebufferAttachment.DepthAttachment,RenderbufferTarget.Renderbuffer,depth);
            if (gl.CheckFramebufferStatus(FramebufferTarget.Framebuffer) != GLEnum.FramebufferComplete)
                throw new InvalidOperationException("Cannot allocate the pedestrian visibility buffer");
            gl.BindVertexArray(array);
            gl.BindBuffer(BufferTargetARB.ArrayBuffer,buffer);
            foreach (var (key,size,offset) in new[]{("p",3,0),("label",1,3)})
            {
                uint id = (uint)gl.GetAttribLocation(shader.Id,key);
                gl.EnableVertexAttribArray(id);
                gl.VertexAttribPointer(id,size,VertexAttribPointerType.Float,false,16,(void*)(offset*4));
            }
            gl.Viewport(0,0,w,h);
            shader.Use();
            gl.UniformMatrix4(shader["vp"],1,false,(ReadOnlySpan<float>)view.Transposed());
            gl.Enable(EnableCap.DepthTest);
            gl.DepthFunc(DepthFunction.Less);
            gl.ClearColor(0,0,0,0);
            gl.Clear(ClearBufferMask.ColorBufferBit|ClearBufferMask.DepthBufferBit);
            foreach (var mesh in meshes)
                foreach (var raw in mesh.Values)
                {
                    if (raw.Length == 0) continue;
                    var labels = new float[raw.Length/3];
                    for (int i = 0,j = 0; i < raw.Length; i+=Packed.Stride)
                    {
                        labels[j++] = raw[i];
                        labels[j++] = raw[i+1];
                        labels[j++] = raw[i+2];
                        float tag = -80-raw[i+11];
                        labels[j++] = tag > 0 && tag <= 255 ? tag : 0;
                    }
                    gl.BufferData(BufferTargetARB.ArrayBuffer,(ReadOnlySpan<float>)labels,BufferUsageARB.StreamDraw);
                    gl.DrawArrays(PrimitiveType.Triangles,0,(uint)(labels.Length/4));
                }
            var pixels = new byte[checked(width*height)];
            gl.PixelStore(PixelStoreParameter.PackAlignment,1);
            gl.ReadPixels(0,0,w,h,PixelFormat.Red,PixelType.UnsignedByte,pixels.AsSpan());
            context.Check("counting visible walkers");
            var counts = new int[256];
            foreach (byte tag in pixels) counts[tag]++;
            return counts.Skip(1).Count(n => n >= minPixels);
        }
        finally
        {
            gl.PixelStore(PixelStoreParameter.PackAlignment,4);
            gl.Disable(EnableCap.DepthTest);
            gl.DeleteBuffer(buffer);
            gl.DeleteVertexArray(array);
            gl.DeleteFramebuffer(frame);
            gl.DeleteRenderbuffer(color);
            gl.DeleteRenderbuffer(depth);
        }
    }
}
