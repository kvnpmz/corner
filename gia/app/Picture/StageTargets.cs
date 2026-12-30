using Silk.NET.OpenGL;

namespace Gia;

public sealed unsafe partial class Stage
{
    uint Frame()
    {
        uint f = gl.GenFramebuffer();
        surfaces.Add(f);
        gl.BindFramebuffer(FramebufferTarget.Framebuffer, f);
        return f;
    }

    void Complete()
    {
        var status = gl.CheckFramebufferStatus(FramebufferTarget.Framebuffer);
        if (status != GLEnum.FramebufferComplete) throw new Failure($"Early stage framebuffer is incomplete ({status}).");
    }

    uint Screen(int samples)
    {
        uint frame = Frame();
        void Attach(FramebufferAttachment attachment, InternalFormat format)
        {
            uint id = gl.GenRenderbuffer();
            stores.Add(id);
            gl.BindRenderbuffer(RenderbufferTarget.Renderbuffer, id);
            if (samples == 0) gl.RenderbufferStorage(RenderbufferTarget.Renderbuffer, format, (uint)Width, (uint)Height);
            else gl.RenderbufferStorageMultisample(RenderbufferTarget.Renderbuffer, (uint)samples, format, (uint)Width, (uint)Height);
            gl.FramebufferRenderbuffer(FramebufferTarget.Framebuffer, attachment, RenderbufferTarget.Renderbuffer, id);
        }
        Attach(FramebufferAttachment.ColorAttachment0, InternalFormat.Rgba8);
        Attach(FramebufferAttachment.DepthAttachment, InternalFormat.DepthComponent24);
        Complete();
        return frame;
    }

    void Bind(uint id, int unit)
    {
        gl.ActiveTexture((TextureUnit)((int)TextureUnit.Texture0 + unit));
        gl.BindTexture(TextureTarget.Texture2D, id);
    }

    uint Texture(bool repeat = false)
    {
        uint id = gl.GenTexture();
        textures.Add(id);
        Bind(id, 0);
        int edge = (int)(repeat ? TextureWrapMode.Repeat : TextureWrapMode.ClampToEdge);
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapS, edge);
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureWrapT, edge);
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMinFilter,
            (int)(repeat ? TextureMinFilter.LinearMipmapLinear : TextureMinFilter.Linear));
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureMagFilter, (int)TextureMagFilter.Linear);
        return id;
    }

    (uint Frame, uint Depth) ShadowTarget(uint size)
    {
        uint frame = Frame(), depth = Texture();
        gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.DepthComponent24, size, size, 0, PixelFormat.DepthComponent, PixelType.Float, null);
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureCompareMode, (int)GLEnum.CompareRefToTexture);
        gl.TexParameter(TextureTarget.Texture2D, TextureParameterName.TextureCompareFunc, (int)GLEnum.Lequal);
        gl.FramebufferTexture2D(FramebufferTarget.Framebuffer, FramebufferAttachment.DepthAttachment, TextureTarget.Texture2D, depth, 0);
        gl.DrawBuffer(DrawBufferMode.None);
        gl.ReadBuffer(ReadBufferMode.None);
        Complete();
        return (frame, depth);
    }

    (uint Frame, uint Color) FocusTarget()
    {
        uint frame = Frame(), color = Texture();
        gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgb8, (uint)Width, (uint)Height, 0, PixelFormat.Rgb, PixelType.UnsignedByte, null);
        gl.FramebufferTexture2D(FramebufferTarget.Framebuffer, FramebufferAttachment.ColorAttachment0, TextureTarget.Texture2D, color, 0);
        Complete();
        return (frame, color);
    }

    public void Register(string name, RawMap image)
    {
        CheckThread();
        var pixels = StageMaps.Rgba(image);
        if (!maps.TryGetValue(name, out var id)) maps[name] = id = Texture(true);
        else Bind(id, 0);
        gl.TexImage2D(TextureTarget.Texture2D, 0, InternalFormat.Rgba8, (uint)image.Width, (uint)image.Height, 0,
            PixelFormat.Rgba, PixelType.UnsignedByte, (ReadOnlySpan<byte>)pixels);
        gl.GenerateMipmap(TextureTarget.Texture2D);
        gl.TexParameter(TextureTarget.Texture2D, (TextureParameterName)0x84FE, 4f);
        context.Check($"uploading early texture {name}");
    }

    void CopyColor(uint target)
    {
        gl.BindFramebuffer(FramebufferTarget.ReadFramebuffer, screen);
        gl.BindFramebuffer(FramebufferTarget.DrawFramebuffer, target);
        gl.BlitFramebuffer(0, 0, Width, Height, 0, 0, Width, Height, ClearBufferMask.ColorBufferBit, BlitFramebufferFilter.Nearest);
    }
}
