local club={}
local function loaf(m,y,t)
    local burnt=t==2 and "bd632e" or "c77635"
    m:at({0,y,0},ry(3.2*t-3),function()
        m:lathe(O,{{0,0},{0,.098,.072},{.004,.106,.078},{.018,.105,.078},{.024,.10,.076},{.024,0}},burnt,"elm",24,.42,0,{1.5,.8},nil,nil,0,.32)
        m:lathe(O,{{.023,.098,.071},{.026,.09,.067},{.027,0}},"f7c374","plaster",24,.44,0,{1.5,1},nil,nil,0,.37)
        m:lathe(O,{{.011,.106,.079},{.015,.106,.079}},"ec9c48","grain",24,.44,0,nil,nil,nil,0,.32)
        for i=1,17 do
            local x=.083*sin(i*1.7+t)
            m:ball({x,.004+(i%4)*.004,.077-.006*(x/.087)^6},{.0017+i%4*.00072,.0013,.0012},i%2==0 and "904423" or "ffbb58","grain",6)
        end
        if t==2 then
            for j=-3,3 do
                m:box({j*.022,.027,0},{.008,.00045,.101+.024*cos(j)},"df9146","elm",1,0,nil,ry(9))
            end
        end
    end)
end
local function lettuce(m,y,seed)
    local rings={{},{},{},{}}
    for i=1,68 do
        local q=pi*i/34
        local function sign(a) return a<0 and -1 or 1 end
        local x=.109*sign(sin(q))*abs(sin(q))^.4
        local z=.084*sign(cos(q))*abs(cos(q))^.4
        local ripple=.006*sin(11*q+seed)+.004*cos(21*q+seed)+.002*sin(7*q)
        for k,w in ipairs{.35,.94,1.037,.63} do
            local r=w+(k==3 and .05 or .023)*sin(19*q)
            rings[k][i]=vec(x*r,ripple*w+y+({-.005,-.004,.002,.006})[k],z*r)
        end
    end
    m:rings(rings,"8da92d","grain",.24)
    m:rings({rings[3],rings[4]},"c3cf3f","grain",.36)
end
local function stack(m)
    loaf(m,0,0)
    lettuce(m,.03,2)
    for i=-1,1 do
        m:tube({{.06*i,.035,.041},{.06*i,.049,.041}},.043,"d93220","grain",14)
        m:tube({{.06*i,.044,.041},{.06*i,.047,.041}},.0436,"fe6440","grain",14)
    end
    m:box({0,.04,-.026},{.198,.017,.106},"ffc286")
    m:box({0,.049,.002},{.203,.008,.154},"ffbd25","grain",1,0,nil,ry(-10))
    loaf(m,.052,1)
    m:box({0,.084,0},{.189,.018,.15},"893622")
    local folds,edges={},{}
    for i=0,40 do
        local x=-.103+.00515*i
        local y=.088+.006*sin(i*.57)+.003*cos(i*1.276)
        local z=.077+.008*cos(i*.72)
        folds[i+1]={x,y,z}
        edges[i+1]={x,y+.003,z+.0084}
    end
    m:tube(folds,.0103,"dc644e","grain",9,.54)
    m:tube(edges,.0034,"ffb989","grain",7,.41)
    m:box({.003,.099,0},{.206,.006,.155},"ffd750","grain",1,0,nil,ry(12))
    lettuce(m,.107,5)
    loaf(m,.11,2)
    m:tube({{0,.132,0},{0,.224,0},{0,.235,0}},{.003,.003,.0004},"e0ac65","elm",8)
end
local function olive(m)
    m:ball(O,{.026,.021,.021},"899629","grain",14,.75)
    m:ball({.008,-.002,.018},{.011,.010,.006},"601b13","grain",10)
    m:ball({.008,-.001,.021},{.008,.008,.005},"f7401d","grain",10)
    m:ball({-.011,.011,.014},{.007,.004,.002},"d6de64","grain",8)
end
local function coil(m,f)
    local u=ease(f,1208,1216)
    local rattle=pulse(f,1219,9)*sin((f-1214)*.77)
    local path={}
    for i=0,96 do
        local a=(96-i)/26*2*pi-1.85+u*2.43+.21*rattle
        local z=-.374+(i/96)*(.50-.36*u+.061*rattle)
        path[i+1]={.146*cos(a),1.398+.121*sin(a)+.002*sin(f*.174),z}
    end
    m:tube(path,.0108,"9eb4be","metal",9,.48)
    m:ball(path[#path],.013,"edf2db","metal")
    if f>=1208 and f<1220 then
        local dt=(f-1208)/30
        for i=1,22 do
            local a=2.4*i
            local v=vec(cos(a),sin(a),.3)*(.45+(i%5)*.25)
            local p=vec(.139,1.38,.09)+v*dt-Y*3.3*dt*dt
            m:box(p,{.006,.009,.008},"ffab24","grain",1,-1)
            m:tube({p,p-v*.035},.0019,"fff5a0","grain",5,.5,-1)
        end
    end
end
function club.height(f)
    local u=clip((f-1211)/19)
    local y=1.289+.002*sin(f*.174)-.499*u*u
    if f>=1230 then y=keys(f,{{1230,.79},{1233,.744},{1239,.824},{1245,.784},{1249,.79},{1254,.79},{1256,.787},{1261,.79}}) end
    local q=clip((f-1233)/21)
    return y,q*(1-q)*.91
end
local function bag(m,f,y)
    local v=ease(f,586,606)
    local h=.026+.164*v+.017*pulse(f,605,4)+math.min(0,y-.79)
    local w=.125+.138*v+.016*pulse(f,1233,4)
    local depth=.082+.106*v
    m:at({0,.60,.06},function()
        m:lathe(O,{{0,0},{0,.84*w,.8*depth},{h*.18,w,depth},{h*.48,w*.962,.95*depth},{h*.72,w,depth},{h*.94,.92*w,.845*depth},{h,.68*w,.66*depth},{h,0}},"f25921","grain",24,.73,0,nil,nil,nil,0,.41)
        for i,t in ipairs{.19,.46,.74} do
            local a=i==2 and .975 or 1.007
            m:lathe(O,{{h*(t-.041),w*a,depth*a},{h*(t+.043),w*a,depth*a}},i==2 and "8a311d" or "ffbc4e","grain",24,.58,0,nil,nil,nil,0,.41)
        end
        for _,s in ipairs{-1,1} do
            local x=s*w*.61
            m:tube({{x,0,depth*.80},{x,h*.21,depth*.984},{x,h*.54,depth*.956},{x,h*.8,depth*.962},{x,h,depth*.65},{x,h,-depth*.69}},.012,"283744","grain",8)
        end
        if v>.62 then
            m:box({0,h*.5,depth+.002},{.026,.109,.008},"fff5cb")
            m:box({0,h*.5,depth+.002},{.106,.027,.008},"fff5cb")
        end
    end)
end
function club.draw(m,f)
    local y,bounce=club.height(f)
    local t=ease(f,1208,1229)
    local roll=(-5+1.29*sin(f*.161))*(1-t)+3*pulse(f,1235,5)
    bag(m,f,y)
    coil(m,f)
    m:at({0,y,.079},rz(roll)*ry(-8+12*t),function()
        m:part("triple",stack)
        m:at({0,.181+bounce+.0007*sin(f*.095),0},ry(360*ease(f,1233,1254))*rz(4+12*sin(f*.19)*(1-t)+10*pulse(f,1256,4)),olive)
    end)
end
return club
