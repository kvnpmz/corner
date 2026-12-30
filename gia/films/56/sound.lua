local a = require("house.audio")
local b = require("blocking")
local T = 2 * math.pi
local door = {third=true, hang=true, visitor=true, busy=true, man=true, paris=true, rome=true, home=true}
local soft = {fern=true, terms=true, safe=true, under=true}
local quiet = {lisbon=true, there=true, gun=true, twice=true, where=true, room=true}
local mix = {gain=.5}

local function phone(x)
    local y = a.filt(x, 408, 3650)
    return a.norm(y + .57*a.filt(y, 1440, 3270), -15)
end

--- Keep the call narrow until Marv speaks through the door.
function mix.process(e, x)
    local y = a.speech(x)
    if e.speaker == "M" then
        if door[e.id] then
            y = a.shelf(y, 4500, .76)
        else
            y = phone(y)
            if e.id == "water" then
                y = y * a.interp(a.time(y), {.833,.848,.877}, {1,.21,.035})
            end
        end
    elseif not soft[e.id] then
        y = .87*y + .76*a.filt(y, 2350, 7400)
    end
    local limit = 4.85 * a.std(y)
    local peak = a.peak(a.abs(y), 497)
    return y * a.gaussian(a.minimum(1, limit / a.maximum(peak,.00001)), 63)
end

function mix.levels(e)
    return {db=quiet[e.id] and -18.3 or -17.5, pan=e.speaker == "M" and .075 or -.055, fade=.0018}
end

--- Let the correction answer itself on the phone before Gus reacts.
function mix.reflection(s, e, x)
    if door[e.id] then
        if e.id == "third" then
            local delay = .26
            local t = delay + a.time(x)
            local call = a.norm(phone(x), -31.5) * a.interp(t, {.33,.48,1.025,1.215}, {.8,.32,.32,1})
            s.add("atmosphere", call, {line="third", offset=12480, pan=-.29, db=a.db(call), fade=.004})
        end
        return
    end
    local wall = a.filt(x, 155, 2810)
    for _, tap in ipairs({{1033,.36,-36},{1931,-.26,-40},{3200,.16,-45}}) do
        s.add("atmosphere", wall, {line=e.id, offset=tap[1], pan=tap[2], db=tap[3]-5, fade=.004})
    end
end

--- Follow the shoe across the floorboards and the watering can to the car.
function mix.design(s)
    local random = rng(5686)
    local function place(tone, frame, level, pan, fade)
        s.add("foley", tone, {frame=frame, db=level, pan=pan or 0, fade=fade or .002})
    end
    local function wood(f, duration, hz, db)
        local t = a.clock(duration)
        local slip = 1 + .057*a.sin(t*138) + .022*a.sin(t*469)
        local p = T * a.cumsum(hz*(1 + .34*a.sin(7*t) + .24*t)*slip) / a.rate
        local texture = a.air(random,#t,380,1720)
        local y = a.sin(p) + .48*a.sin(2.02*p) + .28*a.cos(3.287*p) + .23*texture
        y = y * (a.sin(t/duration*math.pi)^.78 * (.77 + .23*a.cos(117*t)))
        place(y, f, db, -.04)
    end
    local function tin(f, db, hz)
        local t = a.clock(.285)
        local x = 0
        for _, partial in ipairs({{1,1,44},{.46,2.47,14},{.19,4.06,16},{.24,6.93,35}}) do
            local r, m, slope = table.unpack(partial)
            x = x + r*a.sin(T*hz*m*t) * a.exp(-slope*t)
        end
        place(x + .53*a.air(random,#t,687,3301) * a.exp(-143*t), f, db, .17, .0011)
    end
    local function slosh(f, duration, db, pour)
        local t = a.clock(duration)
        local y = .61*a.air(random,#t,370,2250) + .26*a.air(random,#t,3400,7770)
        for i = 1, pour and 72 or 13 do
            local start = random:uniform(0,duration)
            local dt = a.maximum(0,t-start)
            local freq = random:uniform(650,2400)
            y = y + 1.5*a.sin(T*(freq*dt + 3227*dt^2)) * a.exp(-86*dt)
        end
        place(y * a.sin(math.pi*t/duration)^1.37, f, db, .16)
    end

    s.fx("room", {db=-48})
    s.fx("traffic", {db=-52, seconds=57.5})
    s.radio("neon_drive.wav", {at=0, ["until"]="moment.off", db=-33.2, under=.82, heard="muffled", fade=.008, pan=.21})
    s.radio("neon_drive.wav", {at="moment.on", db=-28.4, heard="muffled", under=1, pan=.08,
        ["then"]={{1676,"near",-25.7,5},{1730,"full",-24.4,10}}})
    s.fx("latch", {at=0, db=-33})
    wood(1,.53,213,-39)
    local firm = {[16]=true, [353]=true, [854]=true, [1578]=true}
    for _, f in ipairs({16,39,59,326,353,374,393,833,854,881,898,1578,1594,1610}) do
        place(a.shoe(random,"G"), f, firm[f] and -32 or -40)
    end
    for _, f in ipairs({36,1486}) do
        local t = a.clock(.239)
        place(a.air(random,#t,1230,4910) * a.sin(t/.239*math.pi)^1.4, f, f < 100 and -37 or -32, 0, .009)
    end
    for _, drop in ipairs({{16,-37},{208,-36},{349,-41},{520,-39},{628,-34},{842,-36},{1572,-31}}) do
        slosh(drop[1], .38, drop[2])
    end
    s.fx("click", {at=b.OFF, db=-28, pan=.2})
    s.fx("click", {at=665, db=-35})
    for _, f in ipairs({677,694,1268,1647,1680}) do s.fx("cloth", {at=f, db=-38, seconds=.416}) end
    for _, f in ipairs({704,1283}) do s.fx("latch", {at=f, db=-33, seconds=.18}) end
    wood(b.HEEL+1,.537,316,-25.8)
    local notes = {513,491}
    for i, f in ipairs(b.TAPS) do
        s.fx("knock", {at=f, db=-29, pan=.17})
        tin(f,-31,notes[i])
    end
    s.fx("paper", {at=1503, seconds=.53, db=-32})
    tin(1522,-35,653)
    s.fx("door", {at=1536, db=-32, seconds=.28})
    s.fx("latch", {at="moment.lock", db=-26, pan=.2})
    slosh(1611,.683,-26,true)
    tin(1643,-30,374)
    s.fx("cloth", {at=1655, db=-32, seconds=.48})
    s.fx("cloth", {at=1677, db=-30, seconds=.48})
    s.fx("latch", {at="moment.belt", db=-24, seconds=.15})
    s.fx("click", {at=1695, db=-29})
    s.fx("paper", {at=1709, db=-34, seconds=.228})
    s.engine({at=1728, key=1718, leave=1737, db=-26.8})
    s.multiply("foley", .80)
end
return mix
