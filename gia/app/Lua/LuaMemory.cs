using KeraLua;
using System.Runtime.InteropServices;

namespace Gia;

internal sealed class LuaMemory
{
    public readonly LuaAlloc Allocator;
    public bool Limited;
    private nuint used;
    private const nuint limit = 128 * 1024 * 1024;

    public void Reserve(long bytes)
    {
        if (bytes < 0 || bytes > (long)limit - (long)used)
            throw new InvalidDataException("Lua memory limit reached");
    }

    public LuaMemory() => Allocator = Allocate;

    private unsafe nint Allocate(nint user, nint pointer, nuint oldSize, nuint newSize)
    {
        var before = pointer == 0 ? 0 : oldSize;
        if (newSize == 0)
        {
            NativeMemory.Free((void*)pointer);
            used -= before;
            return 0;
        }
        if (Limited && newSize > before && (newSize > limit || used - before > limit - newSize))
            return 0;
        try
        {
            var next = (nint)NativeMemory.Realloc((void*)pointer, newSize);
            used = used - before + newSize;
            return next;
        }
        catch (OutOfMemoryException)
        {
            return 0;
        }
    }
}
