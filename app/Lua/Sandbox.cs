namespace Gia;

public sealed partial class FilmLua
{
    private const string Sandbox = """
        local sources, seed, null = ...
        local modules, pending = {}, {}
        local arrayMeta = { __metatable = false }
        local function array(values)
            return setmetatable(values or {}, arrayMeta)
        end
        local function ordered(pairs)
            local keys, out = {}, {}
            assert(#pairs % 2 == 0, "ordered expects names followed by values")
            for i = 1, #pairs, 2 do
                local key, value = pairs[i], pairs[i+1]
                assert(type(key) == "string" and value ~= nil and out[key] == nil, "invalid or duplicate field")
                keys[#keys+1], out[key] = key, value
            end
            return setmetatable(out, { __order = keys, __metatable = false })
        end
        math.randomseed(seed)
        math.randomseed, string.dump = nil, nil
        local env = {
            _VERSION = _VERSION, assert = assert, error = error, ipairs = ipairs, pairs = pairs,
            next = next, rawequal = rawequal, rawget = rawget, rawlen = rawlen,
            select = select, tonumber = tonumber, tostring = tostring, type = type,
            math = math, string = string, table = table, utf8 = utf8,
            null = null, array = array, ordered = ordered
        }
        env._G = env
        local exhausted
        local function protect(ok, ...)
            if exhausted then error("Lua instruction limit reached", 0) end
            return ok, ...
        end
        env.pcall = function(...) return protect(pcall(...)) end
        local function requireModule(name)
            assert(type(name) == "string" and sources[name], "expected a film or house Lua module")
            if modules[name] ~= nil then return modules[name] end
            assert(not pending[name], "circular Lua module: " .. name)
            local chunk = assert(load(sources[name], "@" .. name .. ".lua", "t", env))
            pending[name] = true
            local ok, value = pcall(chunk, name)
            pending[name] = nil
            if not ok then error(value, 0) end
            if value == nil then value = true end
            modules[name] = value
            return value
        end
        env.require = requireModule
        local function run(action, name, hook, ...)
            local values = requireModule(name)
            if action == "read" then return values end
            local fn = type(values) == "table" and rawget(values, hook)
            if action == "has" then return type(fn) == "function" end
            assert(type(fn) == "function", name .. ".lua has no " .. hook .. " hook")
            return fn(...)
        end
        local function invoke(...)
            local ticks = 0
            exhausted = false
            debug.sethook(function()
                ticks = ticks + 1
                if ticks > 2000 then
                    exhausted = true
                    error("Lua instruction limit reached", 0)
                end
            end, "", 10000)
            local ok, value = pcall(run, ...)
            debug.sethook()
            if not ok then error(value, 0) end
            return value
        end
        return invoke, arrayMeta
        """;
}
