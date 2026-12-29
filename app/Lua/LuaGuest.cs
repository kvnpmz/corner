using System.Text.Json.Nodes;
using KeraLua;

namespace Gia;

public sealed partial class FilmLua
{
    /// Check the module's declared arguments without executing a painting or motion callback.
    internal void CheckGuest(string name, string key)
    {
        ObjectDisposedException.ThrowIf(disposed,this);
        if (memory.Limited || inHost) throw new InvalidOperationException("Register the cast outside a Lua hook");
        int top = lua.GetTop();
        try
        {
            lua.RawGetInteger(LuaRegistry.Index,dispatch);
            lua.PushString("read");
            lua.PushString(name);
            lua.PushString("");
            memory.Limited = true;
            var status = lua.PCall(3,1,0);
            memory.Limited = false;
            Check(status);
            Data.Require(lua.IsTable(-1),key,$"return a table from {name}.lua");
            lua.PushString("KEY");
            var id = lua.RawGet(-2);
            Data.Require(id == LuaType.Nil || id == LuaType.String && Text(-1) == key,key,"adapter ID differs");
            lua.Pop(1);
            var missing = new List<string>();
            foreach (var (hook,count) in Ensemble.Operations)
            {
                int expected = count.Int();
                lua.PushString(hook);
                if (lua.RawGet(-2) == LuaType.Function && !lua.IsCFunction(-1))
                {
                    var info = new LuaDebug();
                    if (lua.GetInfo(">u",ref info) && (info.NumberParameters == expected ||
                        Convert.ToBoolean(info.IsVarArg) && info.NumberParameters < expected)) continue;
                }
                else lua.Pop(1);
                missing.Add(hook+"/"+expected);
            }
            Data.Require(missing.Count == 0,key,$"{name}.lua must implement {string.Join(", ",missing)}");
        }
        finally
        {
            memory.Limited = false;
            lua.SetTop(top);
            GC.KeepAlive(host);
            GC.KeepAlive(memory);
        }
    }
}
