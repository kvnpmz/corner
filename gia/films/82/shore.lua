local d=require("house.drawing")
local l=require("lake")
local shore={}
local ivory="fff3df"

local function hut(m)
    m:box({0,1.31,0},{4.6,2.62,3.3},"883834","elm",2)
    for j=-1,1 do
        m:box({j*1.65,1.34,1.675},{.89,1.13,.05},"3b2930","elm")
        for i=-1,1,2 do
            m:box({j*1.65+i*.191,1.34,1.717},{.334,.944,.02},"ffb652","grain",1,-1)
        end
        m:box({j*1.65,1.37,1.74},{.79,.07,.04},"5d3428","elm")
        m:box({j*1.65,.79,1.77},{1.08,.126,.25},ivory)
    end
    for _,s in ipairs{-1,1} do
        m:box({0,2.94,s*1.067},{5.16,.27,2.57},"402834","elm",2,0,nil,rx(s*27))
        m:box({0,3.08,s*1.144},{5.26,.23,2.65},ivory,"plaster",2,0,nil,rx(s*27))
        m:box({s*2.13,1.27,1.91},{.16,2.54,.16},"522e2c","elm")
    end
    m:box({1.21,3.39,-.75},{.53,1.83,.53},"7f4133","plaster")
    m:box({1.21,4.24,-.75},{.71,.19,.71},ivory)
end

local function spruce(m)
    m:tube({{0,0,0},{0,1.6,0}},.127,"463636","elm",5)
    for j=0,3 do
        local y=.47+.88*j
        local w=1.07-.164*j
        m:lathe(O,{{y-.18,0},{y,w},{y+.35,w*.73},{y+1.56,0}},"1b4147","plaster",8,.04)
        m:lathe(O,{{y+.27,w*.88},{y+.43,w*.815},{y+1.68,0}},j==3 and "f6f1f2" or "c5d5de","plaster",8,.06)
    end
end
local function shoreLine(m)
    local r=rng(7283)
    for i=0,48 do
        local a=i*2*pi/49
        local h=r:uniform(7,19)
        local top=r:uniform(-3,3)
        local p=vec(sin(a)*56,0,20+cos(a)*68)
        m:lathe(p,{{-2,14,16},{h*.61,6,5,top*.6,0},{h,0,0,top,0}},"4d5578","plaster",7,.02)
        m:lathe(p,{{h*.61,6.1,5.2,top*.6,0},{h*.82,3.65,3,top*.87,.11},{h+.1,0,0,top,0}},"e3c8c0","plaster",7,.02)
    end
    for i=0,92 do
        local a=i*2*pi/93
        local p=vec(sin(a)*25,0,20+cos(a)*39)
        m:ball(p,{4,r:uniform(.4,1.25),4.2},"e4eef4","plaster",9,.25)
        local j={.58,1.0,1.32}
        for k=1,2 do
            local s=j[r:integers(1,4)]
            m:at(p+vec(r:uniform(-2.1,2.1),.19,r:uniform(-2.1,2.1)),ry(i*67)*s,function()
                m:part("fir",spruce)
            end)
        end
    end
    for _,p in ipairs{{-5,-10,14},{4,-12,-15},{10,-7,-55},{15,13,-82},{-12,47,144},{6,53,183}} do
        m:at({p[1],0,p[2]},ry(p[3]),function() m:part("chalet",hut) end)
        m:ball({p[1],0,p[2]},{4,.43,3},"f5f3f2","plaster",10)
    end
end

local function fence(m)
    for i=0,8 do
        local x=i*1.92
        m:box({x,.6,0},{.16,1.2,.16},"633a33","elm")
        m:box({x,1.23,0},{.22,.09,.205},"fff4e8")
        if i>0 then
            for j=0,1 do
                m:box({x-.96,.35+.59*j,0},{1.95,.112,.09},"70423a","elm")
                m:box({x-.96,.426+.59*j,0},{1.95,.043,.10},"d6ebef")
            end
        end
    end
end

function shore.build(m)
    m:quad({{-65,0,88},{65,0,88},{65,0,-46},{-65,0,-46}},"a5ccdd","plaster",{28,30},nil,60)
    shoreLine(m)
    local sky=rng(82042)
    for j=0,30 do
        local a=360*j/31
        local at=vec(0,sky:uniform(12,24),20)+ry(a)*vec(0,0,53)
        m:at(at,ry(a),function()
            for k=1,4 do
                local w=sky:uniform(3,11)
                m:ball({sky:uniform(-5,4),k*.38,0},{w,.11+k*.108,2.1},k<3 and "ffbf96" or "e69387","plaster",9,.13,64)
            end
        end)
    end
    m:at({-7.67,0,-5.12},fence)
    m:at({6,0,13},ry(90),fence)
    for _,s in ipairs{-1,1} do
        for i=0,2 do
            local z=i*5-2.2
            m:tube({{s*3.84,0,z},{s*3.84,2.89,z}},.048,"744331","elm")
            m:ball({s*3.84,2.93,z},.082,"d4a361","metal")
            m:quad({{s*3.84,2.85,z},{s*3.84+.74,2.76,z+.071},{s*3.84+.8,2.4,z+.14},{s*3.84,2.44,z}},s==1 and "cf3039" or "166987","grain")
            m:ball({s*3.84,0,z},{.39,.23,.5},"fcf8ff","plaster",9,.33)
        end
    end
end

function shore.maps()
    local label=d.page(450,410,"fff2d7")
    label:rectangle({0,0,450,131},"14515f")
    label:fit("GOON",{20,5,426,130},"ffecc3")
    label:fit("LOTION",{26,154,421,247},"163f50")
    label:rectangle({0,274,450,410},"b72c30")
    label:fit("WINTER",{17,294,430,391},"fff3ca")
    return {label=label:grain(6)}
end

function shore.lotion(m)
    m:lathe(O,{{0,.056,.044},{.019,.068,.048},{.221,.068,.048},{.246,.058,.04},{.261,.026,.022},{.262,0}},"ffeece","grain",16,.63,0,nil,nil,nil,0,.41)
    m:hang("label",.124,.114,{0,.139,.049},false,-1)
    m:tube({{0,.25,0},{0,.283,0}},.032,"1a7174","grain",12)
    m:tube({{0,.281,0},{0,.319,0}},.012,"b0cfca","metal",12)
    m:box({.03,.316,0},{.115,.018,.032},"136e76")
    m:box({.081,.307,0},{.015,.017,.029},"12485c")
end

function shore.rock(m)
    m:lathe(O,{{0,.13},{.016,.172},{.05,.208},{.085,.225},{.131,.225},{.168,.204},{.19,.164},{.192,0}},"344060","plaster",28,.71,62,{3,1})
    m:lathe(O,{{.063,.222},{.071,.228},{.125,.228},{.131,.226}},"8694aa","grain",28,.71,62)
    m:lathe(O,{{.074,.229},{.079,.229}},"c2d1cf","metal",28,.5)
    m:lathe(O,{{.175,.169},{.19,.177},{.214,.146},{.221,.09},{.221,0}},"ea3029","grain",28,.45,63)
    m:lathe(O,{{.214,.064},{.23,.045},{.258,.028},{.294,.026}},"ae1923","grain",14,.6)
    m:tube({{0,.257,0},{0,.289,0},{0,.309,0},{0,.318,-.028},{0,.318,-.152}},.024,"ff3724","grain",14,.65,63)
    m:ball({0,.318,-.152},.024,"ba181f")
    m:ball({0,.321,-.142},{.019,.019,.009},"f5aa4c")
    m:tube({{0,.316,0},{0,.338,0}},.015,"e2ad54","metal")
end
return shore
