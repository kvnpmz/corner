--- Make vectors, matrices, rotations, timing curves and repeatable random choices.
local operator, kind = ...
local api = {}
local vector, matrix
local function coordinate(x)
    assert(type(x) == "number", "expected a coordinate")
    return x * 1.0
end

--- Construct an XYZ vector from three coordinates, one grey level or a row.
local function vec(x, y, z)
    if type(x) == "table" then
        assert(#x == 3, "a vector needs three coordinates")
        x, y, z = x[1], x[2], x[3]
    elseif y == nil and z == nil then
        y, z = x, x
    end
    return vector(coordinate(x), coordinate(y), coordinate(z))
end

--- Construct a three by three matrix from rows, in row order.
local function mat(a, b, c)
    if b == nil and c == nil then
        assert(#a == 3, "a matrix needs three rows")
        a, b, c = a[1], a[2], a[3]
    end
    return matrix(vec(a), vec(b), vec(c))
end

local function add(a, b)
    if type(a) == "number" then return vector(a+b[1], a+b[2], a+b[3]) end
    if type(b) == "number" then return vector(a[1]+b, a[2]+b, a[3]+b) end
    return vector(a[1]+b[1], a[2]+b[2], a[3]+b[3])
end

local function subtract(a, b)
    if type(a) == "number" then return vector(a-b[1], a-b[2], a-b[3]) end
    if type(b) == "number" then return vector(a[1]-b, a[2]-b, a[3]-b) end
    return vector(a[1]-b[1], a[2]-b[2], a[3]-b[3])
end

local function multiply(a, b)
    if type(a) == "number" then
        return (kind(b) == "mat" and matrix or vector)(a*b[1], a*b[2], a*b[3])
    end
    if type(b) == "number" then
        return (kind(a) == "mat" and matrix or vector)(a[1]*b, a[2]*b, a[3]*b)
    end
    if kind(a) == "mat" then
        if kind(b) == "mat" then return mat(gia("mm", a, b)) end
        return vec(gia("mv", a, b))
    end
    if kind(b) == "mat" then return vec(gia("vm", a, b)) end
    return vector(a[1]*b[1], a[2]*b[2], a[3]*b[3])
end

local function divide(a, b)
    if type(a) == "number" then return vector(a/b[1], a/b[2], a/b[3]) end
    if type(b) == "number" then return vector(a[1]/b, a[2]/b, a[3]/b) end
    return vector(a[1]/b[1], a[2]/b[2], a[3]/b[3])
end

local function column(a, j)
    return vector(a[1][j], a[2][j], a[3][j])
end

local function transpose(a)
    return matrix(column(a, 1), column(a, 2), column(a, 3))
end

api.vec, api.mat, api.transpose = vec, mat, transpose
api.columns = function(a, b, c) return transpose(mat(a, b, c)) end
api.length = function(a) return gia("length", a) end
api.norm = function(a) return vec(gia("norm", a)) end
api.dot = function(a, b) return gia("dot", a, b) end
api.cross = function(a, b) return vec(gia("cross", a, b)) end
api.col = function(c) return vec(type(c) == "string" and gia("col", c) or c) end
api.lit = function(c, value) return api.col(c) * value end

vector = operator("vec", {
    __index = function(v, name)
        if name == "x" then return v[1] end
        if name == "y" then return v[2] end
        if name == "z" then return v[3] end
        if name == "length" then return api.length(v) end
        if name == "unit" then return api.norm(v) end
        if name == "dot" then return api.dot end
        if name == "cross" then return api.cross end
    end,
    __add = add, __sub = subtract, __mul = multiply, __div = divide,
    __unm = function(v) return vector(-v[1], -v[2], -v[3]) end
})
matrix = operator("mat", {
    __index = function(m, name)
        if name == "T" then return transpose(m) end
        if name == "col" then return column end
    end,
    __add = function(a, b) return matrix(a[1]+b[1], a[2]+b[2], a[3]+b[3]) end,
    __sub = function(a, b) return matrix(a[1]-b[1], a[2]-b[2], a[3]-b[3]) end,
    __mul = multiply,
    __div = function(a, b) return matrix(a[1]/b, a[2]/b, a[3]/b) end,
    __unm = function(a) return matrix(-a[1], -a[2], -a[3]) end
})

--- Read fitted positions or rotations by bone name from the current pose.
function api.joints(id, channel)
    assert(channel == "P" or channel == "R", "choose positions or rotations")
    local convert = channel == "P" and vec or mat
    return operator("joints", {
        __index = function(_, name)
            local value = gia("joint", id, channel, name)
            if value then return convert(value) end
        end,
        __newindex = function() error("change joints through repose", 2) end
    })()
end

--- Locate a mark, prop or part of an actor on a given frame.
function api.spot(name, frame, side)
    local result = gia("spot", name, frame, side or "L")
    return vec(result[1]), mat(result[2]), vec(result[3])
end

--- Locate another prop while directing a moving object.
function api.prop_at(name, frame)
    local result = gia("prop_at", name, frame)
    return vec(result[1]), mat(result[2])
end

api.X, api.Y, api.Z, api.O = vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1), vec(0)
api.identity = function() return mat(api.X, api.Y, api.Z) end
api.rx = function(degrees) return mat(gia("rx", degrees)) end
api.ry = function(degrees) return mat(gia("ry", degrees)) end
api.rz = function(degrees) return mat(gia("rz", degrees)) end
api.align = function(y, reference) return mat(gia("align", y, reference)) end
api.slerp = function(a, b, amount) return mat(gia("slerp", a, b, amount)) end
api.axis_angle = function(axis, radians) return mat(gia("axis_angle", axis, radians)) end
api.between = function(a, b) return mat(gia("between", a, b)) end

local function map(fn, value)
    if type(value) == "number" then return fn(value) end
    if kind(value) == "vec" then return vector(fn(value[1]), fn(value[2]), fn(value[3])) end
    local out = array{}
    for i, v in ipairs(value) do out[i] = fn(v) end
    return out
end
for _, name in ipairs{"sin", "cos", "exp", "sqrt", "abs", "asin", "acos", "rad", "deg"} do
    api[name] = function(value) return map(math[name], value) end
end
api.pi, api.atan2 = math.pi, math.atan

--- Limit a scalar or a vector, using zero to one by default.
function api.clip(value, low, high)
    return map(function(v) return math.min(high or 1, math.max(low or 0, v)) end, value)
end

--- Blend two values or rows, with amount zero for the first and one for the second.
function api.mix(a, b, amount)
    if kind(a) == "table" then
        if #a == 3 then a, b = vec(a), vec(b)
        else
            local out = array{}
            for i, v in ipairs(a) do out[i] = v * (1 - amount) + b[i] * amount end
            return out
        end
    end
    return a * (1 - amount) + b * amount
end

local function frame(f)
    return type(f) == "string" and when(f) or f
end

--- Ease a frame between two times or named anchors.
function api.ease(f, a, b)
    a, b = frame(a or 0), frame(b or 1)
    assert(a ~= b, "the two easing frames must differ")
    local t = math.min(1, math.max(0, (f-a)/(b-a)))
    return t*t*(3-2*t)
end

--- Form a round bump reaching one at the chosen frame.
function api.pulse(f, center, width)
    local d = (f-frame(center))/(width or 9)
    return math.exp(-d*d)
end

--- Unpack the values after the frame column, easing between neighbouring rows.
function api.keys(f, rows)
    assert(#rows > 0, "supply at least one key")
    for i = 2, #rows do
        local a, b = rows[i-1], rows[i]
        if f < frame(b[1]) then
            assert(#a == #b, "key widths differ")
            local u = api.ease(f, a[1], b[1])
            local values = {}
            for j = 2, #a do values[j-1] = api.mix(a[j], b[j], u) end
            return table.unpack(values)
        end
    end
    return table.unpack(rows[#rows], 2)
end

--- Interpolate a position against increasing sample coordinates.
function api.interp(value, x, y, left, right)
    local n = #x
    assert(n > 0 and n == #y, "interpolation columns differ")
    return map(function(v)
        if v < x[1] then return left or y[1] end
        if v > x[n] then return right or y[n] end
        local lo, hi = 1, n + 1
        while lo + 1 < hi do
            local k = (lo + hi) // 2
            if v < x[k] then hi = k else lo = k end
        end
        if lo == n or v == x[lo] then return y[lo] end
        return y[lo] + (v-x[lo]) * ((y[hi]-y[lo])/(x[hi]-x[lo]))
    end, value)
end

--- List numbers from start up to, and excluding, stop.
function api.arange(start, stop, step)
    if stop == nil then start, stop = 0, start end
    step = step or 1
    assert(step ~= 0, "step cannot be zero")
    local values = array{}
    local delta = (start+step) - start
    for i = 0, math.ceil((stop-start)/step)-1 do values[i+1] = start + delta*i end
    return values
end

--- List count evenly spaced values. Pass false to leave out the end.
function api.linspace(start, stop, count, endpoint)
    count = count or 50
    assert(count >= 0 and math.type(count) == "integer", "expected a nonnegative count")
    local out = array{}
    local steps = endpoint == false and count or count-1
    local delta = steps > 0 and (stop-start)/steps or 0
    for i = 0, count-1 do out[i+1] = start + i*delta end
    if count > 1 and endpoint ~= false then out[count] = stop end
    return out
end

--- Smooth an XYZ path without moving its endpoints.
function api.steady(path, width)
    local out = gia("steady", path, width)
    for i, row in ipairs(out) do out[i] = vec(row) end
    return out
end

--- Start a separate NumPy-compatible stream for one effect.
function api.rng(seed)
    local id = gia("rng", seed)
    return {
        id = id,
        random = function(_, size) return gia("random", id, size) end,
        standard_normal = function(_, size) return gia("standard_normal", id, size) end,
        uniform = function(_, low, high, size)
            return gia("uniform", id, low or 0, high or 1, size)
        end,
        normal = function(_, mean, scale, size)
            return gia("normal", id, mean or 0, scale or 1, size)
        end,
        integers = function(_, low, high, size)
            if high == nil then low, high = 0, low end
            return gia("integers", id, low, high, size)
        end,
        choice = function(_, options, size, replace)
            return gia("choice", id, options, size, replace)
        end,
        beta = function(_, a, b, size) return gia("beta", id, a, b, size) end
    }
end

return api
