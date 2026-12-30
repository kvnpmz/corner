local a = require("house.audio")
local b = require("blocking")
local sound = {gain=.45}
local T = 2*pi

function sound.levels(e)
    return {db=e.id == "twice" and -17.4 or -17.86,pan=e.speaker == "M" and .044 or -.044,fade=.0018}
end

function sound.process(e,x)
    local voice = a.speech(x)
    if e.speaker ~= "M" then return voice end
    local limit = 4.45*a.std(voice)
    local peak = a.peak(a.abs(voice),521)
    return voice*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),71)
end

function sound.reflection(s,e,x)
    local wall = a.filt(x,180,2910)
    for _,v in ipairs{{1351,-.27,-38},{2420,.26,-42},{3793,-.14,-46}} do
        s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004})
    end
end

--- Play exactly the same error sound after the click and the shot.
local function error_sound()
    local t = a.clock(.319)
    local p = T*(278*t+4.7*(1-a.exp(-36*t)))
    return (.83*a.sin(p)+.37*a.sin(2.03*p)+.27*a.sin(3.12*p)+.117*a.sin(4.71*p))*a.exp(-14*t)
end

function sound.design(s)
    local random = rng(5308)
    local function hit(f,hz,db,pan)
        local t = a.clock(.155)
        local p = T*hz*t
        local x = (a.sin(p)+.42*a.sin(2.163*p)+.27*a.sin(4.312*p))*a.exp(-41*t)
        x = x+.57*a.air(random,#t,787,4494)*a.exp(-116*t)
        s.add("foley",x,{frame=f,db=db,pan=pan or .04,fade=.001})
    end
    local function pop(f,db)
        local t = a.clock(.209)
        local p = T*(350*t+11.21*(t-(1-a.exp(-61*t))/61)+1837*t*t/(1+7*t))
        s.add("foley",(a.sin(p)+.24*a.sin(2.12*p))*a.exp(-28*t),{frame=f,db=db,fade=.001})
    end
    local function creak(f,hz,db)
        local t = a.clock(.449)
        local p = T*a.cumsum(hz*(.76+.25*a.sin(t*8))*(1+.024*a.sin(t*295)))/48000
        local x = a.sin(p)+.4*a.sin(1.992*p)+.25*a.air(random,#t,386,2016)
        s.add("foley",x*a.sin(pi*t/.449)^2,{frame=f,db=db,fade=.003})
    end
    s.fx("room",{db=-49})
    local t = a.clock(s.samples/48000)
    s.add("atmosphere",.33*a.sin(T*119.4*t)+a.air(random,#t,177,556),{db=-53})
    pop(0,-28)
    for _,f in ipairs(b.CHANGE) do pop(f == 899 and f+6 or f,f < 1100 and -35 or -27) end
    for _,v in ipairs{{96,-41},{440,-43},{453,-40},{493,-40},{757,-35},{1617,-36},{1694,-34}} do
        s.fx("paper",{at=v[1],db=v[2],seconds=.427,pan=-.125})
    end
    s.fx("click",{at=638,db=-27})
    s.fx("click",{at=641,db=-34})
    hit(672,251,-32)
    s.fx("cloth",{at=667,db=-36,seconds=.694})
    s.fx("latch",{at=683,db=-31})
    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    s.add("foley",shot,{frame=708,db=-23.8,fade=.003})
    s.add("atmosphere",a.filt(shot,143,2866),{frame=710,db=-34,pan=.214})
    hit(710,1697,-31)
    local bonk = error_sound()
    for _,f in ipairs{645,717} do
        s.add("foley",bonk,{frame=f,db=-24.2,pan=.05,fade=.0015})
    end
    hit(925,1054,-31)
    local dips = {0,1,24,10,8,8,8,8}
    for j=0,7 do
        local at,dip = 932+j*4,dips[j+1]
        s.fx("latch",{at=at-2,db=-27-j*1.84-dip,pan=-.19+.05*j,seconds=j==1 and .13 or .22})
        hit(at,137+j*7,-30-1.5*j-dip)
    end
    s.fx("latch",{at=1191,db=-28})
    creak(1196,327,-35)
    s.fx("cloth",{at=1218,db=-40})
    s.fx("cloth",{at=1348,db=-35,seconds=.676})
    for _,f in ipairs{1371,1378,1385,1393,1401,1410,1418,1428} do
        hit(f,f%2==1 and 146 or 210,-32-.061*(f-1386),.09)
        s.fx("cloth",{at=f,db=-46,seconds=.18})
    end
    s.fx("traffic",{at=1433,["until"]=1550,db=-39})
    s.fx("cloth",{at=1434,db=-35,seconds=.64})
    hit(1459,92,-30)
    s.fx("door",{at=1478,db=-24,pan=-.12})
    s.engine({at=1485,key=1479,leave=1495,["until"]=1554,db=-31,fade=.093})
    s.radio("skyline_car.mp3",{at=1478,start=19.26,heard="near",db=-23.6,
        ["then"]={{1497,"full",-22.3,9},{1550,"near",-31.7,8},{1696,"muffled",-35,12}},
        under=.46,pan=.014,fade=.013})
    creak(1636,459,-30)
    hit(1646,93,-28)
    s.fx("click",{at=1691,db=-30})
    for i,f in ipairs(b.KEYS) do
        local db = -28.6
        hit(f,272+((i-1)*109)%127,db,.07)
        s.fx("click",{at=f,db=db-3,pan=.068})
        s.fx("click",{at=f+1,db=db-9,pan=.057})
    end
end

return sound
