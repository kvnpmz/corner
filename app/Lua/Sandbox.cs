namespace Gia;

public sealed partial class FilmLua
{
    private const string Sandbox = """
        local sources, null, native = ...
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
        local function gia(...)
            local value, message = native(...)
            if message then error(message, 2) end
            return value
        end
        math.random = function(...)
            if select("#", ...) == 0 then return gia("random", 0) end
            local low, high = ...
            if high == nil and low == 0 then return gia("raw", 0) end
            if high == nil then low, high = 1, low end
            assert(high < math.maxinteger, "upper limit too large")
            return gia("integers", 0, low, high + 1)
        end
        math.randomseed, string.dump = nil, nil
        local env = {
            _VERSION = _VERSION, assert = assert, error = error, ipairs = ipairs, pairs = pairs,
            next = next, rawequal = rawequal, rawget = rawget, rawlen = rawlen,
            select = select, tonumber = tonumber, tostring = tostring, type = type,
            math = math, string = string, table = table, utf8 = utf8,
            null = null, array = array, ordered = ordered, gia = gia,
            when = function(anchor) return gia("when", anchor) end,
            body = function(...) return gia("body", ...) end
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
        local function mathematics()
            local name = "house.maths"
            local code = sources[name]
            if not code then return end
            local function operator(kind, functions)
                local meta = {__metatable = kind}
                for _, operation in ipairs({"__index", "__newindex", "__add", "__sub", "__mul", "__div", "__unm", "__pow", "__len"}) do
                    meta[operation] = functions[operation]
                end
                return function(...) return setmetatable({...}, meta) end
            end
            local function kind(value)
                local tag = getmetatable(value)
                if type(tag) == "string" then return tag end
                return type(value)
            end
            local helpers = assert(load(code, "@house/maths.lua", "t", env))(operator, kind)
            modules[name] = helpers
            if sources.maths == code then modules.maths = helpers end
            for key, value in pairs(helpers) do env[key] = value end
            local audio = sources["house.audio"]
            if audio then
                local buffers = setmetatable({}, {__mode="k"})
                local function hold(clip, collect)
                    buffers[clip] = true
                    if collect then
                        collectgarbage("collect")
                        local ids = array{}
                        for item in pairs(buffers) do ids[#ids+1] = item[1] end
                        gia("audio.keep", ids)
                    end
                    return clip
                end
                local module = assert(load(audio, "@house/audio.lua", "t", env))(operator, hold)
                modules["house.audio"] = module
                if sources.audio == audio then modules.audio = module end
            end
        end
        local function tuple(...)
            local result = array{}
            for i = 1, select("#", ...) do
                local value = select(i, ...)
                if value == nil then value = null end
                result[i] = value
            end
            return result
        end
        local previousEvents
        local function duplicate(input)
            local row = getmetatable(input) == false and array{} or {}
            for key, item in pairs(input) do
                row[key] = type(item) == "table" and duplicate(item) or item
            end
            return row
        end
        local function run(action, name, hook, ...)
            if action == "maths" then return mathematics() end
            if action == "present" then return sources[name] ~= nil end
            if action == "has" and not sources[name] then return false end
            local values = requireModule(name)
            if action == "read" then return values end
            local fn = type(values) == "table" and rawget(values, hook)
            if action == "has" then return type(fn) == "function" end
            assert(type(fn) == "function", name .. ".lua has no " .. hook .. " hook")
            if action == "base" then
                local actor, frame, speech, events = ...
                if events then previousEvents = events end
                return fn(actor, frame, duplicate(previousEvents), speech)
            end
            if action == "tuple" then return tuple(fn(...)) end
            return fn(...)
        end
        local running = false
        local function invoke(...)
            if running then return run(...) end
            running = true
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
            running = false
            if not ok then error(value, 0) end
            return value
        end
        invoke("maths")
        return invoke, arrayMeta
        """;
}
