local d=require("house.drawing")
local range=require("range")
local t=require("target")
local light={cool={.612,.613,.706},warm={.657,.452,.337},sun={-.365,.655,.68},haze={.58,.59,.67,.48},far={3.75,20},sky={.6,.63,.7},street=0,car={1,1,1}}
local b=require("business")
local function hall(m)
    range.build(m)
    b.stand(m)
end
local function maps()
    local q=range.maps()
    q.form=b.form()
    return q
end
local y=require("yard")
local set={sets={range=hall,yard=y.build},maps=maps,light={range=light,yard="day"},paint="range.glsl",car={yard={pos=O,rot=ry(0),controls={},omit={"glass_fixed"}}}}
function set.pose(k,f)
    if f>=1370 then return y.pose(k,f) end
    return b.pose(k,f)
end
function set.details(k,m,p)
    if p.frame>=1370 then
        m:belt(p,k=="G" and 1 or -1,k=="M" and vec(0,.043,.021) or O,ry(0))
    elseif k=="M" then
        local w=p.P["wrist.L"]
        local n=norm(w-p.P["lowerarm01.L"])
        local h=norm(p.P["finger3-1.L"]-w)
        m:tube({w-.024*n,w-.006*n,w+.016*h,w+.043*h},{.029,.033,.032,.026},"ad714d","grain",12,.72,8)
        m:tube({w-.061*n,w-.029*n,w-.007*n,w+.004*h},{.05,.05,.045,.039},"1b192a","rib",14,.56,8)
    end
end
function set.values(f)
    return {discharge=f==1048 and .49 or f==1049 and .21 or f==1050 and .046 or 0,booth=f<1370 and 1 or 0}
end
function set.moving(m,f)
    if f>=1370 then return y.moving(m,f) end
    t.animate(m,f)
    local tick=math.floor((f+4)/30)
    local spin=-6*(tick+5+ease((f+4)%30,25,30))
    m:at({0,2.38,-2.346},rz(spin),function(m)
        m:box({0,.093,0},{.009,.287,.006},"cb4734","metal",1,-1)
        m:ball(O,.018,"b22a25","metal")
    end)
    b.draw(m,f)
end
return set
