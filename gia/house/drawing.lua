--- Place people, props, painted surfaces, signs and shadows on the stage.
local d = {}
local mesh = {}

--- Draw a group in a local coordinate system.
function mesh:at(pos, rot, draw)
    if type(rot) == "function" then draw, rot = rot, nil end
    gia("mesh", "push", pos, rot)
    local ok, value = pcall(draw, self)
    gia("mesh", "pop")
    if not ok then error(value, 0) end
    return value
end

--- Build a rigid prop once, then place the same vertices on each frame.
function mesh:part(name, draw)
    if gia("mesh", "insert", name) then return end
    local ok, message = pcall(draw, self)
    gia("mesh", "store", name, ok)
    if not ok then error(message, 0) end
end

for _, name in ipairs{"box", "ball", "tube", "quad", "lathe", "rings", "hang", "pistol", "coupe", "ticket", "wipers", "vehicle", "band", "hoops"} do
    mesh[name] = function(_, ...) return gia("mesh", name, ...) end
end

--- Schedule muzzle flashes on the ordinary prop at frame numbers or named anchors.
function d.pistol(shots, flash)
    if shots == nil then shots = {} end
    if type(shots) ~= "table" then shots = {shots} end
    return function(m, frame)
        local times = array{}
        for i, shot in ipairs(shots) do times[i] = type(shot) == "string" and when(shot) or shot end
        gia("mesh", "show", frame, times, flash or 1)
    end
end

function d.muzzle(frame)
    local result = gia("pose", "muzzle", frame)
    return vec(result[1]), mat(result[2])
end

--- Follow a path from the current location and the two footfalls of each stride.
function mesh:walker(i, f, at, angle, still, period, sideways)
    period = period or 32
    if type(sideways) == "function" then
        local samples = {sideways(f)}
        if not still then
            local phase = f/period+.381*i
            for _,u in ipairs{phase+.5,phase} do
                local mid = f+period*(.25-(u-math.floor(u)))
                samples[#samples+1] = sideways(mid)
                samples[#samples+1] = sideways(mid+period)
            end
        end
        sideways = samples
    end
    gia("mesh", "walker", i, f, at, angle, still, period, sideways)
end

--- Draw a single hand or both hands using the actor's fitted skin.
function mesh:hands(key, p, side)
    gia("mesh", "hands", key, p.id, side)
end

--- Fit the small earpiece without adding a coil.
function mesh:earpiece(p)
    gia("mesh", "earpiece", p.id)
end

--- Lay the seat belt over a dressed coat.
function mesh:belt(p, side, pos, rot)
    gia("mesh", "belt", p.id, side, pos, rot)
end

local function page(id)
    local sheet = {}
    for _, name in ipairs{"rectangle", "rounded_rectangle", "ellipse", "line", "polygon", "arc", "fit", "text", "measure", "status", "grain", "image", "paste"} do
        sheet[name] = function(_, ...) return gia("page", name, id, ...) end
    end
    function sheet:noise(stream, amount, clip)
        return gia("page", "noise", id, stream.id, amount, clip)
    end
    return sheet
end

--- Start a sign or a phone screen in pixel coordinates.
function d.page(width, height, paper)
    return page(gia("page", "new", width, height, paper))
end

function d.sign(words, width, height, paper, color, border, serif)
    return page(gia("page", "sign", words, width, height, paper, color, border, serif))
end

local function fields(p)
    local values = {}
    for key, value in pairs(p) do
        if key ~= "P" and key ~= "R" then values[key] = value end
    end
    return values
end

--- Photograph a posed actor for a sign, cover or screen.
function d.portrait(key, p, eye, aim, fov, clear, size)
    local suit = gia("portrait", "start", key, fields(p))
    if type(suit) == "table" then d.guest_draw(suit.module, suit.adapter, p)
    elseif suit then require("set").dress(key, mesh, p) end
    return gia("portrait", "finish", eye, aim, fov, clear, size)
end

local function fitted(p)
    p.P, p.R = joints(p.id, "P"), joints(p.id, "R")
    p.S, p.C, p.H = vec(p.S), mat(p.C), vec(p.H)
    p.origin, p.seat = vec(p.origin), mat(p.seat)
    return p
end

local function arm(a)
    a.wrist, a.guide = vec(a.wrist), vec(a.guide)
    a.fwd, a.palm, a.thumb = vec(a.fwd), vec(a.palm), vec(a.thumb)
    for j, curl in ipairs(a.curl) do a.curl[j] = vec(curl) end
    return a
end

--- Start from the scheduled channel values, before the crew adds hand and foot contacts.
function d.body(key, frame)
    return fitted(gia("pose", "body", key, frame))
end

--- Start from a set of channel overrides for an insert.
function d.perform(channels, frame)
    return fitted(gia("pose", "perform", channels, frame or 0))
end

--- Sit a passenger or driver in the coupe with the chosen expression.
function d.ride(frame, driver, controls, pos, rot, channels)
    return fitted(gia("pose", "ride", frame, driver, controls, pos, rot, channels))
end

function d.in_car(p, driver, controls, pos, rot)
    local moved = fitted(gia("pose", "in_car", p.id, driver, controls, pos, rot))
    for key, value in pairs(moved) do p[key] = value end
    return p
end

--- Give an arm a wrist target, an elbow guide and a hand shape.
function d.spec(wrist, guide, fwd, palm, shape)
    return arm(gia("pose", "spec", wrist, guide, fwd, palm, shape))
end

function d.touching(side, target, guide, fwd, palm, shape, point)
    return arm(gia("pose", "touching", side, target, guide, fwd, palm, shape, point))
end

function d.blend(first, ...)
    return arm(gia("pose", "blend", first, ...))
end

for _, name in ipairs{"hang", "thigh", "settled"} do
    d[name] = function(p, ...) return arm(gia("pose", name, p.id, ...)) end
end

--- Solve only the arms, feet and jaw given here.
function d.repose(p, arms, ankles, jaw)
    gia("pose", "repose", p.id, arms, ankles, jaw)
    if jaw ~= nil then p.talk = jaw end
    return p
end

function d.grip(p, side, fingers)
    return vec(gia("pose", "grip", p.id, side, fingers))
end

function d.drawn(p, side, point)
    return vec(gia("pose", "drawn", p.id, side, point))
end

function d.reach_of(side, shape, point)
    return vec(gia("pose", "reach_of", side, shape, point))
end

function d.hand_axes(p, side)
    local axes = gia("pose", "hand_axes", p.id, side)
    return vec(axes[1]), vec(axes[2])
end

function d.shot(frame)
    return gia("pose", "shot", frame)
end

function d.row(key, frame)
    return gia("pose", "row", key, frame)
end

function d.shadow(at, radii, strength, turn)
    return gia("pose", "shadow", at, radii, strength, turn)
end

--- Start with the feet, hand cues and furniture contacts solved by the crew.
function d.crew(key, frame)
    return fitted(gia("pose.crew", key, frame))
end

--- Check the same pose that will be drawn for this actor.
function d.pose(key, frame)
    if gia("pose.custom") then return require("set").pose(key, frame) end
    return d.crew(key, frame)
end

function d.prepare(key, frame)
    return fields(d.pose(key, frame))
end

function d.guest_pose(module, row, frame)
    return fields(require(module).pose(row, frame))
end

function d.guest_draw(module, actor, p)
    local guest = require(module)
    if not p.P then p = fitted(p) end
    guest.build(mesh, actor, p)
    guest.dress(mesh, actor, p)
end

function d.call_pose(module, hook, key, frame, p)
    return require(module)[hook](key, frame, fitted(p))
end

function d.details(key, p)
    require("set").details(key, mesh, fitted(p))
end

function d.dress(key, p)
    require("set").dress(key, mesh, fitted(p))
end

function d.prop(name, frame)
    local props = require("set").props
    if props[name] then return props[name](mesh, frame) end
    for _,pair in ipairs(props) do
        if pair[1] == name then return pair[2](mesh, frame) end
    end
    error("no painter for " .. name)
end

function d.moving(frame)
    local scene = require("set")
    local move = scene.moving or scene.move
    if move then move(mesh, frame) end
end

function d.build(name)
    local sets = require("set").sets
    local build = type(sets) == "function" and sets or sets and sets[name]
    assert(build, "no builder for set '" .. name .. "'")
    build(mesh)
end

function d.settings()
    local scene = require("set")
    local light = scene.light
    if type(light) == "table" and not light.cool then
        for key in pairs(light) do
            assert(type(scene.sets) == "table" and scene.sets[key], "a light has no set for " .. key)
        end
    end
    local painters, props = array{}, scene.props or {}
    if #props == 0 then
        for name, paint in pairs(props) do
            assert(type(name) == "string" and type(paint) == "function", "a prop needs a name and a painter")
            painters[#painters+1] = name
        end
        table.sort(painters)
    else
        local seen = {}
        for key in pairs(props) do
            assert(math.type(key) == "integer" and key >= 1 and key <= #props, "supply a list of painters")
        end
        for j=1,#props do
            local name, paint = table.unpack(props[j])
            assert(type(name) == "string" and not seen[name] and type(paint) == "function", "give each painter a distinct prop")
            painters[j], seen[name] = name, true
        end
    end
    return {painters=painters, street=scene.street or false, paint=scene.paint, shadows=scene.shadows ~= false, car=not not scene.car,
        props_first=not not scene.props_first, plain=scene.plain ~= false,
        moving=not not (scene.moving or scene.move), single=type(scene.sets) == "function"}
end

function d.light(name)
    local light = require("set").light
    if type(light) == "table" and not light.cool then return light[name] or "day" end
    return light or "day"
end

function d.car(frame)
    local scene = require("set")
    local car = scene.car
    if type(car) == "function" then return car(frame) end
    if type(car) == "table" and type(scene.sets) == "table" and next(car) then
        for key in pairs(car) do if not scene.sets[key] then return car end end
        return car[d.shot(frame).set]
    end
    return car
end

--- Keep an actor's geometry up to this point for checks.crossings.
function mesh:snapshot(name)
    gia("check.geometry", "snapshot", name)
end

--- Assemble a temporary contact shape with the usual drawing operations.
function d.shape(draw)
    gia("check.geometry", "start")
    local ok, reason = pcall(draw, mesh)
    local handle = gia("check.geometry", "finish", ok)
    if not ok then error(reason, 0) end
    return handle
end

function d.prop_shape(name, frame)
    return d.shape(function(m)
        if not gia("check.geometry", "shown", name, frame) then return end
        local pos, rot = prop_at(name, frame)
        m:at(pos, rot, function() d.prop(name, frame) end)
    end)
end

function d.hand_shapes(key)
    return gia("check.geometry", "hands", key)
end

function d.crossings(frame, people, order)
    for _, key in ipairs(order) do
        local person = people[key]
        person.pose = fitted(person.pose)
    end
    local pairs = require("checks").crossings(frame, people, order)
    if pairs == nil or next(pairs) == nil then return array{} end
    return pairs
end

function d.lens(frame)
    local row = gia("check.lens", frame)
    return vec(row[1]), vec(row[2]), row[3]
end

function d.tests()
    local names = array{}
    for name, hook in pairs(require("checks")) do
        if name == "check" or string.match(name,"^test_") then
            assert(type(hook) == "function", name .. " must be a function")
            names[#names+1] = name
        end
    end
    table.sort(names)
    return names
end

--- Count walkers through the actual lens after drawing the scenery that may hide them.
local function crowd(frame, draw, pixels)
    gia("check.crowd", "start")
    local ok, reason = pcall(draw,mesh,frame)
    local count = gia("check.crowd", "end", ok, frame, pixels)
    if not ok then error(reason,0) end
    return count
end

function d.story(name, board, beats, events, ...)
    local play = {N=board.frames, B=board, beats=beats, events=events, shots=board.shots,
                  pose=d.pose, row=d.row, lens=d.lens, shot=d.shot, crowd=crowd}
    return require("checks")[name](play, ...)
end

return d
