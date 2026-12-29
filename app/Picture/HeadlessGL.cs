using System.Runtime.InteropServices;
using Silk.NET.OpenGL;

namespace Gia;

/// Own a surfaceless Mesa OpenGL context on the drawing thread.
public sealed unsafe partial class HeadlessGL : IDisposable
{
    const string Egl = "libEGL.so.1";
    const uint Surfaceless = 0x31DD;
    const uint OpenGL = 0x30A2;
    const int None = 0x3038;
    const int SurfaceType = 0x3033;
    const int Pbuffer = 0x0001;
    const int RenderableType = 0x3040;
    const int OpenGLBit = 0x0008;
    const int Major = 0x3098;
    const int Minor = 0x30FB;
    const int Profile = 0x30FD;
    const int CoreBit = 1;

    [LibraryImport(Egl)] private static partial nint eglGetPlatformDisplay(uint platform, nint display, nint attributes);
    [LibraryImport(Egl)] private static partial int eglInitialize(nint display, out int major, out int minor);
    [LibraryImport(Egl)] private static partial int eglBindAPI(uint api);
    [LibraryImport(Egl)] private static partial int eglChooseConfig(nint display, int* attributes, out nint config, int count, out int found);
    [LibraryImport(Egl)] private static partial nint eglCreateContext(nint display, nint config, nint share, int* attributes);
    [LibraryImport(Egl)] private static partial int eglMakeCurrent(nint display, nint draw, nint read, nint context);
    [LibraryImport(Egl)] private static partial nint eglGetCurrentContext();
    [LibraryImport(Egl)] private static partial int eglDestroyContext(nint display, nint context);
    [LibraryImport(Egl)] private static partial int eglTerminate(nint display);
    [LibraryImport(Egl)] private static partial int eglGetError();
    [LibraryImport(Egl, StringMarshalling = StringMarshalling.Utf8)] private static partial nint eglGetProcAddress(string name);

    static readonly Lock DisplayLock = new();
    static int displayUsers;
    readonly int thread = Environment.CurrentManagedThreadId;
    nint display;
    nint context;
    public GL Gl { get; }
    public string Renderer { get; }

    public HeadlessGL()
    {
        if (eglGetCurrentContext() != 0)
            throw new InvalidOperationException("This drawing thread already has an EGL context.");
        lock (DisplayLock)
        {
            display = eglGetPlatformDisplay(Surfaceless, 0, 0);
            Require(display != 0, "open the surfaceless display");
            if (displayUsers == 0)
                Require(eglInitialize(display, out _, out _) != 0, "initialize the display");
            displayUsers++;
        }
        try
        {
            Require(eglBindAPI(OpenGL) != 0, "select OpenGL");
            int* attributes = stackalloc int[] { SurfaceType, Pbuffer, RenderableType, OpenGLBit, None };
            Require(eglChooseConfig(display, attributes, out nint config, 1, out int found) != 0 && found == 1, "find an OpenGL configuration");
            int* version = stackalloc int[] { Major, 3, Minor, 3, Profile, CoreBit, None };
            context = eglCreateContext(display, config, 0, version);
            Require(context != 0, "create an OpenGL 3.3 core context");
            Require(eglMakeCurrent(display, 0, 0, context) != 0, "activate the context");
            Gl = GL.GetApi(eglGetProcAddress);
            Renderer = Gl.GetStringS(StringName.Renderer);
            Check("reading the renderer");
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    static void Require(bool success, string operation)
    {
        if (!success)
            throw new InvalidOperationException($"EGL could not {operation} (0x{eglGetError():X4}).");
    }

    public void Check(string operation)
    {
        GLEnum error = Gl.GetError();
        if (error != GLEnum.NoError)
            throw new InvalidOperationException($"OpenGL reported {error} while {operation}.");
    }

    public void Dispose()
    {
        if (display == 0) return;
        if (thread != Environment.CurrentManagedThreadId)
            throw new InvalidOperationException("Close the OpenGL context on the thread that drew the film.");
        Gl?.Dispose();
        if (context != 0)
        {
            eglMakeCurrent(display, 0, 0, 0);
            eglDestroyContext(display, context);
            context = 0;
        }
        lock (DisplayLock)
        {
            if (--displayUsers == 0) eglTerminate(display);
            display = 0;
        }
    }
}
