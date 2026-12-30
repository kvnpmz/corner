local d = require("house.drawing")
local street = {
    DOOR=vec(6.9,.30,2.6), LANTERN=vec(-.94,2.32,-.165), DROP=-.66, HINGE=-.49,
    CURB=-1.25, WALL=-3.6, FAR=5.3, ACROSS=6.9
}
local tau = 2*math.pi
local iron,brass = "262b3a","d9a24a"
local walls = {"9c8672","83839a","a98f7b","8a6358","9b957f","74809a","a37c68","8b7f8f"}
local boards = {"2f4b4a","5b2f33","34415e","4c4a35","3d3350"}

--- Paint the cobbles, the panes and the leaf of the black door.
function street.maps(maps)
    local random = rng(6204)
    local s = d.page(512,512,"3c3a48")
    for j=0,15 do
        for i=-1,11 do
            local x,y = i*46+23*(j%2),j*32
            local k = random:uniform(-15,15)
            local c = string.format("%02x%02x%02x",math.floor(124+k),math.floor(118+k),math.floor(132+k))
            local rim = string.format("%02x%02x%02x",math.floor(88+k),math.floor(84+k),math.floor(98+k))
            s:rounded_rectangle({x+2,y+2,x+43,y+29},8,c,rim,2)
            s:line({x+9,y+7,x+34,y+7},string.format("%02x%02x%02x",math.floor(146+k),math.floor(140+k),math.floor(152+k)),2)
        end
    end
    maps.cobbles = s:noise(random,.07,false)
    for j=0,2 do
        local p = d.page(128,208,"e79a3f")
        for i=0,25 do
            local t = i/25
            p:rectangle({0,i*8,127,i*8+8},string.format("%02x%02x%02x",math.floor(250-34*t),math.floor(186-62*t),math.floor(92-44*t)))
        end
        if j==0 then
            p:polygon({{0,0},{46,0},{30,120},{0,190}},"b5502f")
            p:polygon({{127,0},{82,0},{98,120},{127,190}},"b5502f")
        elseif j==1 then
            p:rectangle({0,0,127,88},"d9b98a")
            for i=0,7 do p:line({0,i*12+4,127,i*12+4},"b8935f",3) end
        else
            p:ellipse({38,20,90,60},"fff0b8")
            p:rectangle({60,0,68,26},"6b3d22")
        end
        for _,x in ipairs{0,60,120} do p:rectangle({x,0,x+7,207},"3a2a2c") end
        for _,y in ipairs{0,66,200} do p:rectangle({0,y,127,y+7},"3a2a2c") end
        maps["lit"..j] = p:grain(3)
    end
    local q = d.page(128,208,"1c2740")
    q:polygon({{0,60},{127,10},{127,70},{0,130}},"2b3a5a")
    q:polygon({{0,150},{127,100},{127,118},{0,170}},"26344f")
    for _,x in ipairs{0,60,120} do q:rectangle({x,0,x+7,207},"4a4656") end
    for _,y in ipairs{0,66,200} do q:rectangle({0,y,127,y+7},"4a4656") end
    maps.unlit = q:grain(3)
    local l = d.page(256,512,"14131c")
    for _,b in ipairs{{26,24,120,236},{136,24,230,236},{26,266,120,484},{136,266,230,484}} do
        l:rectangle(b,"1b1a26","34323f",4)
        l:line({b[1]+9,b[4]-9,b[1]+9,b[2]+9,b[3]-9,b[2]+9},"4b4960",3)
        l:line({b[3]-9,b[2]+9,b[3]-9,b[4]-9,b[1]+9,b[4]-9},"0b0a10",3)
    end
    maps.leaf = l:grain(3)
    local w = d.page(128,256,"ffca70")
    for i=0,31 do
        local t = i/31
        w:rectangle({0,i*8,127,i*8+8},string.format("%02x%02x%02x",math.floor(255-20*t),math.floor(214-70*t),math.floor(130-66*t)))
    end
    w:rectangle({14,90,46,150},"c98338","8d5524",3)
    w:rectangle({60,206,127,255},"a8652f")
    maps.within = w:grain(3)
end

--- A cast iron post at the curb. Its arm holds the lantern over the coupe's passenger window.
function street.lamp(m)
    local L = street.LANTERN
    m:part("post",function(m)
        m:ball({-1.86,3.16,-.72},.045,iron,"metal",8)
        m:lathe({-1.86,.12,-.72},{{0,.13,.13},{.07,.13,.13},{.10,.09,.09},{.50,.075,.075},{.56,.055,.055},{2.30,.040,.040},{2.36,.062,.062},{2.41,.040,.040},{3.02,.034,.034}},iron,"metal",12,.4)
    end)
    m:at({0,street.DROP,0},nil,function(m) m:part("lamppost",function(m)
        m:tube({{-1.86,3.08,-.72},{-1.80,3.34,-.67},{-1.58,3.50,-.46},{-1.24,3.50,-.24},{L[1],3.36,L[3]}},{.032,.029,.026,.024,.022},iron,"metal",8,.4)
        m:tube({{-1.86,2.86,-.72},{-1.70,3.02,-.58},{-1.62,3.20,-.50},{-1.70,3.32,-.57}},.013,iron,"metal",6,.4)
        m:tube({{L[1],3.36,L[3]},{L[1],3.26,L[3]}},.016,iron,"metal",8)
        m:lathe({L[1],3.10,L[3]},{{0,.200,.200},{.035,.190,.190},{.10,.090,.090},{.16,.035,.035},{.175,0,0}},iron,"metal",8,.4)
        for i=0,7 do
            local a = i*tau/8
            m:tube({{L[1]+.186*cos(a),3.10,L[3]+.186*sin(a)},{L[1]+.110*cos(a),2.80,L[3]+.110*sin(a)}},.008,iron,"metal",4)
        end
        m:lathe({L[1],2.765,L[3]},{{0,.02,.02},{.012,.085,.085},{.035,.118,.118},{.045,.112,.112}},iron,"metal",8,.4)
    end) end)
end

--- Glass for the lantern, then only a broken rim of it.
local function panes(m,whole)
    local L = street.LANTERN
    if whole then
        m:lathe({L[1],2.80,L[3]},{{0,.104,.104},{.30,.180,.180}},"ffffff","plaster",8,.4,60)
        m:ball({L[1],2.96,L[3]},{.06,.09,.06},"ffffff","plaster",8,.4,60)
        return
    end
    for i=0,7 do
        local a,b = i*tau/8,(i+1)*tau/8
        local h = .05+.07*((i*5)%3)
        m:quad({{L[1]+.106*cos(b),2.81,L[3]+.106*sin(b)},{L[1]+.106*cos(a),2.81,L[3]+.106*sin(a)},{L[1]+.118*cos((a+b)/2),2.81+h,L[3]+.118*sin((a+b)/2)},{L[1]+.112*cos(b),2.83,L[3]+.112*sin(b)}},"6f7f9c","grain")
    end
end

function street.glass(m,whole)
    m:at({0,street.DROP,0},nil,function(m) panes(m,whole) end)
end

--- Glass falling on the pavement after the shot.
function street.shards(m,t)
    if t<0 or t>30 then return end
    local L,random = street.LANTERN,rng(6262)
    for i=1,26 do
        local a,r,up = random:uniform(0,tau),random:uniform(.35,1.7),random:uniform(-.3,1.5)
        local s = t/30
        local at = vec(L[1]+r*s*cos(a),2.95+street.DROP+up*s-4.9*s*s,L[3]+r*s*sin(a))
        local size = random:uniform(.010,.026)
        if at[2]>.13 then
            m:at(at,rx(400*s*up+i*40)*ry(300*s+i*77),function(m)
                m:quad({{-size,-size,0},{size,-size,0},{0,size*1.4,0},{-size*.4,size*.5,0}},"ffe6a8","grain",nil,nil,t<9 and 64 or 30)
                m:quad({{size,-size,0},{-size,-size,0},{-size*.4,size*.5,0},{0,size*1.4,0}},"ffe6a8","grain",nil,nil,t<9 and 64 or 30)
            end)
        end
    end
end

local function window(m,x,y,kind,board)
    m:box({x,y,.03},{1.10,1.68,.08},"8d8794","plaster")
    if kind then
        m:quad({{x-.45,y-.73,.076},{x+.45,y-.73,.076},{x+.45,y+.73,.076},{x-.45,y+.73,.076}},"ffffff","lit"..kind,nil,nil,61)
    else
        m:quad({{x-.45,y-.73,.076},{x+.45,y-.73,.076},{x+.45,y+.73,.076},{x-.45,y+.73,.076}},"ffffff","unlit",nil,nil,62)
    end
    m:box({x,y-.88,.09},{1.26,.08,.22},"9b95a0","plaster")
    for _,k in ipairs{-1,1} do
        m:box({x+k*.80,y,.055},{.46,1.62,.05},board,"elm")
        for i=-4,4 do m:box({x+k*.80,y+i*.165,.085},{.38,.045,.02},board,"elm") end
    end
end

--- One old house, its front on Z = 0 and facing +Z. The black door's house keeps its ground floor shut.
local function house(m,i,special)
    local w = 5.2
    local floors = 2+(i*7)%3
    local h = 3.0+2.55*floors
    local wall = special and "a8a093" or walls[i%8+1]
    local board = boards[(i*3)%5+1]
    if special then
        local e = w/2-.53
        for _,k in ipairs{-1,1} do
            local x0,x1 = k<0 and -w/2 or .53,k<0 and -.53 or w/2
            m:quad({{x0,0,0},{x1,0,0},{x1,h,0},{x0,h,0}},wall,"plaster",{2*e/w,h/2.6})
        end
        m:quad({{-.53,2.30,0},{.53,2.30,0},{.53,h,0},{-.53,h,0}},wall,"plaster",{2.12/w,(h-2.30)/2.6})
    else
        m:quad({{-w/2,0,0},{w/2,0,0},{w/2,h,0},{-w/2,h,0}},wall,"plaster",{2,h/2.6})
    end
    if special then
        for _,k in ipairs{-1,1} do
            m:box({k*(w/4+.265),.30,.04},{w/2-.53,.60,.10},"6d6877","plaster")
        end
    else
        m:box({0,.30,.04},{w,.60,.10},"6d6877","plaster")
    end
    m:box({0,2.86,.05},{w,.14,.14},"8d8794","plaster")
    m:box({0,h,.10},{w,.26,.36},"77707f","plaster")
    m:box({0,h+.45,-.30},{w,.80,.30},"3b3547","rib")
    for row=1,floors do
        for k=-1,1 do
            local pick = (i*5+row*3+k*2+i*row)%7
            window(m,k*1.68,.42+2.62*row+1.05,pick<2 and (pick+i)%3 or nil,board)
        end
    end
    if special then
        for _,k in ipairs{-1,1} do window(m,k*1.75,1.62,nil,board) end
    else
        local at = (i%2==0) and -1.6 or 1.6
        m:box({at,1.12,.03},{1.15,2.24,.10},"8d8794","plaster")
        m:box({at,1.08,.07},{.92,2.10,.07},board,"elm")
        m:box({at,.10,.24},{1.3,.20,.40},"6d6877","plaster")
        window(m,-at*.15,1.62,(i%3==0) and 1 or nil,board)
        window(m,-at*1.1,1.62,nil,board)
    end
end

--- The warm hall behind the black door, with a runner on the floor and a row of coats.
local function hall(m)
    local deep,wide = -2.6,.80
    m:quad({{-wide,.20,.02},{wide,.20,.02},{wide,.20,deep},{-wide,.20,deep}},"7a4526","elm",{2,3},nil,68)
    m:quad({{-.34,.205,.02},{.34,.205,.02},{.34,.205,deep},{-.34,.205,deep}},"9c3230","cloth",{1,4},nil,68)
    m:quad({{-wide,.20,.0},{-wide,.20,deep},{-wide,2.60,deep},{-wide,2.60,.0}},"d9964a","plaster",{2,2},nil,68)
    m:quad({{wide,.20,deep},{wide,.20,.0},{wide,2.60,.0},{wide,2.60,deep}},"c98540","plaster",{2,2},nil,68)
    m:quad({{-wide,2.60,deep},{wide,2.60,deep},{wide,2.60,.0},{-wide,2.60,.0}},"b87a3e","plaster",{1,2},nil,68)
    m:quad({{-wide,.20,deep},{wide,.20,deep},{wide,2.60,deep},{-wide,2.60,deep}},"ffffff","within",nil,nil,68)
    m:box({wide-.03,1.86,-1.2},{.05,.07,1.7},"6b3d22","elm",1,68)
    for i,c in ipairs{"5b2f33","34415e","4c4a35"} do
        m:box({wide-.13,1.38,-.62-.40*i},{.17,.92,.30},c,"cloth",1,68)
    end
    m:ball({0,2.36,-1.25},{.13,.09,.13},"fff0b8","flat",12,.6,68)
end

--- The doorway everybody is watching, without its leaf.
local function doorway(m)
    for i=0,1 do m:box({0,.05+.10*i,.34-.13*i},{1.7,.10,.52-.12*i},"7c7686","plaster") end
    for _,k in ipairs{-1,1} do
        m:box({k*.63,1.42,.08},{.20,2.42,.20},"cfc6b4","plaster")
        m:box({k*.63,2.66,.09},{.27,.10,.25},"dcd3c0","plaster")
    end
    m:box({0,2.78,.09},{1.62,.18,.25},"dcd3c0","plaster")
    hall(m)
    m:box({0,2.31,.10},{1.07,.06,.10},"cfc6b4","plaster")
    m:quad({{-.52,2.34,.05},{.52,2.34,.05},{.52,2.66,.05},{-.52,2.66,.05}},"ffffff","within",{1,.4},nil,68)
    for i=-1,1 do m:box({i*.26,2.50,.07},{.022,.32,.03},"2a2733","elm") end
    m:tube({{.88,2.16,.06},{.88,2.20,.20},{.88,2.16,.30},{.88,2.08,.31}},.012,iron,"metal",6)
    m:lathe({.88,1.86,.31},{{0,.095,.095},{.012,.090,.090},{.05,.066,.066},{.13,.055,.055},{.17,.034,.034},{.185,0,0}},brass,"metal",16,.8,69)
    m:ball({.88,1.852,.31},.022,brass,"metal",8,.8,69)
    m:tube({{.88,1.85,.31},{.884,1.62,.315}},.005,"c9b48b","cloth",5)
    m:ball({.884,1.60,.315},.017,"8d3b32","cloth",6)
end

function street.place(side,z)
    if side<0 then return vec(street.WALL,.12,z),ry(90) end
    return vec(street.ACROSS,.12,z),ry(-90)
end

--- Draw the black door at an angle in degrees. A positive angle opens it inwards.
function street.leaf(m,angle)
    local at,turn = street.place(1,street.DOOR[3])
    m:at(at,turn,function(m)
        m:at({street.HINGE,.20,.055},ry(angle),function(m)
            m:box({.49,1.04,0},{.98,2.08,.045},"15141d","elm")
            m:quad({{.01,.01,.0235},{.97,.01,.0235},{.97,2.07,.0235},{.01,2.07,.0235}},"ffffff","leaf",nil,nil,69)
            m:ball({.87,1.00,.055},.034,brass,"metal",12,.8,69)
            m:box({.49,1.12,.028},{.26,.05,.012},brass,"metal",1,69)
        end)
    end)
end

function street.build(m)
    m:quad({{street.CURB,0,30},{street.FAR,0,30},{street.FAR,0,-26},{street.CURB,0,-26}},"ffffff","cobbles",{4,34})
    m:box({(street.WALL+street.CURB)/2,.06,2},{street.CURB-street.WALL,.12,56},"7f7a8a","plaster",.6)
    m:box({(street.FAR+street.ACROSS)/2,.06,2},{street.ACROSS-street.FAR,.12,56},"7f7a8a","plaster",.6)
    m:box({street.CURB-.07,.062,2},{.14,.128,56},"a29cab","plaster")
    m:box({street.FAR+.07,.062,2},{.14,.128,56},"a29cab","plaster")
    for j=-20,24 do
        m:box({(street.WALL+street.CURB)/2,.1205,j*1.25+2},{street.CURB-street.WALL,.002,.016},"58536a","grain")
        m:box({(street.FAR+street.ACROSS)/2,.1205,j*1.25+2},{street.ACROSS-street.FAR,.002,.016},"58536a","grain")
    end
    for k=-5,4 do
        local at,turn = street.place(-1,.7+5.2*k)
        m:at(at,turn,function(m) house(m,k+9) end)
    end
    for k=-5,5 do
        local at,turn = street.place(1,street.DOOR[3]+5.2*k)
        m:at(at,turn,function(m)
            house(m,k+14,k==0)
            if k==0 then doorway(m) end
        end)
    end
    for k=-2,2 do
        m:at({1.6+5.2*k,0,30},ry(180),function(m) house(m,k+23) end)
        m:at({1.6+5.2*k,0,-26},ry(0),function(m) house(m,k+31) end)
    end
    local random = rng(6233)
    for _=1,70 do
        local a,e = random:uniform(0,tau),random:uniform(.30,1.2)
        local at = vec(70*cos(e)*cos(a),70*sin(e),70*cos(e)*sin(a))
        m:ball(at,random:uniform(.05,.11),"dfe6ff","flat",4,.3,-1)
    end
    street.lamp(m)
end

return street
