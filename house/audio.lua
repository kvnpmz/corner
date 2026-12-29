--- Mix whole sound buffers at 48 kHz, 1,600 samples per picture.
local operator, hold = ...
local audio = {rate=48000, spf=1600, fps=30}
local clip
local function wrap(info)
    return hold(clip(info[1], info[2], info[3]), info[4])
end

local function buffer(name, ...)
    return wrap(gia("audio", name, ...))
end

clip = operator("sound", {
    __add = function(a,b) return buffer("+", a, b) end,
    __sub = function(a,b) return buffer("-", a, b) end,
    __mul = function(a,b) return buffer("*", a, b) end,
    __div = function(a,b) return buffer("/", a, b) end,
    __pow = function(a,b) return buffer("^", a, b) end,
    __unm = function(a) return buffer("*", a, -1) end,
    __len = function(a) return a[2] end
})

for _, name in ipairs({
    "clock", "time", "shorten", "concat", "linspace", "speech", "norm", "filt", "shelf", "resample", "slice", "shift",
    "abs", "sin", "cos", "exp", "tanh", "sqrt", "cumsum", "maximum", "minimum", "clip",
    "peak", "gaussian", "interp", "channel", "stereo", "raw", "stem"
}) do
    audio[name] = function(...) return buffer(name, ...) end
end

function audio.air(stream, length, low, high) return buffer("air", stream.id, length, low, high) end
--- Find each landing on the performed walk, with the actor, foot and fractional frame.
function audio.contacts(actors) return gia("mix", "contacts", actors) end

function audio.shoe(stream, actor, frequency) return buffer("shoe", stream.id, actor, frequency) end
function audio.effect(name, seconds, stream) return buffer("effect", name, seconds, stream.id) end
function audio.random(stream, length) return buffer("noise", stream.id, length) end

for _, name in ipairs({"std", "rms", "db", "max", "min", "mean"}) do
    audio[name] = function(...) return gia("audio", name, ...) end
end

--- Place a recording on its own layer at a frame, line or sample offset.
function audio.add(stem, clip, options) gia("mix", "add", stem, clip, options) end

--- Place a house sound at a frame, moment, cue or word.
function audio.fx(name, options) gia("mix", "fx", name, options) end

--- Change a record's perspective without losing the playback position.
function audio.radio(name, options) gia("mix", "radio", name, options) end

--- Bring up an engine, optionally leading it with a starter.
function audio.engine(options) gia("mix", "engine", options) end

for _, name in ipairs({"set", "multiply", "overlay"}) do
    audio[name] = function(stem, clip, start, finish) gia("mix", name, stem, clip, start, finish) end
end

function audio.saturate(stem, gain, scale, start, finish)
    gia("mix", "saturate", stem, gain, scale, start, finish)
end

function audio.repair(module, key, name, info)
    return require(module).repair(key, name, wrap(info))
end

function audio.process(e, info)
    local x = wrap(info)
    local process = require("sound").process
    if process then return process(e, x) end
    return audio.speech(x)
end

function audio.reflection(e, info)
    require("sound").reflection(audio, e, wrap(info))
end

function audio.design(events, samples)
    audio.events, audio.samples = events, samples
    require("sound").design(audio)
    audio.events, audio.samples = nil, nil
end

function audio.check_stems(events, samples)
    audio.events, audio.samples = events, samples
    require("checks").check_stems(events, audio)
    audio.events, audio.samples = nil, nil
end

return audio
