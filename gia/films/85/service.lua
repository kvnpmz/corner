local d=require("house.drawing")
local patron=require("patron")
local b={}
local cream,teal,gold,dark,lip="fff3d0","237474","e5b451","211d29","ba242e"

--- The two barbers support the same cup on opposite sides across the time cut.
function b.cup(k,f)
    if k=="G" then
        local a=ease(f,"line.car.start+11","line.car.start+46")
        return vec(.332+.018*a,1.405-.046*a,.342-.025*a)
    end
    local a=ease(f,"line.cup.start+3","line.choke.start+21")
    local c=ease(f,"moment.spit+7","moment.spit+22")
    return vec(-.265+.261*a-.112*c,1.242-.14*a+.031*sin(pi*a)-.024*c,.988-.236*a+.13*c)
end
function b.hand(k,f)
    if k=="G" then
        local palm=b.cup(k,f)+vec(.027,-.076,-.006)
        return d.touching("L",palm,vec(.85,-.68,.38),vec(-.93,.045,.35),vec(0,1,0),"flat","palm")
    end
    local u=ease(f,"line.cup.start+9","line.choke.start+18")
    local palm=b.cup(k,f)+vec(-.009-.018*u,-.076,-.025+.019*u)
    return d.touching("L",palm,vec(-.65,-1,-.33),vec(.32+.61*u,.045,.95-.6*u),vec(0,1,0),"flat","palm")
end

--- Folded rim and barber stripes make the paper cup traceable through the exchange.
function b.paper(m)
    m:lathe({0,0,0},{{-.061,0},{-.061,.039},{.055,.054},{.056,.051},{-.054,.035},{-.054,0}},cream,"grain",24,.6,2)
    m:lathe({0,0,0},{{.053,.053},{.055,.056},{.059,.056},{.061,.054},{.059,.051},{.053,.051}},cream,"grain",24,.55,2)
    for _,r in ipairs{{.022,.050,lip},{.001,.0475,teal},{-.036,.0428,lip}} do
        m:lathe({0,r[1],0},{{-.006,r[2]-.0006},{.006,r[2]+.0013}},r[3],"grain",24,.62,2)
    end
end

function b.flight(f,p)
    local u=clip((f-when("moment.spit"))/7)
    local mouth=p.H+p.R.head*vec(0,-.083,.132)
    local endpos=b.cup("M",f)+vec(0,-.04,0)
    local t=mix(mouth,endpos,1-(1-u)^3)
    return vec(t.x,mix(mouth.y,endpos.y,u*u),t.z)
end

local function dryer(m)
    m:lathe({0,0,0},{{-.084,0},{-.082,.017},{.034,.022},{.078,.031},{.09,0}},teal,"grain",10,.4,4)
    m:tube({{0,-.079,0},{.011,-.178,.01},{.102,-.311,.044},{.126,-.71,.047}},.006,dark,"grain",6)
    m:at({0,.12,0},rz(90),function(m)
        m:lathe({0,0,0},{{-.1,.044},{-.077,.069},{-.037,.078},{.037,.066},{.11,.039},{.125,.04}},teal,"grain",16,.55,4)
        m:lathe({0,0,0},{{-.105,0},{-.101,.051},{-.084,.069},{-.076,.07}},gold,"grain",16,.46,4)
        for i=0,3 do m:lathe({0,0,0},{{-.073+i*.008,.071+.001*i},{-.07+i*.008,.071+.001*i}},dark,"grain",16,.45,4) end
        m:lathe({0,0,0},{{.11,.043},{.133,.045},{.15,.032},{.186,.036},{.187,0}},dark,"grain",14,.46,4)
    end)
end

local function mirror(m)
    m:tube({{0,-.098,0},{0,.19,0}},.019,"512c22","elm",9,.4)
    m:tube({{0,.062,0},{0,.097,0}},.023,gold,"grain",12,.5,4)
    m:at({0,.233,0},rx(90),function(m)
        m:lathe({0,0,0},{{-.018,0},{-.013,.149},{0,.159},{.015,.152},{.016,.131}},gold,"grain",32,.46,4)
        m:lathe({0,0,0},{{.012,.138},{.016,.131},{.016,0}},"91b8b6","grain",32,.56,4)
        m:lathe({0,0,0},{{.012,.143},{.021,.145},{.021,.139},{.018,.137}},cream,"grain",32,.5,4)
    end)
end

local function watch(m,p)
    m:at(p.P["wrist.L"],p.R["wrist.L"],function(m)
        m:ball({0,0,0},{.042,.041,.041},"693b25","elm",12)
    end)
    m:at(p.P["wrist.L"],rx(50),function(m)
        m:ball({0,.026,.023},{.038,.014,.038},gold,"grain",16,.5,4)
        m:ball({0,.037,.023},{.034,.009,.034},cream,"grain",16,.5,4)
        m:tube({{-.016,.046,.023},{0,.046,.023},{.004,.046,-.010}},.002,dark,"grain",5)
    end)
end

--- The barber fires from below at the catch in a solid pier, to the right of the blind.
b.target=vec(.705,2.268,-.586)
b.grip=vec(-.163,.055,.030)
function b.aim(f)
    local u=ease(f,"shot.decision.start-3","moment.bang-6")
    local kick=f<=when("moment.bang") and 0 or pulse(f,"moment.bang+2",1.6)
    local w=vec(-.485,1.152+.51*u+.041*kick,.118-.077*u)
    local v=b.target-w
    local yaw=math.deg(math.atan(-v.z,v.x)-math.asin(.03/math.sqrt(v.z*v.z+v.x*v.x)))
    local base=ry(yaw)
    local pitch=math.deg(math.asin(v.y/length(v))-math.asin(.0647/length(v)))
    return w,base*rz(pitch-30*(1-u)+11*kick)
end

function b.pose(k,f)
    local p=d.crew(k,f)
    if k=="M" then
        if f<49 then
            local a=d.spec({-.223,1.424,.533},{1,-.84,.33},{-.91,.12,.36},{.05,-1,.3},"loose")
            return d.repose(p,{L=d.blend(a,{ease(f,19,47),d.hang(p,1),vec(.13,.05,.11)})})
        elseif f>=when("shot.courtesy.start") and f<when("shot.tip.start") then
            return d.repose(p,{L=b.hand(k,f)})
        elseif f>=when("shot.decision.start") and f<when("shot.shut.start") then
            local w,r=b.aim(f)
            return d.repose(p,{R=d.spec(w,p.C*vec(-.81,-1,.07),r*vec(1,0,0),r*vec(0,0,-1),"trigger")})
        elseif f>=when("shot.perk.start") then
            local function rests(s)
                return d.spec({s*.302,.76,.627},{s*.6,-1,-.25},{-.08*s,-.11,1},{-.21*s,-1,-.1},"loose")
            end
            return d.repose(p,{L=rests(1),R=rests(-1)})
        end
    elseif k=="G" then
        if f>=when("shot.washed.start") and f<when("shot.towels.start") then
            local a=ease(f,"line.wash.start+20","line.wash.start+74")
            return d.repose(p,{L=d.spec({.505-.164*a,1.14+.18*a+.148*ease(f,"line.wash.end-9","moment.puff+5"),.342},{1,-.8,.25},{-.82,.015,.68},{-.83,0,-1},"hold")})
        elseif f>=when("shot.inspection.start") and f<when("shot.riddle.start") then
            local a=ease(f,"line.back.start+7","line.back.start+76")
            return d.repose(p,{R=d.spec({.329-.115*a,1.04+.256*a,.335-.161*a},{-.3,-1,-.26},{-.63,.14,.78},{-.9,0,-.69},"hold")})
        elseif f>=when("shot.taxi.start") and f<when("shot.decision.start") then
            return d.repose(p,{L=b.hand(k,f)})
        end
    end
    return p
end
function b.details(k,m,p)
    local f=p.frame
    local id=d.shot(f).id
    if k=="M" then
        if id=="breaktime" then watch(m,p)
        elseif id=="courtesy" or id=="safety" or id=="catch" then
            m:at(b.cup(k,f),b.paper)
        elseif id=="decision" or id=="latch" then
            local _,r=b.aim(f)
            m:at(p.P["wrist.R"]-r*b.grip,r,function(m) d.pistol("moment.bang",.86)(m,f) end)
        elseif id=="perk" then
            m:at(p.S,p.C,function(m)
                m:tube({{-.194,-.107,.162},{-.195,.024,.098},{-.141,.062,.02},{0,.041,-.054},{.142,.058,.03},{.188,.017,.103},{.184,-.098,.166}},.049,"fff5d8","cloth",12,.57,2)
                for _,s in ipairs{-1,1} do
                    m:tube({{.19*s,-.063,.15},{.188*s,-.183,.198},{.168*s,-.265,.213}},{.055,.061,.055},"fff5d8","cloth",12,.57,2)
                    m:tube({{.177*s,-.226,.205},{.173*s,-.236,.208}},.058,teal,"cloth",12,.5,2)
                end
            end)
        end
    elseif k=="G" then
        if id=="washed" or id=="dryer" then
            m:at(d.grip(p,"L")+vec(.01,0,.01),rz(-49+56*ease(f,"line.wash.start+20","line.wash.start+74")+3*pulse(f,"moment.puff",4)),dryer)
        elseif id=="inspection" then
            m:at(d.grip(p,"R"),ry(-22)*rz(14*ease(f,"line.back.start+4","line.back.start+74")),mirror)
        elseif id=="taxi" then m:at(b.cup(k,f),b.paper) end
    elseif k=="T" and (id=="catch" or id=="safety") and f>=when("moment.spit") then
        patron.wad(m,b.flight(f,p),rx(18*(f-when("moment.spit"))),1)
    end
end
return b
