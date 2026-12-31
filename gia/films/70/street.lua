local d=require("house.drawing")
local st={}
local plum,iron,pale,gilt="392633","1a212e","ffe0a8","e99b51"
local colors={"724558","c88062","945853","c08464","9e6962","d69168"}
local shops={"204657","48243b","1b3f49","253953","682f3d","27435a"}
local trim={"964032","a67b5d","82504a","9d5138","924d47","ac6041"}

function st.maps(t)
    local r=rng(7230)
    for n=1,3 do
        local p=d.page(256,384,({"282c43","21455b","fdb465"})[n])
        if n==3 then
            p:rectangle({0,0,255,133},"f3924d")
            p:ellipse({95,50,161,104},"ffdb7c")
            p:rectangle({126,0,130,60},iron)
            p:polygon({{0,0},{55,0},{32,286},{46,383},{0,383}},"a44734")
            p:polygon({{255,0},{198,0},{211,286},{196,383},{255,383}},"c05234")
            for i=1,9 do
                local u=r:uniform(0,245)
                p:rectangle({u,318-r:uniform(4,55),u+18,318},"a55235")
            end
            p:rectangle({0,318,255,383},"763332")
        else
            p:polygon({{0,96},{255,30},{255,89},{0,164}},n==1 and "344059" or "31536a")
            p:polygon({{0,179},{255,104},{255,121},{0,205}},n==1 and "3c4767" or "41687d")
            p:rectangle({0,312,255,383},"1a2b40")
            for j=0,5 do
                local u=35*j
                p:rectangle({u,267-r:uniform(0,45),u+20,312},"19283a")
            end
        end
        for _,x in ipairs{0,123,246} do p:rectangle({x,0,x+9,383},iron) end
        for _,y in ipairs{0,126,374} do p:rectangle({0,y,256,y+9},iron) end
        t["pane"..n]=p:grain(5)
    end
    t.shop=d.sign("CAFE",512,120,"23324a","f3bd6d","8d633c",true):grain(5)
    local p=d.page(512,512,"464355")
    for j=0,15 do
        for i=-1,9 do
            local x=i*56+(j%2)*28
            local y=j*32
            p:rounded_rectangle({x+1,y+1,x+54,y+30},6,({"6b6069","766672","696370","7b6a71","68616e"})[(j*17+i*19)%5+1],"5b4f5c",2)
            p:line({x+7,y+6,x+46,y+6},"87797e",2)
        end
    end
    t.paves=p:grain(5)
end

local function bar(m,a,b,r,c) m:tube({a,b},r,c,"metal",6) end

local function lamp(m)
    m:lathe(O,{{0,.097,.097},{.12,.095,.095},{.15,.062,.062},{.51,.051,.051},{.56,.034,.034},{2.41,.027,.027},{2.52,.069,.069}},iron,"metal",9)
    m:lathe({0,2.47,0},{{0,.05,.05},{.046,.144,.144},{.08,.141,.141},{.09,.025,.025}},plum,"metal",8)
    m:lathe({0,2.54,0},{{0,.099,.099},{.35,.168,.168}},"ffca70","grain",6,.2,-1)
    for j=0,5 do
        local a=j*math.pi/3
        bar(m,{.102*sin(a),2.53,.102*cos(a)},{.178*sin(a),2.90,.178*cos(a)},.012,iron)
    end
    m:lathe({0,2.87,0},{{0,.186,.186},{.04,.2,.2},{.17,.04,.04},{.23,.034,.034},{.26,0,0}},iron,"metal",8)
    for _,h in ipairs{.14,2.28,2.4} do m:tube({{0,h,0},{0,h+.028,0}},.042,gilt,"metal",8) end
end

local function plant(m)
    m:lathe(O,{{0,.19,.19},{.42,.262,.262},{.48,.277,.277},{.49,0,0}},"904332","plaster",9)
    m:tube({{0,.37,0},{0,.42,0}},.273,"d88254","plaster",9)
    bar(m,{0,.42,0},{.02,1.53,.05},.043,"482e27")
    for j=1,15 do
        local u=j*2.4
        m:ball({.252*cos(u),1.05+.046*j,.236*sin(u)},{.264,.29,.261},({"2c5549","224641","54704d","677c47"})[1+j%4],"grain",7,.22)
    end
end

local function building(m,n)
    local wall,paint,rim=colors[n],shops[n],trim[n]
    m:box({0,4.4,-.23},{5.99,9,.43},wall,"plaster",1.25)
    m:box({0,1.53,0},{5.81,3.1,.14},paint,"elm")
    for _,y in ipairs{3.21,6.08,8.73} do
        m:box({0,y,.05},{6.01,.16,.23},rim,"plaster")
        m:box({0,y+.09,.067},{6.01,.046,.27},"d9996c","plaster")
    end
    for i=-1,1 do
        local x=1.85*i
        m:box({x,1.36,.087},{1.722,2.27,.095},"202333","elm")
        m:hang("pane"..(1+(n+i)%3),1.54,2.04,{x,1.38,.138})
        m:box({x,1.44,.143},{1.7,.033,.018},paint,"elm")
        m:box({x,.288,.143},{1.76,.1,.16},rim,"elm")
        for j=0,1 do
            local h=4.6+j*2.72
            m:box({x,h,.006},{1.334,1.939,.104},rim,"plaster")
            m:hang("pane"..(1+(j*2+i+n)%3),1.167,1.762,{x,h,.061})
            m:box({x,h-1,.069},{1.428,.125,.28},"d79b79","plaster")
            if n%2==1 or j==1 then
                bar(m,{x-.7,h-.394,.235},{x+.7,h-.394,.235},.022,iron)
                for k=-5,5 do bar(m,{x+.124*k,h-.942,.235},{x+.124*k,h-.396,.235},.012,iron) end
            end
        end
    end
    for i=0,3 do
        local x=(i-1.5)*1.85
        m:box({x,1.503,.112},{.145,2.822,.193},paint,"elm")
        m:box({x,1.46,.213},{.029,2.62,.019},rim,"elm")
    end
    m:box({0,2.772,.17},{5.74,.412,.29},paint,"elm")
    for _,h in ipairs{2.588,2.946} do m:box({0,h,.327},{5.74,.024,.021},gilt,"metal") end
    if n%2==1 then
        m:hang("shop",1.512,.318,{0,2.762,.32})
        for i=-9,9 do
            local c=i%2==0 and (n==1 and "8a3939" or "237071") or "eec68b"
            m:box({i*.29,2.48,.59},{.29,.036,.842},c,"cloth",1,0,{0,0},rx(16))
            m:box({i*.29,2.307,.994},{.29,.138,.025},c,"cloth")
        end
    end
end

function st.lane(m)
    m:quad({{-10,0,26},{10,0,26},{10,0,-26},{-10,0,-26}},"ffffff","paves",{10,26})
    for _,s in ipairs{-1,1} do
        local x=s<0 and -4.27 or 5.6
        local rot=ry(-s*90)
        for i=-2,2 do
            local n=1+(i+2+(s==1 and 1 or 0))%6
            m:at({x,0,i*6+.66},rot,function(m)
                m:part("facade"..n,function(m) building(m,n) end)
            end)
            m:at({x-s*1.48,0,i*6+2.75},function(m) m:part("lamp",lamp) end)
            m:at({x-s*.808,0,i*6-1.4},function(m) m:part("laurel",plant) end)
        end
        for j=-12,12 do
            m:box({x-s*1.072,.031,j*1.13},{2.1,.058,1.119},"86747b","plaster")
        end
    end
    for j=-1,1 do m:at({j*6,0,-11},function(m) building(m,3+j) end) end
end
return st
