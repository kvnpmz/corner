using System.Text.Json;
using System.Text.Json.Nodes;
using KeraLua;

namespace Gia;

public sealed partial class FilmLua
{
    private readonly Dictionary<string, Func<JsonNode?[], JsonNode?>> callbacks = new(StringComparer.Ordinal);
    private readonly LuaFunction host;
    private bool inHost, resolving;

    /// Give a film a named operation, callable as gia("name", ...), without exposing the host environment.
    public FilmLua Bind(string name, Func<JsonNode?[], JsonNode?> function)
    {
        ObjectDisposedException.ThrowIf(disposed, this);
        ArgumentException.ThrowIfNullOrEmpty(name);
        ArgumentNullException.ThrowIfNull(function);
        callbacks[name] = function;
        return this;
    }

    /// Call a hook with arrays, numbers, vectors, matrices or JSON values.
    public JsonNode? CallValues(string module, string function, params object?[] args) =>
        Call(module, function, Array.ConvertAll(args, item => item switch
        {
            null => null,
            JsonNode data => data,
            Vec vector => vector.ToJson(),
            Mat matrix => matrix.ToJson(),
            _ => JsonSerializer.SerializeToNode(item)
        }));

    private int Native(nint state)
    {
        var limited = memory.Limited;
        bool enclosingHost = inHost, enclosingLookup = resolving;
        memory.Limited = false;
        inHost = true;
        try
        {
            if (state != lua.Handle || !lua.CheckStack(256)) throw new InvalidOperationException("Invalid Lua stack");
            string name = Text(1);
            resolving = name is "spot" or "prop_at" or "pose.crew";
            switch (name)
            {
                case "rng":
                case "raw":
                case "random":
                case "uniform":
                case "integers":
                case "normal":
                case "standard_normal":
                case "beta":
                case "choice":
                    Draw(name);
                    break;
                case "rx": Push(Model.Rx(Number(2))); break;
                case "ry": Push(Model.Ry(Number(2))); break;
                case "rz": Push(Model.Rz(Number(2))); break;
                case "align": Push(Model.Align(VectorAt(2), lua.IsNoneOrNil(3) ? null : VectorAt(3))); break;
                case "length": lua.PushNumber(VectorAt(2).Length); break;
                case "cross": Push(VectorAt(2).Cross(VectorAt(3))); break;
                case "norm": Push(VectorAt(2).Unit); break;
                case "dot": lua.PushNumber(VectorAt(2).Dot(VectorAt(3))); break;
                case "col": Push(Model.Col(Text(2))); break;
                case "mv": Push(MatrixAt(2) * VectorAt(3)); break;
                case "vm": Push(VectorAt(2) * MatrixAt(3)); break;
                case "mm": Push(MatrixAt(2) * MatrixAt(3)); break;
                case "slerp": Push(Rotation.Spherical(MatrixAt(2), MatrixAt(3), Number(4))); break;
                case "axis_angle": Push(Rotation.AxisAngle(VectorAt(2), Number(3))); break;
                case "between": Push(Rotation.Between(VectorAt(2), VectorAt(3))); break;
                case "steady": Steady(); break;
                default: Custom(name); break;
            }
            return 1;
        }
        catch (Exception error)
        {
            lua.SetTop(0);
            lua.PushNil();
            lua.PushBuffer(System.Text.Encoding.UTF8.GetBytes(error.Message));
            return 2;
        }
        finally
        {
            inHost = enclosingHost;
            resolving = enclosingLookup;
            memory.Limited = limited;
        }
    }

    private void Custom(string name)
    {
        if (!callbacks.TryGetValue(name, out var fn)) throw new InvalidOperationException($"Unknown GIA operation '{name}'");
        var arguments = new JsonNode?[lua.GetTop() - 1];
        for (var i = 0; i < arguments.Length; i++) arguments[i] = Result(false, i + 2);
        var result = fn(arguments);
        if (result == null) lua.PushNil();
        else Push(result, 0);
    }

    private string Text(int index) => lua.Type(index) == LuaType.String
        ? Utf8.GetString(lua.ToBuffer(index, false))
        : throw new InvalidDataException("Expected Lua text");

    private double Number(int index)
    {
        if (lua.Type(index) != LuaType.Number || !double.IsFinite(lua.ToNumber(index)))
            throw new InvalidDataException("Expected a finite number");
        return lua.ToNumber(index);
    }

    private long Integer(int index) => lua.IsInteger(index)
        ? lua.ToInteger(index)
        : throw new InvalidDataException("Expected an integer");

    private int Size(int index)
    {
        if (!lua.IsTable(index)) throw new InvalidDataException("Expected a list of values");
        return checked((int)lua.RawLen(index));
    }

    private Vec VectorAt(int index)
    {
        if (Size(index) != 3) throw new InvalidDataException("A vector needs three coordinates");
        index = lua.AbsIndex(index);
        Span<double> values = stackalloc double[3];
        for (int i = 0; i < 3; i++)
        {
            lua.RawGetInteger(index, i + 1);
            values[i] = Number(-1);
            lua.Pop(1);
        }
        return new Vec(values);
    }

    private Mat MatrixAt(int index)
    {
        if (Size(index) != 3) throw new InvalidDataException("A rotation needs three rows");
        index = lua.AbsIndex(index);
        Span<Vec> rows = stackalloc Vec[3];
        for (int i = 0; i < 3; i++)
        {
            lua.RawGetInteger(index, i + 1);
            rows[i] = VectorAt(-1);
            lua.Pop(1);
        }
        return new Mat(rows[0], rows[1], rows[2]);
    }

    private void Push(Vec row)
    {
        if (!row.IsFinite) throw new InvalidDataException("Vector coordinates must be finite");
        lua.CreateTable(3, 0);
        for (var i = 0; i < 3; i++)
        {
            lua.PushNumber(row[i]);
            lua.RawSetInteger(-2, i + 1);
        }
    }

    private void Push(Mat matrix)
    {
        lua.CreateTable(3, 0);
        for (var i = 0; i < 3; i++)
        {
            Push(matrix[i]);
            lua.RawSetInteger(-2, i + 1);
        }
    }

    private void Steady()
    {
        var width = lua.IsNoneOrNil(3) ? 8 : checked((int)Integer(3));
        var points = new Vec[Size(2)];
        for (int i = 0; i < points.Length; i++)
        {
            lua.RawGetInteger(2, i + 1);
            points[i] = VectorAt(-1);
            lua.Pop(1);
        }
        memory.Reserve(200L * points.Length);
        var path = Motion.Steady(points, width);
        ArrayTable(path.Length);
        for (int i = 0; i < path.Length; i++)
        {
            Push(path[i]);
            lua.RawSetInteger(-2, i + 1);
        }
    }

    private void ArrayTable(int count)
    {
        lua.CreateTable(count, 0);
        lua.RawGetInteger(LuaRegistry.Index, arrayMeta);
        lua.SetMetaTable(-2);
    }
}
