local a=require("house.audio")
local mix={gain=-.37}
local tau=2*math.pi
function mix.levels(e)
    return {db=e.speaker=="M" and -17.19 or -17.06,pan=e.speaker=="M" and .052 or -.052,fade=.0016}
end
function mix.reflection(s,e,x)
    local mid=a.filt(x,273,3240)
    s.add("atmosphere",mid,{line=e.id,offset=768,pan=.32,db=-36.2,fade=.004})
    s.add("atmosphere",mid,{line=e.id,offset=2068,pan=-.37,db=-42.8,fade=.004})
end
function mix.design(s)
    local r=rng(8686)
    local function put(f,x,level,p,edge)
        s.add("foley",x,{frame=f,db=level,pan=p or 0,fade=edge or .002})
    end
    local function fx(name,f,level,seconds,pan)
        s.fx(name,{at=f,db=level,seconds=seconds,pan=pan or 0,seed=86000+f})
    end
    local function chink(f,hz,db,decay)
        local t=a.clock(.37)
        put(f,(a.sin(tau*t*hz)+.38*a.sin(tau*t*hz*2.398)+.5*a.air(r,#t,1000,5230))*a.exp(-decay*t),db,-.09,.0009)
    end
    local function motor(f,n,db)
        local t=a.clock(n/30)
        local cut=a.maximum(t-(n-9)/30,0)
        local p=tau*69*(t-1.215*cut*cut)+.094*a.sin(27*t)
        local dirt=.123*a.air(r,#t,510,3241)+.33*a.air(r,#t,109,480)
        local body=a.sin(p)+.483*a.sin(2*p)+a.sin(3.04*p)*.291+.126*a.sin(7*p)
        local tread=.39+.18*a.sin(.337*p)+.26*a.sin(.177*p)
        put(f,(.467*body+dirt)*tread,db,.083,.016)
    end
    fx("room",0,-48,1611/30)
    for _,f in ipairs{0,393,639,923,1345} do fx("traffic",f,-44,7.6,-.29) end
    local function radio(f,offset,finish,db)
        s.radio("music/skyline_car.mp3",{at=f,start=offset,["until"]=finish,db=db,heard="full",under=.55,pan=.039,fade=.013})
    end
    radio(0,19.26,333,-28.6)
    motor(0,86,-34)
    motor(207,139,-32.3)
    fx("click",333,-25.5,.095,.16)
    chink(346,562,-34,18)
    fx("cloth",477,-38,.45,-.11)
    fx("cloth",634,-40,.37,.11)
    chink(718,463,-37,26)
    fx("cloth",815,-36,.48,.09)
    fx("latch",838,-32,.11,.08)
    local gun=a.slice(a.raw("marv_pistol/sync.wav"),49510,86200)
    put(851,gun,-23.1,-.09,.0005)
    s.add("atmosphere",a.filt(gun,313,4330),{frame=862,pan=.42,db=-32,fade=.003})
    local t=a.clock(3.72)
    local ring=a.air(r,#t,1050,7230)*.71*a.exp(-135*t)
    for _,m in ipairs{{129,1.22,.626},{258,1.17,.92},{261,1.45,.378},{311,1.53,.55},{442,2,.16},{516,1.37,.79},{789,2.55,.61},{1177,3.47,.35},{1519,4,.27},{2455,6,.19},{3212,11,.29}} do
        ring=ring+a.sin(tau*m[1]*t)*a.exp(-m[2]*t)*m[3]
    end
    s.add("atmosphere",ring,{frame=858,db=-26.55,pan=.088,fade=.0007})
    s.add("atmosphere",ring,{frame=866,pan=-.47,db=-35,fade=.011})
    s.add("atmosphere",ring,{frame=872,pan=.39,db=-38,fade=.027})
    local w=a.clock(1.68)
    local vane=a.air(r,#w,335,1970)*(.46+.26*a.cos(22*w-6*w*w))+.14*a.sin(2379*w-528*w*w)
    put(872,vane*a.exp(-w),-35.1,-.12,.044)
    chink(917,828,-30,27)
    motor(922,48,-34)
    fx("traffic",987,-34,2.1,.12)
    fx("door",1048,-33,.223,-.19)
    fx("click",1101,-29,.107)
    radio(1102,30.36,1334,-27.2)
    s.engine({key=1091,at=1106,leave=1121,db=-35,["until"]=1329})
    motor(1114,209,-33.8)
    for f=1157,1312,8 do put(f,s.shoe(r,"G",162),-36.2,.14) end
    fx("latch",1314,-32,.09,.09)
    chink(1333,173,-26,11)
    fx("door",1351,-31,.17,-.13)
    chink(1354,453,-31,18)
    for _,f in ipairs{1349,1368} do
        fx("cloth",f,-30,.44,.08)
        fx("knock",f+14,-33,.153)
    end
    fx("latch",1428,-31,.147,-.28)
    fx("door",1445,-26.5,.224,.17)
    fx("door",1453,-26,.26,-.17)
    chink(1456,702,-31,18)
    fx("latch",1460,-30,.15)
    radio(1550,19.26,1611,-26.6)
end
return mix
