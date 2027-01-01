local d=require("house.drawing")
local b={}
local discharge=d.pistol("moment.bang",1.36)
local function transmitter(m)
    m:box(O,{.069,.139,.046},"202435","grain",1.8)
    m:box({0,.02,.024},{.062,.089,.009},"383f4a","metal",2)
    for j=0,5 do
        m:box({0,.011+j*.008,.03},{.053,.004,.004},"101322","grain")
    end
    m:box({-.021,.073,.018},{.012,.011,.008},"ff8c3a","grain",1,-1)
    m:tube({{.019,.063,0},{.019,.087,0}},.012,"101621","metal")
    m:tube({{-.023,.063,0},{-.023,.096,0},{-.023,.226,0}},{.011,.009,.005},"181b28","grain")
    m:ball({-.023,.226,0},.006,"394451","metal")
    m:box({-.035,.009,-.003},{.01,.035,.026},"e95a2e")
    m:box({0,-.052,.025},{.047,.009,.003},"cbaa73","metal")
end
function b.radio(f)
    local off=keys(f,{{0,.42},{55,0},{132,0},{153,.68},{178,0},{429,0},{465,.72},{493,0},{570,.14},{608,1},{670,0},{950,0},{980,.87},{1022,0},{1163,0},{1187,.76},{1260,0},{1479,0},{1509,1}})
    local breath=.005*sin(f*.084)
    return vec(-.131-.042*off,1.504-.265*off+breath,.244+.086*off),ry(8)*rz(10+8*off)*rx(-16+10*off)
end
function b.barrel(f)
    local draw=ease(f,1161,1189)
    local lower=ease(f,1212,1237)
    local rise=draw-lower
    local kick=keys(f,{{1200,0},{1202,1},{1206,.48},{1213,0}})
    local swing=sin(math.pi*rise)
    local pos=vec(-.282+.102*rise,1.017+.363*rise+.039*kick+.046*swing,.178+.462*rise-.074*kick+.075*swing)
    return pos,ry(-90)*rz(-62+60.64*rise+14*kick)
end
function b.switch(f)
    local down=ease(f,554,557)-ease(f,562,567)
    return vec(.214,1.093-.018*down,.455),down
end
local function pad(m,f)
    local o,u=b.switch(f)
    m:box({.23,.916,.506},{.71,.105,.472},"59332a","elm")
    m:box({.214,.99,.496},{.375,.065,.313},"1c3140","metal")
    m:box({.214,1.024,.496},{.35,.017,.292},"48605f","metal")
    for _,side in ipairs{-1,1} do
        for _,endcap in ipairs{-1,1} do
            m:ball({.214+.156*side,1.032,.496+.128*endcap},.008,"d3c29e","metal")
        end
    end
    m:tube({{.214,1.03,.455},{.214,1.05,.455}},.101,"ecb345","metal",24)
    m:tube({{.214,1.049,.455},{.214,1.054,.455}},.081,"171f2b","metal",24)
    m:lathe(o,{{-.04,.07},{-.014,.071},{-.004,.065},{0,.046},{0,0}},u>.7 and "ff5f24" or "d92618","grain",20,.52)
    m:at({.214,1.035,.591},rx(-90),function() m:hang("inflate",.207,.057,O,false,-1) end)
end
function b.pose(k,f)
    local p=d.crew(k,f)
    if k=="G" then
        local o,r=b.radio(f)
        local touch=d.touching("R",o+r*vec(.015,-.018,.023),{-.65,-1,-.23},r*vec(.93,.22,.18),r*vec(.35,-.05,-1),"hold","fingers")
        if f>=530 and f<593 then
            local o=b.switch(f)
            local finger=d.touching("L",o+Y*(.121*(1-ease(f,538,554)+ease(f,562,576))),{1,-1,-.55},{-.214,-.687,.72},{-.22,-.73,-.7},"point","index")
            return d.repose(p,{R=touch,L=d.blend(d.hang(p,1),{ease(f,530,541)-ease(f,578,592),finger})})
        end
        return d.repose(p,{R=touch})
    end
    if f>=1158 and f<1250 then
        local o,r=b.barrel(f)
        local wrist=d.spec(o+r*vec(-.163,.055,.03),{-.62,-1,-.21},r*X,-(r*Z),"trigger")
        return d.repose(p,{R=wrist})
    end
    if f<183 or f>1480 then
        local u=keys(f,{{0,0},{12,.06},{41,1},{108,1},{143,0},{1553,0},{1574,1},{1587,1},{1611,0}})
        if u>0 then
            local ear=p.H+p.R["head"]*vec(-.094,.007,.006)
            local listen=d.touching("R",ear,{-.98,-1,.42},{.38,.82,-.38},{.82,-.44,-.37},"two","index")
            local mid=d.spec({-.317,1.214,.344},{-.9,-1,-.51},{.035,.31,.96},{.96,-.26,-.04},"loose")
            local arm=d.blend(d.hang(p,-1),{ease(u,0,.52)-ease(u,.52,1),mid},{ease(u,.52,1),listen})
            return d.repose(p,{R=arm})
        end
    end
    return p
end
function b.draw(m,f,shot)
    if shot.set=="booth" then
        local o,r=b.radio(f)
        m:at(o,r,transmitter)
        pad(m,f)
    elseif shot.id=="draw" or shot.id=="fire" then
        local o,r=b.barrel(f)
        m:at(o,r,function() discharge(m,f) end)
    end
end
return b
