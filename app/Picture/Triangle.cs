using Silk.NET.OpenGL;

namespace Gia;

public sealed record TriangleFrame(string Renderer, int Width, int Height, byte[] Rgba, int LightGain);

/// Draw the same triangle facing towards and away from the film light.
public static class Triangle
{
    const int Width = 256, Height = 256;

    public static unsafe TriangleFrame Draw(string root)
    {
        using var context = new HeadlessGL();
        var gl = context.Gl;
        string source = File.ReadAllText(Path.Combine(root, "shaders", "light.glsl"));
        using var light = new PaintProgram(gl, "light.glsl", PaintProgram.Vertex, source);
        uint target = gl.GenFramebuffer();
        uint paint = gl.GenRenderbuffer();
        uint texture = gl.GenTexture();
        uint vertices = gl.GenBuffer();
        uint array = gl.GenVertexArray();
        try
        {
            gl.BindFramebuffer(FramebufferTarget.Framebuffer, target);
            gl.BindRenderbuffer(RenderbufferTarget.Renderbuffer, paint);
            gl.RenderbufferStorage(RenderbufferTarget.Renderbuffer, InternalFormat.Rgb8, Width, Height);
            gl.FramebufferRenderbuffer(FramebufferTarget.Framebuffer, FramebufferAttachment.ColorAttachment0, RenderbufferTarget.Renderbuffer, paint);
            if (gl.CheckFramebufferStatus(FramebufferTarget.Framebuffer) != GLEnum.FramebufferComplete)
                throw new InvalidOperationException("OpenGL could not allocate the drawing surface.");
            gl.Viewport(0, 0, Width, Height);
            gl.BindVertexArray(array);
            gl.BindBuffer(BufferTargetARB.ArrayBuffer, vertices);
            light.PackedLayout();
            gl.BindTexture(TextureTarget.Texture2D, texture);
            ReadOnlySpan<byte> grey = [128, 128, 128, 255];
            gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgba8, 1, 1, 0, PixelFormat.Rgba, PixelType.UnsignedByte, grey);
            gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter, (int)TextureMinFilter.Linear);
            light.Use();
            ReadOnlySpan<float> identity = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
            gl.UniformMatrix4(light["vp"], 1, false, identity);
            gl.Uniform3(light["eye"], 0f, 0f, 4f);
            gl.Uniform1(light["mode"], 2);
            gl.ClearColor(.055f, .085f, .15f, 1f);
            context.Check("preparing the lighting test");

            byte[] dim = DrawFace(-1), lit = DrawFace(1);
            int center = 4 * ((Height / 2) * Width + Width / 2);
            int gain = lit[center] - dim[center];
            if (gain < 32 || lit[center] <= lit[0] + 60 || lit[0] != dim[0])
                throw new InvalidOperationException($"The lighting test failed. Centre red was {dim[center]} then {lit[center]}, corner red {lit[0]}.");
            return new TriangleFrame(context.Renderer, Width, Height, lit, gain);

            byte[] DrawFace(float facing)
            {
                float x = -.44f * facing, y = .74f * facing;
                ReadOnlySpan<float> data = [
                    -.86f, -.72f, 0, x, y, .51f, 0, 0, .93f, .22f, .07f, 3,
                     .86f, -.72f, 0, x, y, .51f, 1, 0, .16f, .51f, .92f, 3,
                        0,  .82f, 0, x, y, .51f, .5f, 1, .94f, .79f, .24f, 3
                ];
                gl.BufferData(BufferTargetARB.ArrayBuffer, data, BufferUsageARB.StreamDraw);
                gl.Clear(ClearBufferMask.ColorBufferBit);
                gl.DrawArrays(PrimitiveType.Triangles, 0, 3);
                byte[] rgba = new byte[4 * Width * Height];
                gl.ReadPixels(0, 0, Width, Height, PixelFormat.Rgba, PixelType.UnsignedByte, rgba.AsSpan());
                context.Check("drawing the lit triangle");
                return rgba;
            }
        }
        finally
        {
            gl.DeleteVertexArray(array);
            gl.DeleteBuffer(vertices);
            gl.DeleteTexture(texture);
            gl.DeleteFramebuffer(target);
            gl.DeleteRenderbuffer(paint);
        }
    }
}
