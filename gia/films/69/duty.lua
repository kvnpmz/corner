local d=require("house.drawing")
local a={}
--- The fingers finish just off the temple. The elbow travels out as the hand comes back.
function a.signal(p,salute)
    local B=p.C
    local halt=d.spec(p.H+B*vec(-.218,-.095,.414),B*vec(-.7,-1,-.3),B*vec(-.045,1,.05),B*vec(-.17,-.1,1),"flat")
    local tip=p.H+p.R.head*vec(-.088,.046,.075)
    local honor=d.touching("R",tip,B*vec(-1,-.13,.06),B*vec(.88,.32,-.25),B*vec(.27,-1,.03),"slab","middle")
    local rotate=d.blend(halt,{salute,honor})
    rotate.wrist=rotate.wrist+B*vec(-.074,.054,.016)*sin(pi*salute)
    return rotate
end
function a.phone(f)
    local up=ease(f,when("line.tape.start-10"),when("line.tape.end-8"))-ease(f,when("line.lead.end"),when("line.job.start+14"))
    return vec(.812-.026*up,1.194+.266*up,.313+.071*up),ry(-83-38*(1-up))*rx(-14)*rz(-6+7*up)
end
function a.case(m)
    m:box(O,{.087,.176,.012},"ce8751","metal")
    m:box({0,0,.006},{.085,.173,.003},"141625","metal")
    m:hang("feed",.083,.153,{0,.002,.00765},false,-1)
    m:box({0,.078,-.009},{.074,.015,.006},"212632","metal")
    for _,x in ipairs{-.024,-.007} do m:tube({{x,.078,-.011},{x,.078,-.014}},.007,"17131d","grain",10) end
end
function a.pose(k,f)
    local p=d.crew(k,f)
    if k=="M" then
        local tape=d.shot(f).set=="archive"
        local stop=ease(f,when("line.hand.start+10"),when("line.hand.end-6"))-ease(f,when("line.other.start+14"),when("line.leave.start+3"))
        local honor=ease(f,when("line.lotion.end-4"),when("line.lotion.end+12"))
        local show=tape and 1 or math.max(stop,honor)
        if show>0 then
            local q=tape and ease(f,when("moment.salute-11"),when("moment.salute")) or honor
            local elbow=a.signal(p,q)
            return d.repose(p,{R=d.blend(d.hang(p,-1),{show,elbow})},nil,tape and 0 or nil)
        end
    elseif k=="G" then
        local o,r=a.phone(f)
        local forward=r*vec(.52,.84,.12)
        local arm=d.spec(o+r*vec(-.032,-.112,-.062),vec(-.66,-1,-.25),forward,r*Z,"slab")
        return d.repose(p,{R=arm})
    end
    return p
end
return a
