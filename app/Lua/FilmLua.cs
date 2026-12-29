using System.Text;
using System.Text.Json.Nodes;
using KeraLua;

namespace Gia;

/// A film's private Lua state, with a snapshot of its source files and the house modules.
public sealed partial class FilmLua : IDisposable
{
    private readonly Lua lua;
    private readonly LuaMemory memory = new();
    private readonly int dispatch;
    private readonly int arrayMeta;
    private bool disposed;
    private JsonArray? previousEvents;
    private int depth;
    private static readonly UTF8Encoding Utf8 = new(false, true);

    public FilmLua(string film, string house, int seed = 0)
    {
        streams.Add(new Rng(seed));
        host = Native;
        lua = new Lua(memory.Allocator, 0) { Encoding = Utf8 };
        try
        {
            lua.OpenLibs();
            if (lua.Version() != 504) throw new InvalidOperationException("GIA requires Lua 5.4");
            Check(lua.LoadBuffer(Utf8.GetBytes(Sandbox), "@sandbox", "t"));
            lua.NewTable();
            Sources(house, true);
            if (Path.GetFullPath(film) != Path.GetFullPath(house)) Sources(film, false);
            lua.PushLightUserData(0);
            lua.PushCFunction(host);
            memory.Limited = true;
            var status = lua.PCall(3, 2, 0);
            memory.Limited = false;
            Check(status);
            arrayMeta = lua.Ref(LuaRegistry.Index);
            dispatch = lua.Ref(LuaRegistry.Index);
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    private void Sources(string directory, bool house)
    {
        var path = new DirectoryInfo(Path.GetFullPath(directory));
        for (var item = path; item != null; item = item.Parent)
            if (item.LinkTarget != null)
                throw new InvalidDataException($"Lua sources must come from a real folder, not a link ({item.Name})");
        foreach (var file in path.EnumerateFiles("*.lua", SearchOption.TopDirectoryOnly))
        {
            var name = Path.GetFileNameWithoutExtension(file.Name);
            if (name.Length == 0 || name.Any(c => !char.IsAsciiLetterOrDigit(c) && c != '_' && c != '-')) continue;
            if (file.LinkTarget != null) throw new InvalidDataException($"Lua modules cannot be links ({file.Name})");
            var source = File.ReadAllBytes(file.FullName);
            lua.PushBuffer(source);
            if (house)
            {
                lua.PushCopy(-1);
                lua.SetField(-3, "house." + name);
            }
            lua.SetField(-2, name);
        }
    }

    /// Read the table returned by a module, omitting top-level function exports.
    public JsonNode? Read(string module) => Run("read", module, "", []);

    /// Test whether a film supplies a named hook.
    public bool Has(string module, string function) => Run("has", module, function, [])!.GetValue<bool>();

    /// Run one exported function with a copy of its arguments.
    public JsonNode? Call(string module, string function, params JsonNode?[] args) =>
        Run("call", module, function, args);

    /// Collect every return value from a Lua function, preserving the position of nils.
    public JsonArray CallTuple(string module, string function, params JsonNode?[] args) =>
        Run("tuple", module, function, args)!.AsArray();

    internal JsonNode? CallBase(string module, string actor, int frame, JsonArray events, JsonArray speech)
    {
        try
        {
            var value = Run("base", module, "base", [actor, frame, speech, previousEvents == events ? null : events]);
            previousEvents = events;
            return value;
        }
        catch
        {
            previousEvents = null;
            throw;
        }
    }

    private JsonNode? Run(string action, string module, string function, JsonNode?[] args)
    {
        ObjectDisposedException.ThrowIf(disposed, this);
        if (memory.Limited || (inHost && !resolving))
            throw new InvalidOperationException("Cannot re-enter this Lua hook");
        if (depth >= 32) throw new InvalidDataException("Too many nested prop lookups");
        int top = lua.GetTop();
        if (!lua.CheckStack(256 + args.Length)) throw new InvalidDataException("Too many Lua arguments");
        depth++;
        try
        {
            lua.RawGetInteger(LuaRegistry.Index, dispatch);
            lua.PushString(action);
            lua.PushBuffer(Utf8.GetBytes(module));
            lua.PushBuffer(Utf8.GetBytes(function));
            foreach (var arg in args)
            {
                if (arg == null) lua.PushNil();
                else Push(arg, 0);
            }
            memory.Limited = true;
            var status = lua.PCall(3 + args.Length, 1, 0);
            memory.Limited = false;
            Check(status);
            return Result(action == "read");
        }
        finally
        {
            memory.Limited = false;
            lua.SetTop(top);
            depth--;
            GC.KeepAlive(host);
            GC.KeepAlive(memory);
        }
    }

    private void Check(LuaStatus status)
    {
        if (status == LuaStatus.OK) return;
        var message = lua.Type(-1) == LuaType.String
            ? Encoding.UTF8.GetString(lua.ToBuffer(-1, false))
            : lua.TypeName(-1);
        throw new InvalidDataException($"Lua {status}: {message}");
    }

    /// Check that the house probe runs with sealed, repeatable Lua states.
    public static string Probe(string root)
    {
        var house = Path.Combine(root, "house");
        using var first = new FilmLua(house, house, 7481);
        using var second = new FilmLua(house, house, 7481);
        var result = first.Read("probe");
        var version = result?["version"]?.GetValue<string>();
        if (version != "Lua 5.4" || result?["sealed"]?.GetValue<bool>() != true ||
            result?["draw"] is not JsonArray { Count: 3 } || !JsonNode.DeepEquals(result, second.Read("probe")))
            throw new InvalidDataException("Lua probe failed the isolation or seed check");
        return version;
    }

    public void Dispose()
    {
        if (disposed) return;
        if (inHost) throw new InvalidOperationException("Cannot close a Lua state while a hook is running");
        disposed = true;
        lua.Dispose();
        GC.KeepAlive(memory);
    }
}
