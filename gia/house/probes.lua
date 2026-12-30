local d = require("house.drawing")
local api, callbacks = {}, {}
local play

local function save(fn)
    assert(type(fn) == "function", "give a measuring function")
    callbacks[#callbacks + 1] = fn
    return #callbacks
end

local function assign(rule, options)
    for key, value in pairs(options or {}) do
        assert(rule[key] == nil, "duplicate rule option " .. key)
        rule[key] = value
    end
    return rule
end

--- Register the film's frame probes and constraints on its own edit and actors.
function api.prepare(board, beats, events)
    local checks = require("checks")
    callbacks = {}
    play = {N=board.frames, B=board, beats=beats, events=events, shots=board.shots, pose=d.pose, row=d.row,
            lens=d.lens, shot=d.shot, onset=function(...) return gia("probe.onset", ...) end}
    local rules = array{}
    local c = {}
    for _, kind in ipairs({"contact","clearance","eyeline"}) do
        c[kind] = function(name, span, test, options)
            rules[#rules+1] = assign({name=name, kind=kind, span=span, ref=save(test)}, options)
        end
    end
    function c.foley(name, frame, onset, options)
        rules[#rules+1] = assign({name=name, kind="foley", frame=frame, ref=save(onset)}, options)
    end
    function c.ownership(name, spans, owner)
        rules[#rules+1] = {name=name, kind="ownership", spans=spans, ref=save(owner)}
    end
    function c.continuity(name, state, options)
        rules[#rules+1] = assign({name=name, kind="continuity", ref=save(state)}, options)
    end
    function c.dialogue(name, compose, options)
        local rule = {name=name, kind="dialogue"}
        if compose then rule.ref = save(compose) end
        for key,value in pairs(options or {}) do
            if key == "check" then rule.check = save(value)
            else assign(rule, {[key]=value}) end
        end
        rules[#rules+1] = rule
    end
    function c.property(name, domain, test, options)
        rules[#rules+1] = assign({name=name, kind="property", ref=save(test), domain=domain}, options)
    end
    if checks.properties then
        for _,rule in ipairs(checks.properties(play)) do
            c.property(rule[1], rule[2], rule[3], rule[4])
        end
    end
    if checks.constraints then
        assert(checks.constraints(play,c) == nil, "constraints registers rules without returning a value")
    end
    return rules
end

function api.test(id, ...)
    return callbacks[id](...)
end

function api.points(id, frame)
    return array{callbacks[id](frame)}
end

function api.frames()
    return require("checks").frames(play)
end

function api.solid(frame)
    return require("checks").allow_solid(play,frame)
end

function api.picture(frame, width, height)
    return require("checks").check_frame(play, frame,
        {width=width, height=height, mode="RGB", size={width,height}, pixel=function(x,y) return gia("probe.pixel",x,y) end})
end

return api
