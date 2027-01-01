local a=require("house.audio")
local mix={gain=.49}
local tau=math.pi*2

function mix.levels(e)
    local db=e.speaker=="G" and -17.1 or -17.45
    if e.id=="spring" then db=-16.86 end
    return {db=db,pan=e.speaker=="G" and .058 or -.052,fade=.0013}
end

function mix.reflection(s,e,x)
    local air=a.filt(x,201,2984)
    s.add("atmosphere",air,{line=e.id,offset=2246,pan=.24,db=-40,fade=.003})
end

function mix.design(s)
    local r=rng(82114)
    local function play(x,t,db,pan,fade,layer)
        s.add(layer or "foley",x,{frame=t,db=db,pan=pan or 0,fade=fade or .002})
    end
    local function fx(name,t,seconds,db,pan)
        s.fx(name,{at=t,seconds=seconds,db=db,pan=pan or 0,seed=t+8281})
    end
    local function stone(t,hz,db)
        local q=a.clock(.29)
        local knock=a.air(r,#q,430,3411)*a.exp(-177*q)
        local body=a.sin(tau*q*hz)+.43*a.sin(2.66*tau*q*hz)+.18*a.sin(7.24*tau*q*hz)
        play(knock+body*a.exp(-32*q),t,db,-.08,.0006)
    end
    local function slide(t,duration,db,pan)
        local q=a.clock(duration)
        local hiss=a.air(r,#q,1000,5900)
        local grains=a.air(r,#q,283,1423)
        local pressure=a.air(r,#q,8,28)
        local grit=(grains+.44*hiss)*(.91+.042*a.sin(33*q)+.096*a.abs(pressure))
        local scrape=.061*a.sin(tau*(416*q-38*q*q/duration)+.29*a.sin(107*q))
        play((grit+scrape)*(.8+.2*a.sin(pi*q/duration)),t,db-2.3,pan,.07)
    end
    local function gust(t,duration,db,pan)
        local q=a.clock(duration)
        local air=a.air(r,#q,68,502)
        local top=a.air(r,#q,337,1244)
        play((air+.31*top)*a.sin(math.pi/duration*q),t,db,pan,.021,"atmosphere")
    end
    fx("room",0,s.samples/48000,-54)
    for i=0,7 do gust(i*221,math.min(8.6,(s.samples/1600-i*221)/30),-44.6+.8*cos(i),.36*sin(i*2.1)) end
    fx("cloth",45,.38,-42,-.12)
    stone(100,244,-33)
    gust(131,1.62,-35.4,.37)
    fx("cloth",351,.56,-40,-.07)
    for i=0,4 do
        local t=378+i*13
        fx("cloth",t,.366,-32.7,-.11)
        slide(t,.294,-37+.83*i,-.07)
    end
    fx("latch",437,.16,-36)
    fx("cloth",617,.4,-33)
    slide(627,.64,-32,.04)
    stone(650,173,-30)
    slide(650,1.24,-28.5,-.14)
    slide(684,1.56,-31,.27)
    gust(681,1.23,-32,.23)
    slide(798,1.66,-32,-.19)
    fx("cloth",875,.42,-36,.09)
    fx("latch",893,.167,-31,.11)
    local shot=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,50*1600)
    play(shot,"moment.bang",-20.4,.08,.0004)
    local q=a.clock(.93)
    local boom=a.air(r,#q,47,178)
    play(boom*a.exp(-5.7*q),"moment.bang",-27.1,-.05,.003)
    play(a.filt(shot,137,2610),911,-32.1,-.66,.002,"atmosphere")
    play(a.filt(shot,126,1800),922,-37,.53,.002,"atmosphere")
    gust(913,1.42,-30,.22)
    slide(914,.86,-29,-.08)
    stone(935,106,-30)
    slide(977,1.31,-30,-.13)
    gust(1008,1.79,-31,.17)
    local q2=a.clock(1.55)
    local whirr=a.sin(tau*(469*q2-86*q2*q2)+.57*a.sin(33*q2))+.23*a.air(r,#q2,450,900)
    play(whirr*a.sin(q2*math.pi/1.55),1016,-36,.21,.051)
    stone(1065,122,-26.5)
    stone(1069,189,-31)
    slide(1065,.71,-28,.25)
    fx("cloth",1135,.42,-38,.18)
    fx("cloth",1244,.28,-42)
    fx("click",1352,.155,-29)
    s.engine({key=1354,at=1368,leave=1389,["until"]=1533,db=-34.3,fade=.12})
    s.radio("music/neon_drive.wav",{at="moment.radio",start=3.2,db=-28.3,heard="near",["then"]={{1384,"full",-26.58,7},{1526,"near",-32.5,6}},fade=.094,["until"]=1537})
    slide(1396,4.12,-37,.12)
    for _,b in ipairs{1400,1461,1518} do
        local x=a.clock(.51)
        local squeak=a.sin(2*pi*(544*x+114*x*x)+.3*a.sin(x*27))
        play((.53*a.air(r,#x,650,2855)+squeak)*a.sin(pi*x/.51),b,-34,-.14,.045)
    end
    fx("click",1535,.149,-32)
    gust(1641,1.88,-38,.31)
end
return mix
