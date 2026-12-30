local d = require("house.drawing")
local blocking = require("blocking")
local checks = {
    cast = {R={adapter="women",seed=4705}},
    hidden = {
        entries="The list fills the frame as Gus reads the number.",
        fifty="A waist-level insert of Marv pocketing the bill.",
        trayback="Hands only. The receptionist finishes her goodbye off camera.",
        national="Marv's view across the street. The two men are behind the camera."
    },
    principal = {regular="R"},
    match = {17,46,53,70,279,322,438,577,602,634,961,1151,1347,1471,1548,1574}
}

local function projection(play,f)
    local eye,aim,angle = play.lens(f)
    local z = norm(eye-aim)
    local x = norm(cross(Y,z))
    local y = cross(z,x)
    local s = math.tan(math.rad(angle/2))
    return function(at)
        local v = at-eye
        return dot(v,x)/(s*9/16),dot(v,y)/s,-dot(v,z)
    end
end

local function panel(play,f,x,z,w)
    local project = projection(play,f)
    local left,right = 1,-1
    for _,dx in ipairs{-w/2,w/2} do
        for _,dy in ipairs{-.311,.311} do
            local u,v,depth = project(vec(x+dx,2.588+dy,z))
            assert(depth>0 and math.abs(u)<depth and math.abs(v)<depth,"show the whole bank name at "..f)
            left,right = math.min(left,u/depth),math.max(right,u/depth)
        end
    end
    assert(right-left>1.24,"spread the name across most of the picture at "..f)
end

local function concealed(play,f)
    local project = projection(play,f)
    local sides = {true,true,true,true,true}
    for _,x in ipairs{-.81,1.53} do
        for _,y in ipairs{2.394,2.787} do
            local u,v,w = project(vec(x,y,-.373))
            for i,distance in ipairs{w+u,w-u,w+v,w-v,w} do
                if distance>0 then sides[i] = false end
            end
        end
    end
    for _,outside in ipairs(sides) do if outside then return true end end
    return false
end

--- Read both names inside the phone frame, in order, then hold Marv's smile through the last word.
function checks.check(play)
    local names,lines = {},{}
    for _,s in ipairs(play.shots) do names[s.id] = s end
    for _,e in ipairs(play.events) do lines[e.id] = e end
    local reveal,done = names.ourbank.start,lines.you["end"]
    assert(reveal==lines.truth["end"] and reveal<450,"cut to the sign on the first frame after bank")
    assert(lines.two.start-names.recoil.start>=24,"give the shock room before the question")
    assert(names.last.start<done and done<names.exit.start,"stay on Marv through you")
    panel(play,names.national.start,4.1,12.313,4.08)
    panel(play,reveal,.36,-.373,2.43)
    for f=0,reveal-1 do
        if play.shot(f).id~="national" then assert(concealed(play,f),"keep every letter out of the setup at "..f) end
    end
    for f=46,73 do
        local _,r = blocking.prop("pistol",f)
        assert(r[2][1]<=1e-5,"muzzle must remain level or point down at "..f)
        if f==73 then assert(r[2][1]<-.999,"muzzle down in the holster") end
    end
    for f=done-12,done-1 do assert(play.row("M",f).smile>.9,"hold the smile at "..f) end
    assert(play.row("M",done+11).smile<-.75,"drop the smile after the last word")
end

function checks.check_stems(events,s)
    local hit = when("shot.exit.start")+13
    local song = s.stem("music")
    local function peak(clip) return s.max(s.abs(clip)) end
    assert(peak(s.slice(song,0,48000))>.001 and peak(s.slice(song,(hit+3)*1600))>.01,"check both songs")
    assert(peak(s.slice(song,(hit-4)*1600,(hit+3)*1600))==0,"leave the slam between records")
    assert(peak(s.slice(s.stem("foley"),hit*1600,(hit+4)*1600))>.08,"land the impact on the frame the door shuts")
end

--- Test the two props directly and run a narrow line from the muzzle during the transfer.
function checks.crossings(f,people,order)
    if f>73 then return end
    local pairs = {{"slide",d.prop_shape("pistol",f),"tray",d.prop_shape("tray",f)}}
    local at,r = prop_at("pistol",f)
    local start = at+r*d.muzzle()
    local ray = d.shape(function(m)
        m:tube({start,start+4*(r*X)},.003,"ffffff","grain",6)
    end)
    for _,key in ipairs(order) do
        local person = people[key]
        local shape = key=="M" and assert(person.shapes.wearer) or person.mesh
        pairs[#pairs+1] = {"muzzle direction",ray,key,shape}
    end
    return pairs
end

return checks
