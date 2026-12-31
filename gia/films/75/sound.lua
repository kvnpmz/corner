local a=require("house.audio")
local tau=math.pi*2
local mix={gain=.35}
function mix.levels(e)
    local db=({G=-17.2,M=-17.25,D=-17.55})[e.speaker]
    return {db=db,pan=e.speaker=="G" and -.061 or e.speaker=="M" and .061 or 0,fade=.0017}
end
function mix.reflection(s,e,x)
    local reflections=a.filt(x,280,3200)
    s.add("atmosphere",reflections,{line=e.id,offset=912,pan=-.39,db=-37.5,fade=.003})
    s.add("atmosphere",reflections,{line=e.id,offset=1581,pan=.49,db=-41,fade=.003})
end
function mix.design(s)
    local seed=rng(7516)
    local function foley(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,db=db,fade=fade or .001,pan=pan or 0})
    end
    local function effect(name,f,db,seconds,pan)
        s.fx(name,{at=f,db=db,pan=pan or 0,seconds=seconds,seed=750000+f})
    end
    local function metal(f,db,hz,damp,pan)
        local t=a.clock(.232)
        local w=tau*t*hz
        local x=.4*a.air(seed,#t,1200,6800)*a.exp(-167*t)
        local y=(a.sin(w)+.47*a.sin(w*2.36)+.16*a.sin(w*4.1))*a.exp(-t*damp)
        foley(x+y,f,db,pan)
    end
    local function chime(f,db,pan,decay)
        local t=a.clock(.98)
        local x=a.air(seed,#t,624,5441)*a.exp(-206*t)*.95
        for _,mode in ipairs{{817,4.7,.55},{821,4.1,.42},{1652,7.32,.25},{2131,9.1,.15},{260,24,.27},{4362,21,.08}} do
            x=x+mode[3]*a.sin(tau*t*mode[1])*a.exp(-mode[2]*t*decay)
        end
        foley(x,f,db,pan,.001)
    end
    local function draw(f,len,db)
        local t=a.clock(len/30)
        local air=a.air(seed,#t,97,1161)
        local w=t*30/len
        local y=a.sin(math.pi*w)*(.32*a.sin(tau*(t*143+2*t*t))+.75*air)
        foley(y,f,db,.03,.018)
        effect("knock",f+len,-37,.13,.12)
    end
    local function jack(f,pan)
        effect("click",f,-29,.083,pan)
        metal(f,-36,417,43,pan)
        local t=a.clock(.139)
        foley(a.sin(tau*392*t*a.exp(-3*t))*a.exp(-35*t)+a.air(seed,#t,300,3000)*a.exp(-57*t),f,-32,pan)
    end
    effect("room",0,-48,s.samples/48000)
    effect("traffic",0,-52,12.93,-.41)
    effect("cloth",6,-38,.284,-.17)
    metal(119,-33,522,29,-.12)
    effect("latch",124,-37,.176,-.08)
    effect("click",208,-33,.08,.05)
    effect("cloth",239,-42,.25,-.1)
    effect("cloth",353,-41,.33,-.08)
    local fan=a.clock(11.13)
    local whirr=a.air(seed,#fan,72,411)+.08*a.sin(fan*tau*119)
    s.add("atmosphere",whirr,{frame=58,db=-47,pan=.13,fade=.104})
    draw(400,41,-32)
    s.radio("music/neon_drive.wav",{at=406,start=11.65,["until"]=1394,heard="muffled",db=-34.2,fade=.02,under=.56,
        ["then"]={{435,"near",-31.5,9},{476,"muffled",-40,4},{514,"near",-32,6},{608,"muffled",-38,6},
            {653,"near",-33,5},{697,"muffled",-39,5},{729,"near",-31,4},{779,"muffled",-44,5},
            {1016,"near",-30,4},{1087,"muffled",-38,4},{1234,"muffled",-35,4}}})
    draw(488,24,-35)
    chime(512,-24,-.045,1)
    draw(540,24,-34)
    foley(s.shoe(seed,"M",138),552,-30,-.12)
    foley(s.shoe(seed,"M",119),567,-32,-.07)
    draw(628,45,-34)
    effect("cloth",656,-36,.472,-.1)
    effect("latch",674,-31,.155,-.16)
    draw(680,20,-37)
    foley(s.shoe(seed,"M",141),713,-31,.14)
    chime(729,-25,.11,1.24)
    foley(s.shoe(seed,"M",120),742,-32,.105)
    effect("cloth",824,-39,.341)
    effect("cloth",902,-38,.378,.18)
    jack(929,.13)
    effect("latch",941,-34,.119,.16)
    chime(1018,-25,.015,1.32)
    draw(1019,27,-31)
    for i=1,6 do
        foley(s.shoe(seed,"M",117+i*11),1024+5*i,-36,(i%2-.5)*.49)
    end
    chime(1030,-31,.14,1.55)
    chime(1044,-35,-.18,1.65)
    effect("cloth",1110,-38,.32,-.08)
    metal(1192,-34,471,35,.04)
    effect("cloth",1243,-40,.216)
    metal(1255,-29,1240,37,.04)
    local t=a.clock(.59)
    foley(a.air(seed,#t,835,4992)*a.exp(-4.4*t)*(.61+.34*a.sin(t*143)),1256,-34,.06,.008)
    metal(1272,-28,1587,28,.05)
    effect("cloth",1290,-38,.465,.16)
    metal(1310,-32,1384,44,.15)
    metal(1341,-30,1092,33,.035)
    effect("click",1342,-33,.093)
    effect("latch",1355,-26,.206)
    metal(1356,-32,665,30,.09)
    metal(1363,-31,494,29,-.15)
    effect("cloth",1365,-32,.48,-.06)
    effect("cloth",1376,-38,.36,.08)
    jack(1394,-.15)
    effect("room",1396,-52,7.09,.1)
    chime(1576,-24,-.08,1)
end
return mix
