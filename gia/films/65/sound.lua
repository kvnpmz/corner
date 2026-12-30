local mix={gain=0}
local pan={M=-.034,G=.067,A=-.091}
function mix.levels(e)
    return {pan=pan[e.speaker],db=e.id=="order" and -17.5 or -18}
end

function mix.design(s)
    local function fx(name,f,db,p) s.fx(name,{at=f,db=db,pan=p or 0}) end
    local function put(x,f,db,p,offset)
        s.add("foley",x,{frame=f,db=db,pan=p or 0,offset=offset or 0,fade=.0016})
    end
    local function strike(hz,f,db,p,decay)
        local t=s.clock(.26)
        local a=2*pi*hz*t
        local x=(s.sin(a)+.49*s.sin(2.77*a)+.22*s.sin(4.72*a))*s.exp(-decay*t)
        put(x,f,db,p)
    end
    local function shuffle(f,len,low,high,db,p)
        local t=s.clock(len)
        put(s.air(rng(f+651),#t,low,high)*s.sin(pi*t/len)^2,f,db,p)
    end
    local function keys(f,l)
        for i,a in ipairs{0,2,3,6} do strike(1133+i*236,f+a,l-i*.8,-.1,18+6*i) end
        fx("latch",f,l+1)
    end
    local function bang(f)
        local shot=s.slice(s.raw("marv_pistol/sync.wav"),30*1600,48*1600)
        put(shot,f-1,-25.4,-.084)
        s.add("atmosphere",s.filt(shot,190,3320),{frame=f+2,offset=321,db=-36,pan=.31,fade=.004})
        for i=1,7 do strike(1354+134*i,f+i*2,-40-i,.24,62) end
    end
    s.fx("room",{db=-52})
    s.radio("music/neon_drive.wav",{start=.75,at=0,["until"]="moment.bang",db=-33.4,under=.67,heard="near",fade=.004,pan=-.1})
    s.radio("music/neon_drive.wav",{start=.75+1211/30,at="moment.final",db=-23.5,under=1,heard="full",fade=.016})
    local knock=s.effect("knock",.24,rng(6502))
    for _,f in ipairs{115,1634} do
        put(knock,f,-29,-.14)
        strike(463,f,-34,-.12,33)
    end
    for i=1,11 do
        local p=.44*sin(i*4)
        put(s.effect("knock",.22,rng(66+i)),114+i%8,-38,p,123*i)
    end
    fx("cloth",173,-37)
    fx("cloth",201,-34)
    strike(108,209,-31,0,18)
    fx("knock",209,-31)
    for _,f in ipairs{385,397,421,950,963,975,987} do strike(826,f,-43,-.21,82) end
    shuffle(466,.37,144,755,-33,-.21)
    shuffle(485,1.27,311,2600,-36,.34)
    for i=0,10 do strike(82,525+i*3,-38,-.2,30) end
    fx("cloth",578,-35)
    fx("latch",703,-32)
    fx("click",711,-32)
    fx("knock",782,-33)
    for _,f in ipairs{837,953,1278} do fx("click",f,-35,-.15) end
    for i,f in ipairs{1038,1046,1054,1065,1075} do fx("click",f,-33,.37*sin(i*4)) end
    keys(1195,-29)
    bang(1211)
    keys(1292,-36)
    shuffle(1456,.25,341,3818,-30,-.21)
    for i,f in ipairs{1466,1471,1478} do
        local t=s.clock(.38)
        local rasp=s.sin(2*pi*(132*t+156*t*t)+1.4*s.sin(291*t))
        put(rasp*s.sin(t*pi/.38)^2,f,-36,i==1 and -.32 or .23)
        shuffle(f,.36,220,1260,-35,.12)
    end
    fx("paper",1485,-33)
    fx("click",1483,-36)
    fx("cloth",1505,-38)
    fx("knock",1534,-35)
    shuffle(1535,.38,133,873,-35,.4)
    bang(1698)
    for _,f in ipairs{1718,1732} do fx("cloth",f,-32,.16) strike(234,f,-36,.16,39) end
end
return mix
