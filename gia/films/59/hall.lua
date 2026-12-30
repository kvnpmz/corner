--- The dead end of a corridor. The vault, the keypad, Gus's board and the closet share one wall.
--- A tall window closes the other end, with this morning or tonight in it.
local d = require("house.drawing")
local prop = require("things")
local hall = {
    PAD=vec(.24,1.42,0), SLOT=vec(.24,.955,0), BOARD=vec(.80,1.60,0), CLOCK=vec(.52,2.70,0),
    HINGE=vec(-1.62,0,.02), DOOR={w=1.36,h=2.16}, CLOSET={l=1.22,r=2.02,h=2.10},
    SHELF=vec(-.94,1.16,-.98), LENGTH=8.6, WIDE=2.16, TOP=3.42, WINDOW={x=-.28,w=1.90,low=.42,high=3.12}
}
local sides = {-1,1}

local function box(m,x,y,z,w,h,b,c,tex,n)
    m:box({x,y,z},{w,h,b},c,tex or "plaster",1.1,n or 0)
end

local function sheet(m,x,y,z,w,h,c,tex,tile,n)
    m:quad({{x-w/2,y-h/2,z},{x+w/2,y-h/2,z},{x+w/2,y+h/2,z},{x-w/2,y+h/2,z}},c,tex or "plaster",tile or {1,1},nil,n or 0)
end

------------------------------------------------------------------ what is outside the window

local function blend(a,b,u)
    local c = mix(col(a),col(b),u)
    return string.format("%02x%02x%02x",math.floor(clip(c[1],0,1)*255),math.floor(clip(c[2],0,1)*255),math.floor(clip(c[3],0,1)*255))
end

local function skyline(p,random,base,wall,lit,w,h)
    local x = -10
    while x<w do
        local wide,high = random:uniform(46,92),random:uniform(.10,.34)*h
        p:rectangle({x,h-high-base,x+wide,h},wall)
        p:rectangle({x-3,h-high-base-7,x+wide+3,h-high-base},wall)
        if lit then
            for i=0,math.floor(wide/17)-1 do for j=0,math.floor((high+base)/24)-1 do
                if random:random()<.34 then
                    p:rectangle({x+6+17*i,h-high-base+10+24*j,x+14+17*i,h-high-base+22+24*j},random:choice{"ffc56b","f2a24c","ffdf9c"})
                end
            end end
        end
        x = x+wide+random:uniform(2,8)
    end
end

function hall.maps(maps)
    local w,h = 420,600
    local p = d.page(w,h,"ffe9b0")
    for y=0,h-1,4 do p:rectangle({0,y,w,y+4},blend("8ec9ea","fff0bd",(y/h)^.75)) end
    for i=6,1,-1 do p:ellipse({292-34*i,196-34*i,292+34*i,196+34*i},blend("fffbe2","ffe9a6",i/6)) end
    p:ellipse({252,156,332,236},"fffef4")
    skyline(p,rng(591),46,"d9a77f",nil,w,h)
    maps.sunrise = p:noise(rng(5),.022)
    p = d.page(w,h,"0d1530")
    for y=0,h-1,4 do p:rectangle({0,y,w,y+4},blend("0a1026","27335f",(y/h)^1.2)) end
    local random = rng(592)
    for i=1,46 do
        local x,y,r = random:uniform(8,w-8),random:uniform(8,h*.55),random:uniform(.8,1.9)
        p:ellipse({x-r,y-r,x+r,y+r},"c9d4ff")
    end
    p:ellipse({268,84,338,154},"f3ecd0")
    p:ellipse({252,76,318,142},"101a3a")
    skyline(p,rng(593),46,"0b1022",true,w,h)
    maps.midnight = p:noise(rng(6),.022)
end

------------------------------------------------------------------ the end wall

local wall,dado,trim = "64748a","2c4159","c79a4b"

--- One upright strip of the end wall with its panelling. The front is z=0.
local function strip(m,l,r,low,high)
    local x,w = (l+r)/2,r-l
    box(m,x,(low+high)/2,-.17,w,high-low,.34,wall)
    if low==0 then
        box(m,x,.42,.006,w,.84,.030,dado)
        box(m,x,.862,.014,w,.052,.044,trim,"elm")
        box(m,x,.075,.016,w,.15,.050,"1b2636")
    end
end

local function vault_frame(m)
    local l,r = hall.HINGE[1],hall.HINGE[1]+hall.DOOR.w
    local h = hall.DOOR.h
    for _,x in ipairs{l-.065,r+.065} do
        box(m,x,h/2+.02,.03,.13,h+.10,.16,"1a2636","metal")
        for i=0,7 do m:ball({x,.18+i*.275,.114},.017,"8fa1ad","metal",6,.6) end
    end
    box(m,(l+r)/2,h+.10,.03,hall.DOOR.w+.26,.16,.16,"1a2636","metal")
    for i=0,6 do m:ball({l+.09+i*.196,h+.10,.114},.017,"8fa1ad","metal",6,.6) end
    box(m,(l+r)/2,.012,.05,hall.DOOR.w,.024,.30,"8d7440","metal")
    box(m,(l+r)/2,2.50,.05,1.52,.36,.10,"111a27","metal")
    m:hang("vault",1.46,.270,{(l+r)/2,2.50,.102},false,62)
    for _,s in ipairs(sides) do m:ball({(l+r)/2+s*.735,2.50,.10},.016,trim,"metal",7,.6) end
end

--- The room behind the vault door. Bare steel, 1 shelf. Our camera sometimes stands where the back wall is.
local function vault_room(m,inside)
    local l,r = hall.HINGE[1]-.10,hall.HINGE[1]+hall.DOOR.w+.10
    local x,w = (l+r)/2,r-l
    local steel = "56646f"
    if not inside then
        box(m,x,1.15,-1.36,w,2.5,.08,steel,"metal")
        for i=-2,2 do box(m,x+i*.30,1.15,-1.315,.018,2.3,.02,"3d4a54","metal") end
    end
    for _,q in ipairs{l,r} do box(m,q,1.15,-.80,.08,2.5,1.10,"475560","metal") end
    box(m,x,-.01,-.78,w,.06,1.20,"3a4650","metal")
    box(m,x,2.36,-.78,w,.08,1.20,"2f3a44","metal")
    local s = hall.SHELF
    box(m,s[1],s[2]-.018,s[3]-.05,1.16,.036,.46,"9aa8b0","metal")
    box(m,s[1],s[2]-.052,s[3]+.17,1.16,.034,.02,"6d7a83","metal")
    for _,k in ipairs(sides) do box(m,s[1]+k*.44,s[2]-.15,s[3]-.14,.035,.24,.28,"5b6871","metal") end
end

local function closet_frame(m)
    local c = hall.CLOSET
    for _,x in ipairs{c.l-.045,c.r+.045} do box(m,x,c.h/2,.02,.09,c.h+.06,.12,"3f2818","grain") end
    box(m,(c.l+c.r)/2,c.h+.045,.02,c.r-c.l+.18,.09,.12,"3f2818","grain")
end

--- The closet itself, a warm mess with a bulb in it.
local function closet_room(m)
    local c = hall.CLOSET
    local l,r = c.l-.12,c.r+.10
    local x,w = (l+r)/2,r-l
    box(m,x,1.2,-1.30,w,2.6,.08,"8a6a48")
    for _,q in ipairs{l-.03,r+.03} do box(m,q,1.2,-.80,.08,2.6,1.05,"7a5c3e") end
    box(m,x,-.01,-.80,w,.05,1.05,"4a3a30")
    box(m,x,2.46,-.80,w,.06,1.05,"3a2a20")
    for j,y in ipairs{.62,1.12,1.62} do
        box(m,x,y,-1.10,w-.06,.035,.32,"5a3d26","elm")
        local random = rng(5930+j)
        for i=0,4 do
            local q = l+.12+i*.185
            local h = random:uniform(.12,.27)
            if (i+j)%2==0 then
                m:tube({{q,y+.018,-1.08},{q,y+.018+h*.7,-1.08},{q,y+.018+h*.82,-1.08},{q,y+.018+h,-1.08}},{.052,.052,.022,.020},
                    random:choice{"3f7f8c","c0563d","d6a13f","6d8a4a"},"grain",9,.5,0)
            else
                box(m,q,y+.018+h/2,-1.08,.13,h,.15,random:choice{"d8c49a","b9854c","8fa3ab","c9774f"},"grain")
            end
        end
    end
    m:tube({{x,2.44,-.62},{x,2.24,-.62}},.006,"1d1613","grain",5,.4,0)
    m:ball({x,2.19,-.62},{.042,.052,.042},"fff0b8","grain",10,.6,-1)
end

------------------------------------------------------------------ the rest of the corridor

local function office(m,s,z,name)
    m:at({s*(hall.WIDE-.02),0,z},ry(-90*s),function()
        box(m,0,1.06,.02,1.02,2.18,.10,"35506a","elm")
        box(m,0,1.04,.055,.86,2.04,.06,"4d6c86","elm")
        box(m,0,1.52,.088,.60,.74,.012,"9fb8c4","grain")
        for i=-1,1 do box(m,i*.20,1.52,.096,.012,.74,.008,"5d7d92","elm") end
        box(m,0,.62,.088,.60,.62,.012,"41607a","elm")
        m:ball({.36,1.02,.125},{.030,.030,.026},trim,"metal",9,.6)
    end)
end

local function sidewalls(m)
    local L,W,T = hall.LENGTH,hall.WIDE,hall.TOP
    for _,s in ipairs(sides) do
        box(m,s*(W+.10),T/2,L/2-.2,.20,T,L+.6,wall)
        box(m,s*(W-.004),.42,L/2,.030,.84,L,dado)
        box(m,s*(W-.012),.862,L/2,.044,.052,L,trim,"elm")
        box(m,s*(W-.014),.075,L/2,.050,.15,L,"1b2636")
        box(m,s*(W-.03),3.20,L/2,.10,.10,L,"4c5c70")
        for i=0,3 do
            local z = 1.05+i*2.15
            box(m,s*(W-.055),T/2,z,.13,T,.24,"556579")
            box(m,s*(W-.055),.44,z,.16,.88,.28,"243750")
            box(m,s*(W-.055),2.98,z,.16,.10,.30,trim,"elm")
        end
        for i=0,2 do office(m,s,2.12+i*2.15) end
        local y = 2.80
        m:tube({{s*(W-.10),y,.1},{s*(W-.10),y,L-.1}},.036,s<0 and "a34d35" or "7a8794","metal",8,.55,0)
    end
    box(m,0,T+.06,L/2,2*W+.4,.12,L+.8,"2c3645")
    for i=0,2 do
        box(m,0,T-.04,1.75+i*2.5,.32,.09,1.30,"1e2632","metal")
    end
end

local function floor(m)
    local L,W = hall.LENGTH,hall.WIDE
    m:quad({{-W-.2,0,L+.2},{W+.2,0,L+.2},{W+.2,0,-.30},{-W-.2,0,-.30}},"6a6d78","plaster",{4,7},nil,30)
    for _,s in ipairs(sides) do
        box(m,s*(W-.33),.0015,L/2,.055,.003,L,"b98f49","plaster",30)
        box(m,s*(W-.17),.0012,L/2,.24,.002,L,"4b5160","plaster",30)
    end
end

local function window(m,day)
    local L,W,T = hall.LENGTH,hall.WIDE,hall.TOP
    local v = hall.WINDOW
    local l,r = v.x-v.w/2,v.x+v.w/2
    local c = wall
    m:at({0,0,0},function()
        box(m,(-W-.2+l)/2,T/2,L+.12,l+W+.2,T,.24,c)
        box(m,(W+.2+r)/2,T/2,L+.12,W+.2-r,T,.24,c)
        box(m,v.x,v.low/2,L+.12,v.w,v.low,.24,dado)
        box(m,v.x,(v.high+T)/2,L+.12,v.w,T-v.high,.24,c)
        local frame = day and "8a6a48" or "20283a"
        for _,x in ipairs{l,r} do box(m,x,(v.low+v.high)/2,L-.02,.11,v.high-v.low+.12,.12,frame,"elm") end
        for _,y in ipairs{v.low,v.high} do box(m,v.x,y,L-.02,v.w+.12,.11,.12,frame,"elm") end
        box(m,v.x,v.low-.02,L-.12,v.w+.30,.07,.30,day and "d9b27c" or "3a4660","elm")
        for i=-1,1 do box(m,v.x+i*v.w/4,(v.low+v.high)/2,L+.02,i==0 and .075 or .045,v.high-v.low,.06,frame,"elm") end
        for i=1,3 do box(m,v.x,v.low+(v.high-v.low)*i/4,L+.02,v.w,.045,.06,frame,"elm") end
    end)
    -- The sky faces us, so its left edge is at the larger x.
    local z = L+.20
    m:quad({{r,v.low,z},{l,v.low,z},{l,v.high,z},{r,v.high,z}},"ffffff",day and "sunrise" or "midnight",{1,1},nil,-1)
end

--- Sun across the floor and up the side wall, as flat as a painted shape.
local function sunshine(m)
    local v = hall.WINDOW
    for i=-1.5,1.5 do
        for j=0,2 do
            local x,z = v.x+i*v.w/4,6.7-1.55*j
            local s = .42+.03*j
            m:quad({{x-.20-s*(j+.0)*.55,.004,z-.62},{x-.20-s*j*.55-.40+.40,.004,z+.62},{x+.20-s*j*.55,.004,z+.62},{x+.20-s*j*.55-.0,.004,z-.62}},"ffe9b4","plaster",{1,1},nil,-1)
        end
    end
end

local function build(m,day,inside)
    local v,c = hall.HINGE[1],hall.CLOSET
    strip(m,-hall.WIDE-.2,v,0,hall.TOP)
    strip(m,v+hall.DOOR.w,c.l,0,hall.TOP)
    strip(m,c.r,hall.WIDE+.2,0,hall.TOP)
    strip(m,v,v+hall.DOOR.w,hall.DOOR.h+.02,hall.TOP)
    strip(m,c.l,c.r,c.h,hall.TOP)
    vault_frame(m)
    vault_room(m,inside)
    closet_frame(m)
    closet_room(m)
    sidewalls(m)
    floor(m)
    window(m,day)
    if day then sunshine(m) end
    m:at(hall.SLOT,function() prop.slot(m) end)
    m:at(hall.BOARD,function() prop.board(m) end)
    local q = hall.PAD+vec(0,.60,0)
    box(m,q[1],q[2],.012,.56,.272,.024,"111a27","metal")
    m:hang("vaultplate",.530,.256,{q[1],q[2],.0246},false,62)
end

function hall.night(m) build(m,false) end
function hall.day(m) build(m,true) end
function hall.inside(m) build(m,false,true) end

--- Everything around the slot, for looking out through it.
function hall.peek(m,lens)
    local eye,aim,fov = lens[1],lens[2],lens[3]
    local look = norm(aim-eye)
    local right = norm(cross(look,vec(0,1,0)))
    local up = cross(right,look)
    local turn = mat{{right[1],up[1],-look[1]},{right[2],up[2],-look[2]},{right[3],up[3],-look[3]}}
    local h = .10*math.tan(fov*pi/360)
    m:at(eye+look*.10,turn,function()
        local function sheet(y0,y1,c,z) m:quad({{-h,y0,z or 0},{h,y0,z or 0},{h,y1,z or 0},{-h,y1,z or 0}},c,"metal",{1,1},nil,-1) end
        sheet(.30*h,1.2*h,"07080c")
        sheet(-1.2*h,-.30*h,"07080c")
        sheet(.30*h,.325*h,"6b4a1c",.0003)
        sheet(-.33*h,-.30*h,"b98434",.0003)
    end)
end

------------------------------------------------------------------ the parts that move

--- The vault door on its hinge. Open is in degrees, wheel is how far the wheel has turned.
function hall.vault(m,open,wheel)
    local w,h = hall.DOOR.w,hall.DOOR.h
    m:at(hall.HINGE,ry(-open),function()
        m:part("vaultdoor",function()
            box(m,w/2,h/2,-.045,w-.012,h-.02,.13,"16212f","metal")
            box(m,w/2,h/2,.028,w-.03,h-.04,.040,"52656f","metal")
            box(m,w/2,h/2,.056,w-.24,h-.26,.030,"263946","metal")
            box(m,w/2,h/2,.076,w-.32,h-.34,.026,"5b7180","metal")
            for _,y in ipairs{.44,1.76} do
                box(m,w/2,y,.092,w-.24,.075,.026,"2a3d4b","metal")
                box(m,w/2,y+.044,.100,w-.24,.012,.016,trim,"metal")
            end
            for _,s in ipairs(sides) do
                for i=0,8 do m:ball({w/2+s*(w/2-.075),.14+.235*i,.050},.021,"a5b4bc","metal",6,.6) end
                for i=-2,2 do m:ball({w/2+i*.235,h/2+s*(h/2-.085),.050},.021,"a5b4bc","metal",6,.6) end
            end
            -- The back of the door, for the view from inside.
            box(m,w/2,h/2,-.118,w-.16,h-.18,.020,"4b5a66","metal")
            for _,y in ipairs{.55,1.62} do box(m,w/2,y,-.135,w-.20,.09,.030,"394753","metal") end
            for i=0,2 do
                m:tube({{w-.10,.50+i*.58,-.10},{w+.012,.50+i*.58,-.10}},.030,"b8c3c9","metal",10,.6,0)
            end
        end)
        m:at({w/2,1.10,.115},rz(wheel or 0),function()
            m:part("vaultwheel",function()
                local ring = {}
                for i=0,20 do
                    local a = 2*pi*i/20
                    ring[i+1] = {.225*cos(a),.225*sin(a),.055}
                end
                m:tube(ring,.022,"e2a640","metal",9,.6,62)
                for i=0,5 do
                    local a = pi*i/3
                    m:tube({{.03*cos(a),.03*sin(a),.045},{.215*cos(a),.215*sin(a),.055}},{.017,.013},"e2a640","metal",7,.6,62)
                end
                m:tube({{0,0,-.03},{0,0,.070}},.050,"b27c2b","metal",12,.6,62)
                m:ball({0,0,.074},{.040,.040,.020},"ffdc86","metal",10,.6,62)
            end)
        end)
    end)
end

--- The closet door swings out into the corridor. Open is in degrees.
function hall.closet(m,open)
    local c = hall.CLOSET
    local w = c.r-c.l
    m:at({c.r,0,-.02},ry(open),function()
        m:part("closetdoor",function()
            box(m,-w/2,c.h/2,0,w-.012,c.h-.02,.050,"8a5531","plaster")
            for _,s in ipairs(sides) do
                for _,v in ipairs{{1.56,.80},{.56,.78}} do
                    box(m,-w/2,v[1],s*.026,w-.22,v[2],.014,"5b3620","plaster")
                    box(m,-w/2,v[1],s*.034,w-.30,v[2]-.08,.010,"a0683d","plaster")
                end
                m:tube({{-w+.085,1.02,s*.02},{-w+.085,1.02,s*.060}},.013,trim,"metal",8,.6,62)
                m:ball({-w+.085,1.02,s*.078},{.032,.032,.026},"ffd274","metal",10,.6,62)
            end
            m:hang("supplies",.560,.150,{-w/2,1.66,.0412},false,62)
        end)
    end)
end

--- A point on the vault door while it swings, from its hinge, the floor and its middle.
function hall.leaf(open,v) return hall.HINGE+ry(-open)*vec(v) end

--- Where fingers go round the free edge of the closet door.
function hall.edge(open)
    local c = hall.CLOSET
    return vec(c.r,0,-.02)+ry(open)*vec(-(c.r-c.l)+.004,1.24,-.010)
end

return hall
