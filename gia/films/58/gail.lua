--- A life size blow-up doll. The spy and the real one are both this figure in the same clothes.
local d = require("house.drawing")
local g = require("house.guest")
local gail = {}
local sides = {{1,"L"},{-1,"R"}}
local SKIN,HAIR,KNIT,EDGE,STRAW,RIBBON,SHOE,BAG = "f4b697","c2492c","2f9c93","237a75","f1d08a","2b8a86","cf2436","8f1f34"
local SEAM,GOLD = "d98468","e8b040"
local VINYL,GLOSS,CLOTH,WOOL,WEAVE,PATENT,METAL = 70,71,72,73,74,75,76
local PALM = 5            -- the studio finds a hand by this number, so each vinyl hand has a slightly smaller core of it inside
local function core(list)
    local inner = {}
    for i,v in ipairs(list) do inner[i] = {v[1],v[2],v[3]*.92,v[4]*.92} end
    return inner
end
gail.SKIN,gail.VINYL,gail.PATENT,gail.METAL,gail.CLOTH,gail.WOOL = SKIN,VINYL,PATENT,METAL,CLOTH,WOOL

------------------------------------------------------------------ paint

local LOW,HIGH = -.150,.134
local W,H = 1536,768

--- Where a spot on the front of the head falls on the painted sheet.
local function spot(x,y)
    return W*(.5+x/(2*pi*.107)),H*(1-(y-LOW)/(HIGH-LOW))
end

local function blend(a,b,u)
    local p,q = col(a),col(b)
    local c = mix(p,q,u)*255
    return string.format("%02x%02x%02x",math.floor(c[1]+.5),math.floor(c[2]+.5),math.floor(c[3]+.5))
end

--- A closed shape through points given in metres on the head.
local function patch(page,points,ink)
    local list = {}
    for i,p in ipairs(points) do
        local x,y = spot(p[1],p[2])
        list[i] = {x,y}
    end
    page:polygon(list,ink)
end

local function oval(page,x,y,w,h,ink)
    local a,b = spot(x,y)
    local rx,ry = w*W/(2*pi*.107),h*H/(HIGH-LOW)
    page:ellipse({a-rx,b-ry,a+rx,b+ry},ink)
end

--- A band that follows a curve and swells in the middle.
local function stroke(page,curve,width,ink)
    local top,low = {},{}
    for i=0,24 do
        local u = i/24
        local x,y = curve(u)
        local w = width*(.18+.82*sin(pi*u)^.7)
        top[#top+1] = {x,y+w*.5}
        table.insert(low,1,{x,y-w*.5})
    end
    for _,p in ipairs(low) do top[#top+1] = p end
    patch(page,top,ink)
end

local function face(random)
    local p = d.page(W,H,SKIN)
    for i=0,11 do
        local u = i/11
        for _,s in ipairs{-1,1} do oval(p,s*.066,-.036,.031*(1-.8*u),.024*(1-.8*u),blend(SKIN,"ee6f73",.62*u^1.3)) end
    end
    for _,s in ipairs{-1,1} do
        local x,y = s*.043,.006
        for i=0,7 do
            local u = i/7
            oval(p,x+s*.002,y+.010,.030-.003*u,.026-.003*u,blend(SKIN,"6fb7c4",.75*u))
        end
        oval(p,x,y,.0262,.0212,"2a1820")
        oval(p,x,y-.0012,.0243,.0188,"fffaf0")
        oval(p,x-s*.001,y-.0002,.0148,.0168,"1c5c74")
        oval(p,x-s*.001,y-.0004,.0130,.0149,"2f9ab0")
        oval(p,x-s*.001,y-.0036,.0092,.0098,"6fd0d6")
        oval(p,x-s*.001,y,.0070,.0084,"120d14")
        oval(p,x-.0050,y+.0066,.0040,.0042,"ffffff")
        oval(p,x+.0052,y-.0062,.0020,.0021,"ffffff")
        stroke(p,function(u) return x+(u-.5)*.060,y+.0145+.0085*sin(pi*u)-.004*(u-.5)*0 end,.0092,"1d1119")
        for i=0,3 do
            local u = .62+.13*i
            local bx,by = x+s*(u-.5)*.058,y+.0165+.0075*sin(pi*u)
            patch(p,{{bx-s*.0022,by-.001},{bx+s*.0022,by-.002},{bx+s*(.0065+.0032*i),by+.0125-.0018*i}},"1d1119")
        end
        for i=0,2 do
            local bx = x+s*(.004+.007*i)
            patch(p,{{bx-.0011,y-.019+.0015*i},{bx+.0011,y-.019+.0015*i},{bx+s*.0030,y-.0255+.002*i}},"4a2a30")
        end
        stroke(p,function(u) return x+s*(u-.42)*.056,y+.0405+.0085*sin(pi*(.15+.75*u)) end,.0052,"8d3a24")
    end
    -- A small closed smile that ends in 2 dimples.
    patch(p,{{-.0215,-.0655},{-.0105,-.0590},{-.0040,-.0572},{0,-.0592},{.0040,-.0572},{.0105,-.0590},{.0215,-.0655},{.0090,-.0668},{0,-.0675},{-.0090,-.0668}},"d9233c")
    patch(p,{{-.0200,-.0658},{-.0090,-.0668},{0,-.0675},{.0090,-.0668},{.0200,-.0658},{.0125,-.0752},{.0050,-.0786},{-.0050,-.0786},{-.0125,-.0752}},"e8384d")
    stroke(p,function(u) local t = 2*u-1 return .0262*t,-.0676+.0062*t*t end,.0021,"7d0f24")
    oval(p,-.004,-.0728,.0052,.0016,"f98d92")
    for _,s in ipairs{-1,1} do oval(p,s*.0272,-.0612,.0021,.0024,"b04a44") end
    for _,s in ipairs{-1,1} do oval(p,s*.0052,-.0372,.0021,.0014,"c5735f") end
    return p:grain(5,.018)
end

local function flower(page,random,x,y,r,petal,heart,turn)
    for k=0,4 do
        local a = turn+k*2*pi/5
        local px,py = x+r*.62*math.cos(a),y+r*.62*math.sin(a)
        page:ellipse({px-r*.50,py-r*.50,px+r*.50,py+r*.50},petal)
    end
    page:ellipse({x-r*.30,y-r*.30,x+r*.30,y+r*.30},heart)
end

--- Big red and yellow flowers on cream. The pattern repeats without a visible edge.
local function print(random)
    local p = d.page(512,512,"fbeed2")
    local spots = {{90,96,50,"d92f3f","ffd15c",.2},{330,70,34,"f2a02c","8d2f22",.9},{236,226,56,"d92f3f","ffd15c",1.1},{440,250,40,"3f7fb0","fff1c9",.4},
        {86,330,38,"3f7fb0","fff1c9",.7},{330,400,52,"d92f3f","ffd15c",.5},{180,444,32,"f2a02c","8d2f22",.1},{470,452,30,"f2a02c","8d2f22",.6}}
    for _,s in ipairs(spots) do
        for _,dx in ipairs{-512,0,512} do for _,dy in ipairs{-512,0,512} do
            local x,y,r = s[1]+dx,s[2]+dy,s[3]
            if x>-90 and x<602 and y>-90 and y<602 then
                for _,a in ipairs{s[6]+.5,s[6]+2.6,s[6]+4.4} do
                    local lx,ly = x+r*1.30*math.cos(a),y+r*1.30*math.sin(a)
                    local nx,ny = -math.sin(a)*r*.24,math.cos(a)*r*.24
                    p:polygon({{x+r*.7*math.cos(a),y+r*.7*math.sin(a)},{lx+nx-r*.2*math.cos(a),ly+ny-r*.2*math.sin(a)},{lx+r*.34*math.cos(a),ly+r*.34*math.sin(a)},{lx-nx-r*.2*math.cos(a),ly-ny-r*.2*math.sin(a)}},"4d7d3a")
                end
                flower(p,random,x,y,r,s[4],s[5],s[6])
            end
        end end
    end
    return p:grain(11,.05)
end

--- Knitted ribs for the cardigan and a basket weave for the hat.
local function knit()
    local p = d.page(256,256,"f2f2f2")
    for i=0,15 do
        p:rectangle({i*16,0,i*16+5,255},"b9b9b9")
        for j=0,31 do p:line({i*16+6,j*8+4,i*16+11,j*8},"d3d3d3",2) p:line({i*16+11,j*8,i*16+15,j*8+4},"cdcdcd",2) end
    end
    return p:grain(12,.05)
end

local function weave()
    local p = d.page(256,256,"f4f4f4")
    for i=0,15 do for j=0,15 do
        if (i+j)%2==0 then p:rectangle({i*16+1,j*16+4,i*16+15,j*16+12},"cfcfcf") else p:rectangle({i*16+4,j*16+1,i*16+12,j*16+15},"dedede") end
    end end
    return p:grain(13,.05)
end

function gail.paint(id)
    local random = rng(5801)
    return {face=face(random),print=print(random),knit=knit(),weave=weave()}
end

function gail.cast(id,maps)
    return {id=id, fit={adapter="women",seed=5801}, face=maps.face, print=maps.print, knit=maps.knit, weave=maps.weave}
end

------------------------------------------------------------------ pose

function gail.pose(row,f)
    return g.pose(row,f)
end

------------------------------------------------------------------ vinyl

--- A flat welded edge along both sides of an inflated piece.
local function weld(m,line,radii,across,wide,ink)
    for _,s in ipairs{-1,1} do
        local edge,bead = {},{}
        for i=1,#line do
            edge[i] = line[i]+across*s*(radii[i]+wide*.35)
            bead[i] = wide*.62
        end
        m:tube(edge,bead,ink or SEAM,"flat",8,.8,VINYL)
    end
end
gail.weld = weld

--- One hand from the joints of the pose, with fat fingers that pinch at every joint.
function gail.hand(m,p,side,s)
    local P = p.P
    local w = P["wrist."..side]
    local function at(name) return mix(w,P[name.."."..side],.84) end
    local knuckle = (at("finger2-1")+at("finger3-1")+at("finger4-1")+at("finger5-1"))*.25
    local fwd,palm = d.hand_axes(p,side)
    local across = norm(cross(fwd,palm))
    local wide = length(at("finger2-1")-at("finger5-1"))*.5+.013
    local shell = {{w-fwd*.012,columns(across,fwd,palm).T,.024,.022},{w+fwd*.012,columns(across,fwd,palm).T,.030,.022},{mix(w,knuckle,.55),columns(across,fwd,palm).T,wide,.021},
        {knuckle,columns(across,fwd,palm).T,wide*1.02,.018},{knuckle+fwd*.012,columns(across,fwd,palm).T,wide*.86,.013}}
    m:hoops(shell,SKIN,"flat",14,.9,VINYL)
    m:hoops(core(shell),SKIN,"flesh",14,.9,PALM)
    for n=1,5 do
        local a,b,c = at("finger"..n.."-1"),at("finger"..n.."-2"),at("finger"..n.."-3")
        local tip = c+(c-b)*.92
        local r = n==1 and .0148 or n==5 and .0118 or .0134
        m:tube({a,mix(a,b,.5),b,mix(b,c,.5),c,mix(c,tip,.6),tip},{r*.92,r*1.06,r*.80,r*1.02,r*.80,r*.96,r*.42},SKIN,"flat",9,.9,VINYL)
    end
end

--- The hand he holds. The air has nowhere to go, so it bulges out on both sides of his fist.
function gail.squeezed(m,p,side)
    local w = p.P["wrist."..side]
    local h,palm = d.hand_axes(p,side)
    local across = norm(cross(h,palm))
    local turn = columns(across,h,palm).T
    local s = side=="L" and 1 or -1
    local press = p.press or 0
    local list = {}
    for i,v in ipairs{{-.014,.024,.022},{.002,.029,.024},{.018,.036,.027},{.034,.034,.026},{.048,.027,.024},{.070,.025,.0235},{.092,.027,.024},{.104,.037,.028},{.116,.044,.030},{.130,.043,.028},{.140,.034,.021},{.147,.019,.012},{.150,.002,.002}} do
        local swell = 1+press*(i<5 and .05 or i<7 and -.10 or .15)
        list[i] = {w+h*v[1],turn,v[2]*swell,v[3]*swell}
    end
    m:hoops(list,SKIN,"flat",18,.9,VINYL)
    m:hoops(core(list),SKIN,"flesh",18,.9,PALM)
    for i,v in ipairs{{-.0305,-.34,.052,.0128},{-.0105,-.12,.060,.0140},{.0105,.10,.058,.0138},{.0300,.32,.048,.0125}} do
        local a = w+h*(.130+.004*press)+across*v[1]*(1+.12*press)
        local dir = norm(h+across*v[2]*(1+.45*press)+palm*(.22-.30*press))
        local r = v[4]*(1+.09*press)
        m:tube({a,a+dir*v[3]*.28,a+dir*v[3]*.50,a+dir*v[3]*.78,a+dir*v[3]},{r*.92,r*1.10,r*.90,r*1.04,r*.45},SKIN,"flat",10,.9,VINYL)
    end
    local root = w+h*.096+across*(-s*.030)
    local out = norm(across*(-s*.90)+h*(.70-.35*press)+palm*.20)
    m:tube({root,root+out*.022,root+out*.040,root+out*.053,root+out*.061},{.015,.0168,.0156,.0122,.0050},SKIN,"flat",10,.9,VINYL)
end

--- The head is one balloon with the face printed on it, welded to a moulded head of hair.
local rows = {{-.150,.041},{-.136,.052},{-.122,.071},{-.104,.088},{-.082,.100},{-.054,.107},{-.022,.110},{.014,.110},{.050,.107},{.080,.097},{.104,.079},{.121,.053},{.131,.026},{.134,0}}
local function head(m,actor,p,hat)
    local list,v = {},{}
    for i,r in ipairs(rows) do list[i],v[i] = {r[1],r[2],r[2]*.985,0,.004},(r[1]-LOW)/(HIGH-LOW) end
    m:lathe({0,0,0},list,"ffffff",actor.face,40,.95,VINYL,nil,nil,v,pi)
    m:ball({0,-.0245,.1105},{.0105,.0095,.0085},lit(SKIN,1.03),"flat",10,.95,VINYL)
    -- The edge where the front half meets the back half.
    local edge,bead = {},{}
    for i=9,1,-1 do edge[#edge+1],bead[#bead+1] = {-(rows[i][2]+.002),rows[i][1],.010},.0052 end
    for i=1,9 do edge[#edge+1],bead[#bead+1] = {rows[i][2]+.002,rows[i][1],.010},.0052 end
    m:tube(edge,bead,SEAM,"flat",8,.8,VINYL)
    -- Hair, moulded in 1 piece. A fringe, 2 full sides that flip out and a round back.
    m:lathe({0,.004,-.012},{{-.118,.072,.060,0,-.030},{-.098,.098,.082,0,-.028},{-.060,.108,.094,0,-.022},{0,.117,.104,0,-.016},{.050,.117,.110,0,-.008},{.088,.104,.104,0,0},{.116,.078,.082,0,0},{.134,.044,.048,0,0},{.141,0,0,0,0}},HAIR,"flat",28,.9,GLOSS)
    for _,s in ipairs{-1,1} do
        m:tube({{s*.040,.112,.066},{s*.082,.078,.066},{s*.108,.030,.044},{s*.113,-.030,.030},{s*.108,-.082,.030},{s*.120,-.118,.040},{s*.142,-.128,.048}},{.024,.031,.030,.029,.030,.027,.010},HAIR,"flat",12,.9,GLOSS)
        m:tube({{s*.030,.118,.058},{s*.072,.090,.076},{s*.098,.048,.066},{s*.108,.004,.054}},{.018,.022,.019,.006},"d85f38","flat",10,.9,GLOSS)
    end
    for i,x in ipairs{-.050,-.024,.004,.032,.056} do
        m:tube({{x*.55,.124,.052},{x*.86,.106,.090},{x*1.05,.074,.104},{x*1.12,.052,.104}},{.014,.018,.016,.004},i%2==0 and "d85f38" or HAIR,"flat",9,.9,GLOSS)
    end
    -- The valve sits low on the side of her neck.
    m:at({-.047,-.140,.030},rz(62)*rx(18),function()
        m:lathe({0,0,0},{{-.004,.0125,.0125},{.003,.0125,.0125},{.005,.0095,.0095},{.009,.0085,.0085},{.0105,.006,.006},{.0105,0,0}},"fff3e2","flat",14,.7,VINYL)
    end)
end

function gail.hat(m,actor)
    m:at({0,.070,-.012},rx(-13)*rz(3),function()
        local brim = {}
        m:lathe({0,0,0},{{-.004,.108,.108},{-.007,.150,.150},{-.018,.196,.200},{-.030,.226,.232},{-.026,.229,.235},{-.012,.198,.202},{.002,.150,.150},{.006,.112,.112}},STRAW,actor.weave,40,.8,WEAVE,{26,3})
        m:lathe({0,0,0},{{-.004,.110,.112},{.030,.111,.113},{.066,.104,.106},{.090,.084,.086},{.100,.048,.050},{.102,0,0}},STRAW,actor.weave,32,.85,WEAVE,{16,4})
        m:lathe({0,0,0},{{.004,.1135,.1155},{.030,.1140,.1160},{.034,.1115,.1135}},RIBBON,"cloth",32,.6,CLOTH,{8,1})
        m:at({-.088,.024,.076},ry(-49),function()
            for k=0,4 do
                local a = .3+k*2*pi/5
                m:ball({.020*sin(a),.020*cos(a),.004},{.0165,.0165,.0065},"d92f3f","cloth",9,.7,CLOTH)
            end
            m:ball({0,0,.011},{.010,.010,.007},"ffd15c","cloth",9,.7,CLOTH)
        end)
    end)
end

--- How far one foot has left the other, from 0 to 1, and which leg went up.
local function raised(p)
    local a,b = p.P["foot.R"],p.P["foot.L"]
    local u = clip((length(a-b)-.34)/.36,0,1)
    return u*u*(3-2*u),a[2]>b[2] and "R" or "L"
end

function gail.build(m,actor,p)
    if p.flat then m:at(p.flat.pos,p.flat.rot,function() gail.flat(m,actor) end) return end
    m:at(p.H,p.R.head,function() head(m,actor,p) end)
    local neck = p.P.neck01
    local up = p.R.head*vec(0,-.140,.004)+p.H
    m:tube({p.S+p.C*vec(0,.010,.030),mix(p.S+p.C*vec(0,.04,.036),up,.5),up,mix(up,p.H,.12)},{.056,.043,.047,.046},SKIN,"flat",18,.9,VINYL)
    weld(m,{p.S+p.C*vec(0,.045,.034),mix(p.S+p.C*vec(0,.045,.036),up,.55),up},{.045,.043,.046},p.C:col(1),.007)
    local pull = raised(p)
    for _,v in ipairs(sides) do
        local s,side = v[1],v[2]
        local el,w = p.P["lowerarm01."..side],p.P["wrist."..side]
        local out = norm(cross(w-el,p.C*vec(0,0,1)))
        local line = {mix(el,w,.24),mix(el,w,.42),mix(el,w,.62),mix(el,w,.82),mix(el,w,.95),w}
        local fat = {.044,.0475,.0455,.0385,.0285,.0245}
        m:tube(line,fat,SKIN,"flat",16,.9,VINYL)
        local fwd,palm = d.hand_axes(p,side)
        weld(m,line,fat,norm(cross(w-el,palm)),.0075)
        if p.squeeze==side then gail.squeezed(m,p,side) else gail.hand(m,p,side,s) end
        local ankle,knee = p.P["foot."..side],p.P["lowerleg01."..side]
        local shin = {mix(knee,ankle,.30*(1-pull)),mix(knee,ankle,.55),mix(knee,ankle,.80),mix(knee,ankle,.95),ankle+vec(0,-.018,0)}
        local calf = {.062,.060,.046,.036,.036}
        m:tube(shin,calf,SKIN,"flat",16,.9,VINYL)
        weld(m,shin,calf,norm(cross(ankle-knee,p.R["foot."..side]*vec(0,0,1))),.0075)
    end
end

------------------------------------------------------------------ clothes

--- The same loop with its points spread evenly, so the print on it isn't smeared where the cloth is long.
local function even(at,count)
    local many = 4*count
    local far,points = {0},{at(0)}
    for i=1,many do
        points[i+1] = at(2*pi*i/many)
        far[i+1] = far[i]+length(points[i+1]-points[i])
    end
    local list,j = {},1
    for i=0,count-1 do
        local want = far[many+1]*i/count
        while far[j+1]<want do j = j+1 end
        list[i+1] = mix(points[j],points[j+1],(want-far[j])/math.max(1e-9,far[j+1]-far[j]))
    end
    return list
end

--- The outline round 2 legs at the same height, as one loop of cloth. `ra` and `rb` are its size at each leg.
local function loop(a,b,up,ra,rb,deep,count,wave,phase,pull)
    local across = b-a
    across = across-up*dot(across,up)
    if length(across)<.02 then across = vec(1,0,0)-up*up[1] end
    across = norm(across)
    local out = cross(up,across)
    local function at(t)
        local c,s = math.cos(t),math.sin(t)
        local k = 1+wave*math.cos(9*t+phase)
        return mix(a,b,.5+.5*clip(3.2*c,-1,1))+across*(c*(c>0 and rb or ra)*k)+out*(s*deep*k)
    end
    local ring = {}
    for i=0,count-1 do ring[i+1] = at(2*pi*i/count) end
    if pull>0 then
        for i,v in ipairs(even(at,count)) do ring[i] = mix(ring[i],v,pull) end
    end
    return ring
end

--- A patent pump. The ankle is the origin, the toe points along +Z and the floor is .092 below.
function gail.heel(m)
    m:tube({{0,.012,-.004},{0,-.020,.006},{0,-.040,.040},{0,-.054,.072}},{.035,.034,.031,.027},SKIN,"flat",14,.9,VINYL)
    m:hoops({{{0,-.012,-.030},rx(4),.029,.022},{{0,-.030,-.026},rx(8),.035,.032},{{0,-.044,-.020},rx(12),.033,.034}},SHOE,"flat",16,.9,PATENT)
    m:ball({0,-.066,.092},{.040,.0225,.058},SHOE,"flat",16,.9,PATENT)
    m:tube({{0,-.040,-.030},{0,-.050,.008},{0,-.066,.050},{0,-.072,.090}},{.031,.026,.028,.030},SHOE,"flat",12,.9,PATENT)
    m:tube({{0,-.044,-.044},{0,-.066,-.050},{0,-.092,-.052}},{.019,.0095,.0078},SHOE,"flat",10,.8,PATENT)
    m:ball({0,-.050,.052},{.017,.010,.008},"ffd15c","flat",10,.8,METAL)
end

--- A big frame bag with a gold clasp. The top of the strap is the origin. `open` turns the lid side out.
function gail.bag(m,open)
    open = open or 0
    local w,h,z = .150,.205,.062
    m:at({0,-.250,0},ry(0),function()
        local shell = {}
        for i,v in ipairs{{-h,.80,.62},{-h+.018,1,1},{-h*.55,1.08,1.12},{-h*.15,.98,.82},{0,.86,.44}} do
            shell[i] = {vec(0,v[1],0),ry(0),w*v[2],z*v[3]}
        end
        m:hoops(shell,BAG,"flat",28,.8,PATENT)
        for _,s in ipairs{-1,1} do
            m:at({0,-.004,s*.020*(1-open)},rx(-s*62*open),function()
                m:tube({{-w*.86,0,0},{-w*.80,.018,0},{0,.024,0},{w*.80,.018,0},{w*.86,0,0}},{.0085,.0095,.0095,.0095,.0085},GOLD,"flat",10,.8,METAL)
            end)
        end
        m:ball({-.013,.040,.004},{.0135,.0135,.0135},GOLD,"flat",12,.8,METAL)
        m:ball({.013,.040,-.004},{.0135,.0135,.0135},GOLD,"flat",12,.8,METAL)
    end)
    local strap = {}
    for i=0,14 do
        local t = pi*i/14
        strap[i+1] = {-w*.80*math.cos(t),-.246+.246*sin(t),0}
    end
    m:tube(strap,.0085,BAG,"flat",10,.8,PATENT)
    for _,s in ipairs{-1,1} do m:ball({s*w*.80,-.240,0},{.013,.016,.013},GOLD,"flat",10,.8,METAL) end
end

--- Cloth hangs straight between hip and ankle until the leg really bends.
local function hung(hip,knee,ankle,t)
    local bent = t<1 and mix(hip,knee,t) or mix(knee,ankle,t-1)
    local span = length(knee-hip)/(length(knee-hip)+length(ankle-knee))
    local u = t<1 and t*span or span+(t-1)*(1-span)
    local straight = mix(hip,ankle,u)
    local off = length(knee-mix(hip,ankle,span))
    local w = clip((off-.10)/.10,0,1)
    return mix(straight,bent,w*w*(3-2*w))
end

function gail.dress(m,actor,p)
    if p.flat then return end
    local P,C,S = p.P,p.C,p.S
    local R = p.R.root
    local hip = P.root+R*vec(0,.030,.030)
    local waist = mix(hip,S,.42)+C*vec(0,0,.020)
    local count = 32
    -- When a leg goes up the hem slides back to its knee and hangs from there, in front of the other knee.
    local pull,high = raised(p)
    local function leg(side,t)
        local far = clip(t/1.76,0,1.03)
        local at = hung(P["upperleg01."..side],P["lowerleg01."..side],P["foot."..side],t-pull*(side==high and .60 or .76)*far^1.5)
        return side==high and at or at+R*vec(0,0,.105*pull*far*far)
    end
    local steps = {{.05,.112,.150},{.30,.118,.160},{.60,.120,.156},{.92,.126,.154},{1.12,.134,.158},{1.36,.146,.168},{1.60,.158,.180},{1.76,.164,.186}}
    local function ring(t,r,deep)
        local a,b = leg("R",t),leg("L",t)
        local up = norm((leg("R",math.max(0,t-.12))+leg("L",math.max(0,t-.12)))-(leg("R",t+.10)+leg("L",t+.10)))
        if pull==0 then return loop(a,b,up,r,r,deep,count,.030*math.min(1,t),.8,0) end
        up = norm(mix(up,R*vec(0,0,-1),pull))
        local tight,loose = mix(r,.092,pull),mix(r,.115,pull)
        return loop(a,b,up,high=="R" and tight or loose,high=="R" and loose or tight,mix(deep,.125,pull),count,.030*math.min(1,t),.8,pull)
    end
    local rings = {}
    for i=#steps,1,-1 do rings[#rings+1] = ring(steps[i][1],steps[i][2],steps[i][3]) end
    local function hoop(o,rot,w,h)
        local list = {}
        for i=0,count-1 do
            local t = 2*pi*i/count
            list[i+1] = o+rot*vec(w*math.cos(t),0,-h*math.sin(t))
        end
        return list
    end
    -- Where the thighs go forward she needs something to sit on.
    local top,low = hoop(hip+R*vec(0,.045,0),R,.176,.142),hoop(hip+R*vec(0,-.066,-.022),R,.188,.166)
    local first,seat = rings[#rings],{}
    local fold = clip(1.25*dot(norm(leg("R",.4)+leg("L",.4)-leg("R",0)-leg("L",0)),R*vec(0,0,1)),0,1)
    for i=1,count do seat[i] = mix(mix(first[i],top[i],.5),low[i],fold) end
    rings[#rings+1],rings[#rings+2],rings[#rings+3] = seat,top,hoop(waist,C,.140,.112)
    m:rings(rings,"ffffff",actor.print,.75,CLOTH,{3,2.4*10/9})
    local last = steps[#steps]
    m:rings({ring(last[1]+.04,last[2]*1.018,last[3]*1.018),ring(last[1]-.01,last[2]*1.012,last[3]*1.012)},"d92f3f","cloth",.6,CLOTH,{9,1})
    -- The cardigan, buttoned from the waist to the collar bone.
    local knitted = {
        hoop(hip+R*vec(0,.004,.004),R,.218,.184), hoop(hip+R*vec(0,.040,.004),R,.198,.164), hoop(waist,C,.158,.130),
        hoop(S+C*vec(0,-.190,.036),C,.168,.130), hoop(S+C*vec(0,-.120,.052),C,.176,.128), hoop(S+C*vec(0,-.040,.048),C,.174,.116),
        hoop(S+C*vec(0,.012,.040),C,.164,.100), hoop(S+C*vec(0,.040,.038),C,.110,.080), hoop(S+C*vec(0,.050,.040),C,.070,.064)}
    m:rings(knitted,KNIT,actor.knit,.8,WOOL,{5,3})
    m:rings({hoop(hip+R*vec(0,-.018,.004),R,.2215,.1875),hoop(hip+R*vec(0,.010,.004),R,.2185,.1845)},EDGE,actor.knit,.7,WOOL,{8,.4})
    m:rings({hoop(S+C*vec(0,.044,.040),C,.078,.071),hoop(S+C*vec(0,.060,.040),C,.066,.060)},"fff1da","cloth",.6,CLOTH,{6,1})
    local front = {{hip+R*vec(0,-.006,.004),R,.1895},{waist,C,.1335},{S+C*vec(0,-.190,.036),C,.1335},{S+C*vec(0,-.120,.052),C,.1315},{S+C*vec(0,-.040,.048),C,.1195},{S+C*vec(0,.026,.040),C,.0935}}
    local centre = {}
    for i,v in ipairs(front) do centre[i] = v[1]+v[2]*vec(0,0,v[3]) end
    for i=1,#centre-1 do
        local x = C*vec(.013,0,0)
        m:quad({centre[i]-x,centre[i]+x,centre[i+1]+x,centre[i+1]-x},EDGE,actor.knit,{.5,1},nil,WOOL)
    end
    for i=0,5 do
        local u = .35+i*(4.35/5)
        local k = math.min(#centre-1,1+math.floor(u))
        m:ball(mix(centre[k],centre[k+1],u-(k-1))+C*vec(0,0,.004),{.0115,.0115,.0070},"fff6e4","flat",10,.8,PATENT)
    end
    for _,v in ipairs(sides) do
        local s,side = v[1],v[2]
        local sh,el,w = P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        local cap = sh-C*vec(.012*s,.004,0)
        m:tube({sh-C*vec(.085*s,-.004,0),sh-C*vec(.050*s,-.010,0),cap,mix(sh,el,.14),mix(sh,el,.36),mix(sh,el,.72),el,mix(el,w,.18),mix(el,w,.34)},{.040,.056,.064,.065,.062,.057,.050,.055,.054},KNIT,actor.knit,18,.9,WOOL,{4,3})
        m:tube({mix(el,w,.325),mix(el,w,.385)},{.0585,.0575},EDGE,actor.knit,18,.6,WOOL,{6,.4})
        m:at(P["foot."..side],p.R["foot."..side],function() gail.heel(m) end)
    end
    if not p.bare then m:at(p.H,p.R.head,function() gail.hat(m,actor) end) end
    if p.bag then m:at(p.bag.pos,p.bag.rot or ry(0),function() gail.bag(m,p.bag.open) end) end
end

--- A seat belt over the cardigan. It takes the same way as Marv's, measured on her own front.
function gail.strap(m,p,side,pos,rot)
    local r = rot or ry(0)
    local rows = {{-.345,.158,.134,.024},{-.190,.170,.132,.036},{-.120,.178,.131,.052},{-.040,.176,.119,.048},{.012,.166,.103,.040},{.050,.112,.082,.038}}
    local function front(x,y)
        local a,c = rows[1],rows[2]
        for i=2,#rows do if y<=rows[i][1] then a,c = rows[i-1],rows[i] break end end
        local u = clip((y-a[1])/(c[1]-a[1]),0,1)
        local w,h,z = mix(a[2],c[2],u),mix(a[3],c[3],u),mix(a[4],c[4],u)
        return z+h*math.sqrt(math.max(.02,1-(x/w)^2))
    end
    local pts = {pos+r*vec(.174*side,.42,-.07)}
    for i=0,16 do
        local y = -.345+.355*i/16
        local x = side*(.106+.708*y)
        pts[#pts+1] = p.S+p.C*vec(x,y,front(x,y)+.012)
    end
    pts[#pts+1] = pos+r*vec(side*.522,.975,-.21)
    pts[#pts+1] = pos+r*vec(side*.54,.98,-.31)
    pts[#pts+1] = pos+r*vec(side*.805,1.067,-.52)
    for i=2,#pts do
        for _,v in ipairs{{0,.026,"202335"},{-.022,.0011,"595056"},{.022,.0011,"524757"}} do
            local function edge(dx) return r*vec(side*(dx+v[1])*.83,-(dx+v[1])*.57,v[1]~=0 and .0008 or 0) end
            local a,c = pts[i-1],pts[i]
            m:quad({a+edge(-v[2]),a+edge(v[2]),c+edge(v[2]),c+edge(-v[2])},v[3],"cloth",{.5,2},nil,56)
        end
    end
    m:box(pts[1],{.052,.07,.065},"5e3937","metal",1,57,nil,r)
end

------------------------------------------------------------------ what was in the bag

--- Gail without her air. The face lies on top, then the cardigan, the dress and the little valve.
function gail.flat(m,actor)
    local V = VINYL
    -- The dress and the cardigan are folded into a square, one layer on the other.
    for i,v in ipairs{{.150,.108,0},{.146,.104,.012},{.142,.102,.022}} do
        m:box({0,v[3]+.005,.030},{v[1]*2,.0095,v[2]*2},"ffffff",actor.print,2,CLOTH)
        m:tube({{-v[1],v[3]+.005,.030+v[2]},{v[1],v[3]+.005,.030+v[2]}},.0062,"f6e6c6","cloth",8,.8,CLOTH)
    end
    m:box({0,.034,.052},{.230,.012,.150},"2f9c93",actor.knit,2,WOOL)
    m:tube({{-.115,.034,.127},{.115,.034,.127}},.0072,"2f9c93","cloth",8,.8,WOOL)
    for i=0,3 do m:ball({-.060+.040*i,.0425,.090},{.0072,.0035,.0072},"fff6e4","flat",10,.8,PATENT) end
    -- 2 flat sleeves lie across the front, with 2 flat hands.
    for _,s in ipairs{-1,1} do
        m:at({s*.074,.0445+(s==1 and .004 or 0),.066},ry(s*62),function()
            m:box({0,0,0},{.046,.006,.104},"237a75",actor.knit,2,WOOL)
            m:ball({0,.0005,-.068},{.0195,.0042,.024},SKIN,"flat",14,.8,V)
            m:ball({0,.0005,-.068},{.0175,.0034,.021},SKIN,"flesh",14,.8,PALM)
            for i=-1,2 do m:tube({{i*.0095-.005,.0005,-.080},{i*.0112-.005,.0005,-.104+.003*math.abs(i-.5)}},{.0056,.0044},SKIN,"flat",8,.8,V) end
        end)
    end
    -- The face, as flat as a plate, with the hair round it.
    m:lathe({0,.044,-.052},{{0,.104,.112},{.010,.106,.114},{.015,.098,.106},{.017,0,0}},"c2492c","flat",28,.8,71)
    local rings,uvs = {},{}
    local n = 28
    for j=0,6 do
        local r = j/6
        local ring = {}
        for i=0,n-1 do
            local a = 2*pi*i/n
            ring[i+1] = {.078*r*sin(a),.0625+.0030*(1-r*r),-.052-.098*r*cos(a)}
        end
        rings[j+1] = ring
    end
    -- The same painted face as on the big head, taken from the front of the sheet.
    
    local function at(i,j)
        local v = rings[j+1][(i%n)+1]
        local x = v[1]*.092/.078
        local y = (-(v[3]+.052))*.118/.098-.010
        return {.5+x/(2*pi*.107),(y-LOW)/(HIGH-LOW)}
    end
    for j=0,5 do for i=0,n-1 do
        local a,b1,c,e = rings[j+1][i+1],rings[j+2][i+1],rings[j+2][(i+1)%n+1],rings[j+1][(i+1)%n+1]
        m:quad({b1,c,e,a},"ffffff",actor.face,nil,nil,V,{at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)})
    end end
    for i,x in ipairs{-.050,-.026,0,.026,.050} do
        m:tube({{x*.7,.064,-.150},{x,.0665,-.132},{x*1.08,.0665,-.112}},{.014,.017,.005},i%2==0 and "d85f38" or "c2492c","flat",9,.9,71)
    end
    -- The valve.
    gail.valve(m,vec(.086,.046,.010),ry(0),1.5)
end

--- The little round valve, the same one the scanner saw.
function gail.valve(m,at,rot,size)
    m:at(at,rot,function()
        local k = size or 1
        m:lathe({0,0,0},{{0,.0150*k,.0150*k},{.004*k,.0150*k,.0150*k},{.006*k,.0118*k,.0118*k},{.010*k,.0100*k,.0100*k},{.0118*k,.0075*k,.0075*k},{.0118*k,0,0}},"fff3e2","flat",18,.7,VINYL)
        m:ball({0,.0122*k,0},{.0045*k,.0016*k,.0045*k},"d98468","flat",10,.7,VINYL)
    end)
end

return gail
