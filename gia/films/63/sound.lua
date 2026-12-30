local a=require("house.audio")
local mix={gain=0}

--- Keep the attacks of the short answers clear, with a gentler tail on the last T of what.
function mix.process(e,x)
    local dry=a.speech(x)
    if e.id=="goon" or e.id=="answer" or e.id=="sounds" or e.id=="blyat" then
        return a.shelf(dry,1850,1.27)+.24*a.filt(dry,1550,3700)
    end
    if e.id=="about" then return dry*a.interp(a.time(dry),{.68,.785,.845},{1,.84,.12}) end
    return dry
end
local tau=math.pi*2
local pan={M=-.060,G=.062,K=.02,R=.04,I=.095}

function mix.levels(e)
    local level=({tomorrow=-16.8,goon=-16.5,answer=-16.5,spy=-16.9,hobbies=-17.1,ten=-17,yes=-18.2,blyat=-17.2,sounds=-16.8,rhyme=-17.1})[e.id]
    return {db=level or -17.35,pan=pan[e.speaker],fade=.0018}
end

--- A short return from the glass wall opposite Marv.
function mix.reflection(s,e,x)
    local wall=s.filt(x,180,3300)
    s.add("atmosphere",wall,{line=e.id,offset=1200,pan=.2,db=-39,fade=.004})
    s.add("atmosphere",wall,{line=e.id,offset=2430,pan=-.25,db=-45,fade=.006})
end

function mix.design(s)
    local r=rng(63076)
    local function put(x,f,db,p,fade)
        s.add("foley",x,{frame=f,db=db,pan=p or 0,fade=fade or .002})
    end
    local function fx(id,f,db,l,p)
        s.fx(id,{at=f,seconds=l,db=db,pan=p or 0,seed=r:integers(1,1000000)})
    end
    local function tin(f,hz,db,p,decay)
        local t=s.clock(.37)
        local x=s.air(r,#t,540,5900)*s.exp(-130*t)
        for _,v in ipairs{{1,1,34},{.45,2.72,19},{.31,4.06,26},{.22,6.33,38}} do
            x=x+v[1]*s.sin(tau*t*hz*v[2])*s.exp(-t*v[3]*(decay or 1))
        end
        put(x,f,db,p,.0009)
    end
    local function thud(f,hz,db,p)
        local t=s.clock(.24)
        local body=s.sin(tau*(hz*t-42*t*t))*s.exp(-24*t)
        local edge=(s.air(r,#t,150,850)+.4*s.air(r,#t,940,3200))*s.exp(-63*t)
        put(body+.66*edge,f,db,p)
    end
    local function pen(f,length,p,db)
        local t=s.clock(length)
        local scratch=s.air(r,#t,1260,6560)+.24*s.air(r,#t,740,1660)
        local q=tau*(6*t+7*t*t)
        put(scratch*(.06+s.sin(q)^4)*(.75+.25*s.sin(t*224)),f,db,p,.01)
    end
    s.fx("room",{db=-46,["until"]="shot.car.start",seed=107})
    s.fx("traffic",{at=20,db=-51,["until"]="shot.mirror.start",seed=108})
    fx("paper","shot.page.start-5",-34,.31,.10)
    fx("cloth","word.copy.keith",-42,.34)
    fx("click","shot.where.start+4",-32,.12,-.10)
    tin("shot.where.start+11",298,-40,-.1,1.8)
    local function peek(f)
        tin(f+1,474,-39,.02,1.6)
        tin(f+17,338,-33,.02,1.65)
    end
    peek(when("line.where.end")+3)
    peek(when("line.about.end")+2)
    pen("shot.writes.start",.48,.12,-32)
    tin("line.honest.end+4",474,-39,0,1.6)
    fx("paper","line.honest.end+8",-32,.34)
    fx("paper","line.sounds.end+1",-33,.21,.04)
    fx("paper","line.sounds.end+9",-32,.20,-.05)
    tin("line.yes.start-8",338,-31,.02,1.65)
    fx("cloth","line.yes.end+11",-41,.25,.10)
    fx("latch","moment.snap",-30,.15,.27)
    tin("moment.snap",555,-38,.27,1.8)
    for _,step in ipairs(s.contacts({"K"})) do
        if step.frame>=when("shot.mirror.start") then
            s.add("foley",s.shoe(r,step.actor,127),{offset=math.floor(step.frame*s.spf+.5),db=-32,pan=.25-.23*ease(step.frame,when("shot.mirror.start"),when("moment.bang"))})
        end
    end
    local bang=when("moment.bang")
    fx("cloth",bang-12,-37,.24,-.1)
    local report=s.slice(s.raw("marv_pistol/sync.wav"),30*s.spf,48*s.spf)
    put(report,bang-1,-22.8,-.14,.003)
    tin(bang+1,685,-30,-.28,.63)
    tin(bang+14,448,-29,-.27,.64)
    tin(bang+20,458,-33,-.19,.92)
    for i=0,4 do tin(bang+23+i*3,451+i*4,-38-1.8*i,-.18+i*.045,2.1) end
    fx("latch",bang+23,-37,.12,-.04)
    local land=when("moment.land")
    fx("cloth","moment.up",-38,.33,.08)
    thud(land,116,-26,.06)
    tin(land,327,-26,.06,.72)
    tin(land+5,459,-30,-.05,.85)
    thud(land+9,90,-24,-.14)
    local desk=when("shot.desk.start")
    s.radio("music/neon_drive.wav",{at="shot.car.start",start=0,db=-27,heard="near",under=.62,["then"]={{desk,"muffled",-34},{"shot.idle.start","near",-27}},["until"]="shot.dawn.start",fade=.005})
    peek(desk+1)
    pen("moment.tick",.29,.10,-32)
    fx("paper","moment.slide",-32,.38,-.10)
    fx("cloth","moment.away",-34,.44,.16)
    tin("moment.away+23",316,-34,.18,1.5)
    fx("click","moment.engine",-28,.09,.06)
    s.engine({key="moment.engine",at="moment.engine+7",db=-28,["until"]="moment.dead+2",["then"]={{desk,"muffled",-44},{"shot.idle.start","full",-28},{"shot.dawn.start","full",-24},{"moment.cough","full",-30,4},{"moment.again","full",-37,5}},fade=.065})
    s.fx("traffic",{at="shot.dawn.start",db=-45,seed=921})
    for _,v in ipairs{{1,2570,.15,-.35},{7,2840,.107,-.34},{13,2460,.18,-.34},{32,3200,.123,.38},{40,2770,.17,.38}} do
        local t=s.clock(v[3])
        local q=t/v[3]
        local h=tau*(t*v[2]+t*(1110*q-880*q*q))+1.7*s.sin(70*t)
        local x=(s.sin(h)+.22*s.sin(h*2.04)+.05*s.air(r,#t,1760,4300))*s.sin(q*math.pi)^2
        put(x,when("shot.dawn.start")+v[1],-34,v[4])
    end
    for i,id in ipairs{"moment.cough","moment.again"} do
        local t=s.clock(.25)
        local x=s.air(r,#t,65,430)*s.exp(-13*t)+.31*s.air(r,#t,550,1810)*s.exp(-24*t)
        put(x*(1+.6*s.cos(t*110)),id,-26-i,.08)
        thud(id,132-i*17,-28,.08)
    end
    thud("moment.dead",73,-29,0)
    fx("click","shot.empty.start+11",-33,.088,.04)
    tin("shot.empty.start+12",764,-35,.05,1.8)
    fx("paper","shot.noon.start",-33,.22,-.04)
    s.fx("room",{at="shot.noon.start",db=-43,seed=912})
    for i,f in ipairs{0,26} do
        local t=s.clock(.70)
        local rub=s.air(r,#t,1170,4380)+.22*s.air(r,#t,6000,7800)
        local turns=tau*((3.18+i*.51)*t+1.03*t*t)
        local scrawl=(.34+.66*s.sin(turns)^2)*(.91+.09*s.sin(246*t))
        put(rub*scrawl,when("shot.noon.start")+f,-32,.09,.025)
    end
end
return mix
