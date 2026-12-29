using System.Buffers;
using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using KeraLua;

namespace Gia;

public sealed partial class FilmLua
{
    private void Push(JsonNode? item, int depth)
    {
        if (depth > 64) throw new InvalidDataException("Lua argument exceeds 64 levels");
        switch (item)
        {
            case null:
                lua.PushLightUserData(0);
                break;
            case JsonObject obj:
                lua.CreateTable(0, obj.Count);
                foreach (var field in obj)
                {
                    lua.PushBuffer(Utf8.GetBytes(field.Key));
                    Push(field.Value, depth + 1);
                    lua.RawSet(-3);
                }
                break;
            case JsonArray rows:
                lua.CreateTable(rows.Count, 0);
                lua.RawGetInteger(LuaRegistry.Index, arrayMeta);
                lua.SetMetaTable(-2);
                for (int i = 0; i < rows.Count; i++)
                {
                    Push(rows[i], depth + 1);
                    lua.RawSetInteger(-2, i + 1);
                }
                break;
            case JsonValue value:
                if (value.TryGetValue<string>(out var text)) lua.PushBuffer(Utf8.GetBytes(text));
                else if (value.TryGetValue<bool>(out var flag)) lua.PushBoolean(flag);
                else if (value.TryGetValue<int>(out var number)) lua.PushInteger(number);
                else if (value.TryGetValue<long>(out var integer)) lua.PushInteger(integer);
                else if (value.TryGetValue<double>(out var real) && double.IsFinite(real)) lua.PushNumber(real);
                else if (value.TryGetValue<float>(out var single) && float.IsFinite(single)) lua.PushNumber(single);
                else if (value.GetValueKind() == JsonValueKind.Number &&
                    double.TryParse(value.ToJsonString(), NumberStyles.Float, CultureInfo.InvariantCulture, out real)
                    && double.IsFinite(real)) lua.PushNumber(real);
                else if (value.GetValueKind() is JsonValueKind.Array or JsonValueKind.Object or JsonValueKind.String)
                    Push(JsonNode.Parse(value.ToJsonString()), depth + 1);
                else throw new InvalidDataException("Unsupported Lua argument");
                break;
        }
    }

    private JsonNode? Result(bool skipHooks, int index = -1)
    {
        var bytes = new ArrayBufferWriter<byte>();
        using (var writer = new Utf8JsonWriter(bytes))
            Write(writer, index, new HashSet<nint>(), skipHooks);
        return JsonNode.Parse(bytes.WrittenSpan);
    }

    private void Write(Utf8JsonWriter writer, int index, HashSet<nint> path, bool skipHooks = false)
    {
        if (writer.CurrentDepth > 63 || writer.BytesCommitted + writer.BytesPending > 64L * 1024 * 1024)
            throw new InvalidDataException("Lua result is too large or too deeply nested");
        switch (lua.Type(index))
        {
            case LuaType.Nil:
            case LuaType.LightUserData when lua.ToUserData(index) == 0:
                writer.WriteNullValue();
                break;
            case LuaType.Boolean:
                writer.WriteBooleanValue(lua.ToBoolean(index));
                break;
            case LuaType.String:
                writer.WriteStringValue(Utf8.GetString(lua.ToBuffer(index, false)));
                break;
            case LuaType.Number when lua.IsInteger(index):
                writer.WriteNumberValue(lua.ToInteger(index));
                break;
            case LuaType.Number:
                var number = lua.ToNumber(index);
                if (!double.IsFinite(number)) throw new InvalidDataException("Lua numbers must be finite");
                writer.WriteNumberValue(number);
                break;
            case LuaType.Table:
                var pointer = lua.ToPointer(index);
                if (!path.Add(pointer)) throw new InvalidDataException("Circular Lua data");
                WriteTable(writer, lua.AbsIndex(index), path, skipHooks);
                path.Remove(pointer);
                break;
            default:
                throw new InvalidDataException($"A Lua {lua.TypeName(index)} is not film data");
        }
    }

    private void WriteTable(Utf8JsonWriter writer, int index, HashSet<nint> path, bool skipHooks)
    {
        var array = false;
        List<string>? order = null;
        if (lua.GetMetaTable(index))
        {
            lua.RawGetInteger(LuaRegistry.Index, arrayMeta);
            array = lua.RawEqual(-1, -2);
            lua.Pop(1);
            lua.PushString("__order");
            if (lua.RawGet(-2) == LuaType.Table)
            {
                order = [];
                for (var i = 1; lua.RawGetInteger(-1, i) == LuaType.String; i++)
                {
                    order.Add(Utf8.GetString(lua.ToBuffer(-1, false)));
                    lua.Pop(1);
                }
                lua.Pop(1);
            }
            lua.Pop(2);
        }

        long count = 0, last = 0;
        List<string>? fields = null;
        lua.PushNil();
        while (lua.Next(index))
        {
            if (lua.IsInteger(-2) && lua.ToInteger(-2) > 0)
            {
                count++;
                last = Math.Max(last, lua.ToInteger(-2));
            }
            else if (lua.Type(-2) == LuaType.String)
            {
                if (!skipHooks || !lua.IsFunction(-1))
                    (fields ??= []).Add(Utf8.GetString(lua.ToBuffer(-2, false)));
            }
            else throw new InvalidDataException("Use strings for fields or positive integers for array indices");
            lua.Pop(1);
        }
        if (array || count > 0)
        {
            if (fields != null || count != last || order != null)
                throw new InvalidDataException("Use a dense Lua array starting at 1, without named fields");
            writer.WriteStartArray();
            for (var i = 1; i <= count; i++)
            {
                lua.RawGetInteger(index, i);
                Write(writer, -1, path);
                lua.Pop(1);
            }
            writer.WriteEndArray();
            return;
        }

        writer.WriteStartObject();
        if (fields != null)
        {
            fields.Sort(StringComparer.Ordinal);
            if (order != null)
            {
                var remaining = new HashSet<string>(fields, StringComparer.Ordinal);
                var sequence = order.Where(remaining.Remove).ToList();
                sequence.AddRange(fields.Where(remaining.Contains));
                fields = sequence;
            }
            foreach (var field in fields)
            {
                writer.WritePropertyName(field);
                lua.PushBuffer(Utf8.GetBytes(field));
                lua.RawGet(index);
                Write(writer, -1, path);
                lua.Pop(1);
            }
        }
        writer.WriteEndObject();
    }
}
