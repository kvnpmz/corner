local a=require("house.audio")
local mix={gain=.25}
local tau=2*math.pi
function mix.levels(e)
    local level=({sugar=-16.7,did=-16.7,asleep=-16.7,breathing=-16.9,face=-16.8})[e.id] or (e.speaker=="C" and -17.6 or -17.1)
    return {db=level,pan=({G=-.052,M=.053,C=.006})[e.speaker],fade=.0016}
end
function mix.reflection(s,e,x)
    local street=e.id=="both" or e.id=="room" or e.id=="face"
    local y=a.filt(x,170,3200)
    s.add("atmosphere",y,{line=e.id,offset=street and 1352 or 632,pan=-.33,db=street and -39 or -36,fade=.004})
    if not street then s.add("atmosphere",y,{line=e.id,offset=1547,pan=.43,db=-42,fade=.004}) end
end
function mix.design(s)
    local stream=rng(81094)
    local function add(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .001})
    end
    local function fx(id,f,secs,db,pan)
        s.fx(id,{at=f,seconds=secs,db=db,seed=8100+f,pan=pan or 0})
    end
    local function plastic(f,db,hz,pan)
        local t=a.clock(.153)
        local body=a.sin(t*tau*hz)*a.exp(-53*t)+.27*a.sin(t*tau*hz*3.3)*a.exp(-81*t)
        add(body+.83*a.air(stream,#t,430,5100)*a.exp(-196*t),f,db,pan)
    end
    local function buzz(f,db,pan)
        local t=a.clock(.174)
        local q=t*tau*842+1.67*a.sin(t*tau*21)+.6*a.sin(t*tau*48)
        local signal=(a.sin(q)+.4*a.sin(q*1.996)+.17*a.sin(q*3))*a.exp(-11*t)
        local motor=a.sin(t*tau*167)+.22*a.sin(t*tau*339)
        add(signal+.22*motor,f,db,pan,.008)
        add(signal+.22*motor,f+6,db-.6,pan,.008)
    end
    fx("room",0,46.7,-48)
    fx("traffic",33,2.64,-43,.36)
    fx("traffic",599,6.57,-48,-.3)
    fx("traffic",1104,5.62,-49,-.17)
    fx("traffic",1398,10.3,-40,.27)
    fx("cloth",3,.35,-39,-.18)
    buzz(41,-32,-.11)
    buzz(74,-29,-.11)
    local bang=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,46*1600)
    add(bang,86,-21.6,.05,.001)
    add(a.filt(bang,180,2700),90,-35,-.39,.002)
    for i=1,5 do plastic(87+2*i,-33-i,1537+113*i,-.24+i*.09) end
    plastic(103,-33,449,-.06)
    buzz(107,-26,-.13)
    fx("cloth",166,.64,-39,-.19)
    plastic(225,-39,445,.19)
    fx("cloth",305,.4,-42,.06)
    fx("cloth",416,.53,-38,-.07)
    buzz(435,-26.7,-.13)
    fx("cloth",479,.58,-40,-.15)
    plastic(604,-34,548,.18)
    fx("click",606,.1,-34,.13)
    fx("cloth",677,.4,-41,-.08)
    fx("cloth",964,.48,-41,-.17)
    buzz(1043,-28,-.13)
    plastic(1052,-27,393,.12)
    fx("click",1054,.118,-32,.12)
    fx("cloth",1085,.52,-38,-.1)
    fx("cloth",1159,.46,-41,-.1)
    fx("cloth",1318,.63,-38,.19)
    fx("cloth",1331,.647,-39,-.13)
    for i,f in ipairs{1359,1384} do
        local side=i==1 and .18 or -.15
        plastic(f,-33,634,side)
        local t=a.clock(.234)
        add(a.sin(t*tau*(812+t*651))*a.exp(-22*t),f+1,-34,side,.004)
    end
    s.radio("music/neon_drive.wav",{at=1401,start=0,db=-26.6,under=.335,heard="near",pan=.07,fade=.045})
    fx("cloth",1425,.56,-39,.12)
    fx("cloth",1471,.61,-38,-.1)
    plastic(1687,-27.1,478,0)
    plastic(1688,-35,888,-.15)
end
return mix
