local fair=require("fair")
local gallery=require("gallery")
local d=require("house.drawing")
local b=require("bureau")
local h=require("household")
local l=require("listings")
local bird=require("mallard")
local key={cool={.656,.613,.69},warm={.643,.453,.33},sun={-.53,.68,.54},haze={.78,.586,.417,.369},far={2.35,7.14},sky={.86,.77,.68},car={1,1,1},street=0}
local studio={sets={range=gallery.range,stall=gallery.stall,parlor=h.parlor,front=l.outside,drawer=b.case,sea=l.sea,lodge=l.lodge,suite=l.suite},
light={range=gallery.light,stall=gallery.light,parlor=key,drawer=key,sea="day",lodge="inside",suite=key,front="day"},paint="lamplight.glsl",
car={front={pos=O,rot=ry(0),controls={}}}}
function studio.maps()
    local t=h.maps()
    gallery.maps(t)
    t.sale=d.sign("FOR SALE",636,241,"aa2826","fff0c1","ffe7c8"):grain(5)
    return t
end
function studio.values(f)
    local shot=d.shot(f)
    return {flare=f==fair.fire and 1 or f==fair.fire+1 and .53 or f==fair.fire+2 and .16 or 0,booth=shot.set=="stall" and 1 or 0,room=shot.set=="parlor" and 1 or 0,glass=shot.id=="reflection" and 1 or 0}
end
function studio.pose(key,f)
    if key=="M" and d.shot(f).set=="stall" then return fair.actor(f) end
    return d.crew(key,f)
end
function studio.details(key,m,p)
    if key=="R" then
        m:at(p.S+p.C*{.091,-.031,.163},p.C*ry(18),function()
            m:box(O,{.106,.038,.009},"c58237","metal")
            m:hang("badge",.05,.016,{0,0,.006},false,-1)
        end)
    end
end
function studio.moving(m,f)
    local shot=d.shot(f)
    if shot.set=="range" or shot.set=="stall" then gallery.moving(m,f,shot.id)
    elseif shot.id=="wink" then
        b.rotate(m,306)
        bird.close(m,b.perch,b.spin(306),fair.home(f))
    elseif shot.id=="suspect" or shot.id=="spin" or shot.id=="team" then
        m:part("bureau",b.chest)
        b.rotate(m,shot.id=="team" and 306 or f)
    elseif shot.id=="reflection" then b.glass(m)
    elseif shot.set=="drawer" then b.drawer(m,fair.home(f)) end
end
function studio.extra(f)
    local shot=d.shot(f)
    if shot.id=="suspect" or shot.id=="spin" or shot.id=="team" then
        return {d.shadow(b.perch,{.165,.082},.6,b.spin(f))}
    elseif shot.set=="sea" or shot.set=="lodge" or shot.set=="suite" then return {d.shadow(O,{.15,.085},.65)} end
    return array{}
end
return studio
