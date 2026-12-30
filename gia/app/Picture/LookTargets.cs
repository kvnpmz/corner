using Silk.NET.OpenGL;

namespace Gia;

public sealed unsafe partial class Look
{
    sealed record Surface(uint Id,int Width,int Height,uint[] Textures);
    readonly List<uint> buffers = [], framebuffers = [], textures = [], stores = [];
    readonly List<PaintProgram> programs = [];
    readonly Dictionary<string, uint> atlas = new(StringComparer.Ordinal);
    readonly Dictionary<string,int> units = new(StringComparer.Ordinal)
    {
        ["tex"] = 0, ["portrait"] = 1, ["cloth"] = 4, ["skin"] = 5
    };
    readonly Dictionary<int,uint> slots = [];
    readonly HashSet<int> pending = [];
    readonly GL gl;
    readonly HeadlessGL context;

    uint Texture()
    {
        uint id = gl.GenTexture();
        textures.Add(id);
        return id;
    }

    void Filter(TextureMinFilter min, TextureMagFilter mag, bool repeat)
    {
        gl.TexParameter(TextureTarget.Texture2D,TextureParameterName.TextureMinFilter,(int)min);
        gl.TexParameter(TextureTarget.Texture2D,TextureParameterName.TextureMagFilter,(int)mag);
        int wrap = (int)(repeat ? TextureWrapMode.Repeat : TextureWrapMode.ClampToEdge);
        gl.TexParameter(TextureTarget.Texture2D,TextureParameterName.TextureWrapS,wrap);
        gl.TexParameter(TextureTarget.Texture2D,TextureParameterName.TextureWrapT,wrap);
    }

    Surface Target(int w,int h,int samples,bool depth,bool linear,params InternalFormat[] formats)
    {
        uint fbo = gl.GenFramebuffer();
        framebuffers.Add(fbo);
        var targets = new uint[formats.Length];
        var attach = new DrawBufferMode[formats.Length];
        gl.BindFramebuffer(FramebufferTarget.Framebuffer,fbo);
        var type = samples == 0 ? TextureTarget.Texture2D : TextureTarget.Texture2DMultisample;
        for (int i = 0; i < formats.Length; i++)
        {
            var format = formats[i];
            var id = targets[i] = Texture();
            gl.BindTexture(type,id);
            if (samples != 0) gl.TexImage2DMultisample(type,(uint)samples,format,(uint)w,(uint)h,true);
            else
            {
                gl.TexImage2D(type,0,format,(uint)w,(uint)h,0,format == InternalFormat.R32f ? PixelFormat.Red : PixelFormat.Rgba,
                    format == InternalFormat.Rgba8 ? PixelType.UnsignedByte : PixelType.Float,null);
                bool smooth = linear && i == 0;
                Filter(smooth ? TextureMinFilter.Linear : TextureMinFilter.Nearest,
                    smooth ? TextureMagFilter.Linear : TextureMagFilter.Nearest,smooth);
            }
            var at = (FramebufferAttachment)((int)FramebufferAttachment.ColorAttachment0+i);
            gl.FramebufferTexture2D(FramebufferTarget.Framebuffer,at,type,id,0);
            attach[i] = (DrawBufferMode)at;
        }
        gl.DrawBuffers((uint)attach.Length,attach);
        if (depth)
        {
            var handle = gl.GenRenderbuffer();
            stores.Add(handle);
            gl.BindRenderbuffer(RenderbufferTarget.Renderbuffer,handle);
            if (samples == 0)
                gl.RenderbufferStorage(RenderbufferTarget.Renderbuffer,InternalFormat.DepthComponent24,(uint)w,(uint)h);
            else
                gl.RenderbufferStorageMultisample(RenderbufferTarget.Renderbuffer,(uint)samples,InternalFormat.Depth24Stencil8,(uint)w,(uint)h);
            gl.FramebufferRenderbuffer(FramebufferTarget.Framebuffer,samples == 0 ? FramebufferAttachment.DepthAttachment :
                FramebufferAttachment.DepthStencilAttachment,RenderbufferTarget.Renderbuffer,handle);
        }
        var status = gl.CheckFramebufferStatus(FramebufferTarget.Framebuffer);
        if (status != GLEnum.FramebufferComplete) throw new Failure($"Surface {w}x{h}, {samples} samples is incomplete ({status})");
        return new(fbo,w,h,targets);
    }

    void Use(Surface target)
    {
        gl.BindFramebuffer(FramebufferTarget.Framebuffer,target.Id);
        gl.Viewport(0,0,(uint)target.Width,(uint)target.Height);
    }

    void Bind(uint texture, int unit, bool ms = false)
    {
        gl.ActiveTexture((TextureUnit)((int)TextureUnit.Texture0+unit));
        gl.BindTexture(ms ? TextureTarget.Texture2DMultisample : TextureTarget.Texture2D,texture);
    }

    void Store(string name, byte[] data, int w,int h, bool smooth)
    {
        if (data.LongLength != (long)w*h*3) throw new Failure($"{name}: expected interleaved RGB");
        uint id = Texture();
        Bind(id,0);
        gl.PixelStore(PixelStoreParameter.UnpackAlignment,1);
        gl.TexImage2D(TextureTarget.Texture2D,0,InternalFormat.Rgb8,(uint)w,(uint)h,0,PixelFormat.Rgb,PixelType.UnsignedByte,(ReadOnlySpan<byte>)data);
        if (smooth) gl.GenerateMipmap(TextureTarget.Texture2D);
        Filter(smooth ? TextureMinFilter.LinearMipmapLinear : TextureMinFilter.Nearest,
            smooth ? TextureMagFilter.Linear : TextureMagFilter.Nearest,true);
        atlas[name] = id;
    }

    public void Map(string name,PaintMap image) => Store(name,Art.Pixels(image.Rgb()),image.Width,image.Height,true);

    public void Plain(string name,RawMap image,bool smooth=true)
    {
        if (image.Channels != 3) throw new Failure($"{name}: expected RGB");
        int stride = image.Width*3;
        var data = new byte[stride*image.Height];
        for (int i = 0; i < image.Height; i++)
            image.Data.AsSpan(i*stride,stride).CopyTo(data.AsSpan((image.Height-1-i)*stride));
        Store(name,data,image.Width,image.Height,smooth);
    }

    public void Maps(IReadOnlyDictionary<string,PaintMap> library)
    {
        foreach (var (name,image) in library) Map(name,image);
    }

    void RegisterCabin()
    {
        interior ??= Target(w,h,0,false,true,InternalFormat.Rgba16f);
        atlas["coupe_interior"] = interior.Textures[0];
    }

    /// Keep the light pass behind the windows on the card for the second draw.
    public void SaveCabin()
    {
        RegisterCabin();
        gl.BindFramebuffer(FramebufferTarget.ReadFramebuffer,lit.Id);
        gl.BindFramebuffer(FramebufferTarget.DrawFramebuffer,interior!.Id);
        gl.BlitFramebuffer(0,0,w,h,0,0,w,h,ClearBufferMask.ColorBufferBit,BlitFramebufferFilter.Nearest);
    }

    uint Buffer(int slot)
    {
        if ((uint)slot >= 6) throw new ArgumentOutOfRangeException(nameof(slot));
        if (slots.TryGetValue(slot,out uint id)) return id;
        id = gl.GenBuffer();
        buffers.Add(id);
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,id);
        gl.BufferData(BufferTargetARB.PixelPackBuffer,(nuint)(4*Width*Height),null,BufferUsageARB.StreamRead);
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,0);
        return slots[slot] = id;
    }

    /// Start an asynchronous RGBA transfer into a reusable slot.
    public void Queue(int slot)
    {
        if ((uint)slot >= 6) throw new ArgumentOutOfRangeException(nameof(slot));
        if (!pending.Add(slot)) throw new Failure($"Read frame slot {slot} before reusing it");
        Use(small ?? final);
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,Buffer(slot));
        gl.PixelStore(PixelStoreParameter.PackAlignment,4);
        gl.ReadPixels(0,0,(uint)Width,(uint)Height,PixelFormat.Rgba,PixelType.UnsignedByte,null);
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,0);
        gl.Flush();
        context.Check("queuing a picture");
    }

    /// Retrieve one buffer, then release it for the next frame.
    public byte[] Receive(int slot)
    {
        if (!pending.Remove(slot)) throw new Failure($"No queued picture in slot {slot}");
        gl.BindBuffer(BufferTargetARB.PixelPackBuffer,Buffer(slot));
        void* p = gl.MapBuffer(BufferTargetARB.PixelPackBuffer,BufferAccessARB.ReadOnly);
        if (p == null) throw new Failure("The graphics driver cannot read the queued picture");
        var rgb = GC.AllocateUninitializedArray<byte>(Width*Height*3);
        try
        {
            var rgba = new ReadOnlySpan<byte>(p,Width*Height*4);
            if (Native) Packed.Rgb24(Width,Height,rgba,rgb);
            else Pipeline.Rgb24(Width,Height,rgba,rgb);
        }
        finally
        {
            bool ok = gl.UnmapBuffer(BufferTargetARB.PixelPackBuffer);
            gl.BindBuffer(BufferTargetARB.PixelPackBuffer,0);
            if (!ok) throw new Failure("The graphics driver lost the queued picture");
        }
        return rgb;
    }

    public byte[] Read() { Queue(0); return Receive(0); }

    public byte[] Full()
    {
        Use(final);
        var rgba = new byte[w*h*4];
        var rgb = new byte[w*h*3];
        gl.ReadPixels(0,0,(uint)w,(uint)h,PixelFormat.Rgba,PixelType.UnsignedByte,rgba.AsSpan());
        if (Native) Packed.Rgb24(w,h,rgba,rgb);
        else Pipeline.Rgb24(w,h,rgba,rgb);
        return rgb;
    }
}
