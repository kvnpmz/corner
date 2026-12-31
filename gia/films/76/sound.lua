local a=require("house.audio")
local r=require("rites")
local v=require("volley")
local tau=2*math.pi
local mix={gain=.17}
function mix.levels(e)
    local db=({dallas=-17.9,miss=-18.3,kids=-17.7,squeak=-17.5,brass=-16.96})[e.id] or -17.15
    return {db=db,pan=e.speaker=="G" and -.082 or .082,fade=.0013}
end
function mix.reflection(s,e,x)
    local wall=a.filt(x,210,3180)
    s.add("atmosphere",wall,{line=e.id,offset=1550,db=-39,pan=e.speaker=="G" and .39 or -.39,fade=.006})
    s.add("atmosphere",wall,{line=e.id,offset=3200,db=-46,pan=-.34,fade=.008})
end
function mix.design(s)
    local stream=rng(7676)
    local function sound(layer,x,f,level,pan,fade)
        s.add(layer,x,{frame=f,db=level,pan=pan or 0,fade=fade or .001})
    end
    local function touch(name,f,seconds,level,pan)
        s.fx(name,{at=f,seconds=seconds,db=level,pan=pan or 0,seed=7676+f})
    end
    local function chime(hz,seconds,fall)
        local t=s.clock(seconds)
        local x=s.air(stream,#t,770,4100)*.52*a.exp(-140*t)
        for _,p in ipairs{{.501,.24,.85},{1,.84,.83},{1.193,.34,1.18},{1.487,.42,1.42},{2.02,.43,1.64},{2.521,.45,2.45},{2.872,.16,2.6},{4.32,.17,3.4}} do
            local w=t*(tau*hz*p[1])
            x=x+(a.sin(w)+.33*a.sin(1.0024*w))*p[2]*a.exp(-fall*t*p[3])
        end
        return x
    end
    local function breeze(f,n,db,pan)
        local t=s.clock(n)
        local air=s.air(stream,#t,115,530)
        local leaf=s.air(stream,#t,590,3820)
        local gust=.5+.22*a.sin(t*1.33)+.094*a.cos(t*3.1)+.115*a.sin(5.47*t)
        sound("atmosphere",air*(.58+gust)+leaf*(.21+.32*gust),f,db,pan,.41)
    end
    breeze(0,19,-43.7,-.27)
    breeze(450,15,-44.6,.43)
    breeze(814,16,-45.2,-.34)
    breeze(1213,12.10,-43.9,.22)
    touch("room",0,1576/30,-52,0)
    local bell=chime(362,5.26,.83)
    for _,u in ipairs{{2,-34.1},{144,-36},{754,-35},{1167,-35.6}} do
        sound("atmosphere",bell,u[1],u[2],.33,.021)
        sound("atmosphere",bell,u[1]+4,u[2]-5.1,-.39,.066)
    end
    local function chirp(f,hz,n,db,pan)
        local t=s.clock(n)
        local y=tau*hz*t*(1.13-1.51*t)+.29*a.sin(187*t)
        sound("atmosphere",(a.sin(y)+.24*a.sin(y*2))*a.sin(t*(pi/n)),f,db,pan,.008)
    end
    chirp(301,2041,.153,-48,-.59)
    chirp(308,1711,.131,-46,-.51)
    chirp(604,1870,.158,-47,.64)
    chirp(612,1986,.119,-49,.59)
    chirp(617,1701,.142,-48,.56)
    for _,n in ipairs{52,132,373,673,723,942,1157,1186,1384,1428} do touch("cloth",n,.43,-39,n==942 and .12 or -.12) end
    touch("latch",111,.12,-38,-.24)
    touch("click",978,.11,-36,.05)
    sound("foley",chime(1475,.32,14),979,-36,.064)
    touch("knock",1161,.14,-31)
    sound("foley",chime(693,.44,12),1161,-33,.04)
    touch("cloth",1198,.12,-35,-.22)
    touch("latch",1443,.19,-29,-.19)
    local blast=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,47*1600)
    local tail=a.filt(blast,145,1935)
    for i,f in ipairs(r.shots) do
        sound("foley",blast,f,-22.3+.23*i,-.18,.0007)
        sound("atmosphere",tail,f+3,-30,.47)
        sound("atmosphere",tail,f+7,-34,-.42)
        sound("atmosphere",tail,f+10,-39,.29)
        local hit=v.lands[i]
        sound("foley",chime(1621+i*168,.31,17),hit,i==3 and -26 or -30,.04,.0004)
        if i<3 then sound("foley",chime(1845,.15,35),hit+6,-41,.065) end
    end
    local t=a.clock(.354)
    local y=tau*(690*t+1120*t*t-2810*t*t*t)+.43*a.sin(356*t)
    local rubber=a.tanh(1.41*(a.sin(y)+.51*a.sin(2*y)+.34*a.sin(3*y))+.25*a.air(stream,#t,330,4835))
    touch("click",1537,.066,-33)
    sound("foley",rubber*(.76+.19*a.cos(t*99)),1539,-25.5,.056,.041)
    touch("click",1552,.083,-35)
end
return mix
