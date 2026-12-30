--- An interview room at the agency on a sunny afternoon. The door is behind Marv and the long mirror is behind Gus.
local d = require("house.drawing")
local prop = require("things")
local room = {
    TOP=.760, TABLE={w=.84,near=.92,far=-.98}, BACK=-2.45, DOOR=-2.02, MIRROR=2.16, FRONT=3.60, HIGH=2.86,
    HANDLE=vec(-1.975,1.10,.58), LEAF={from=.44,to=1.38,high=2.12}, BOARD={x=0,y=1.93,w=1.36,h=.82}
}
local sides = {-1,1}
local WALL,FLOOR,GLASS,WHITE,BLIND = 60,63,64,65,67
local ochre,band,teal,frame,steel = "e6bd7c","a9683f","1f6a6c","5a3524","8b98a4"

local function box(m,x,y,z,w,h,b,c,tex,mat,tile)
    m:box({x,y,z},{w,h,b},c,tex or "plaster",tile or 1.1,mat or WALL)
end

function room.maps(maps)
    local p = d.page(512,512,"d9cdb0")
    for j=0,3 do for i=0,3 do
        local dark = (i+j)%2==0
        p:rectangle({i*128+2,j*128+2,i*128+126,j*128+126},dark and "7f9187" or "d8ccad")
        local random = rng(80+i*4+j)
        for k=1,14 do
            local x,y = i*128+random:uniform(8,110),j*128+random:uniform(8,118)
            p:line({x,y,x+random:uniform(4,16),y+random:uniform(-3,3)},dark and "8fa197" or "e4dabf",2)
        end
    end end
    maps.lino = p:grain(8,.04)
end

--- The wall the audience sees first. The whiteboard hangs right over Keith's head.
local function back(m)
    local l,r = room.DOOR-.1,room.MIRROR+.1
    local x,w,z = (l+r)/2,r-l,room.BACK
    box(m,x,1.90,z-.05,w,1.96,.10,ochre)
    box(m,x,.46,z-.05,w,.92,.12,band)
    box(m,x,.935,z+.012,w,.050,.040,frame,"elm")
    box(m,x,.07,z+.010,w,.14,.030,frame,"elm")
    local b = room.BOARD
    box(m,b.x,b.y,z+.020,b.w+.060,b.h+.060,.040,"9fa8ae","metal",prop.TIN)
    m:quad({{b.x-b.w/2,b.y-b.h/2,z+.0415},{b.x+b.w/2,b.y-b.h/2,z+.0415},{b.x+b.w/2,b.y+b.h/2,z+.0415},{b.x-b.w/2,b.y+b.h/2,z+.0415}},"ffffff","board",{1,1},nil,WHITE)
    box(m,b.x,b.y-b.h/2-.050,z+.070,b.w*.55,.018,.070,"9fa8ae","metal",prop.TIN)
    for i,v in ipairs{{-.20,"c9302a"},{-.04,"1d3a63"},{.12,"2f7a4a"}} do
        m:tube({{b.x+v[1],b.y-b.h/2-.034,z+.078},{b.x+v[1]+.120,b.y-b.h/2-.034,z+.078+.006*i}},.0095,v[2],"grain",9,.4,prop.TIN)
    end
    m:at({1.42,1.86,z+.004},identity(),function()
        box(m,0,0,.010,.44,.60,.018,frame,"elm")
        box(m,0,0,.022,.38,.54,.006,"cfd9c9","grain",WHITE)
        for i=0,3 do box(m,0,.17-.105*i,.027,.27,.042,.004,({"a9683f","5f7f86","a9683f","5f7f86"})[i+1],"grain",WHITE) end
    end)
end

--- The only door. Everything about it is plain except the handle.
local function doorwall(m)
    local x,L = room.DOOR,room.LEAF
    local function part(z0,z1,y0,y1,c)
        box(m,x-.05,(y0+y1)/2,(z0+z1)/2,.10,y1-y0,z1-z0,c)
    end
    for _,v in ipairs{{room.BACK-.1,L.from-.09},{L.to+.09,room.FRONT+.1}} do
        part(v[1],v[2],.92,room.HIGH,ochre)
        part(v[1],v[2],0,.92,band)
        box(m,x+.012,.935,(v[1]+v[2])/2,.040,.050,v[2]-v[1],frame,"elm")
        box(m,x+.010,.07,(v[1]+v[2])/2,.030,.14,v[2]-v[1],frame,"elm")
    end
    part(L.from-.09,L.to+.09,L.high+.09,room.HIGH,ochre)
    for _,z in ipairs{L.from-.045,L.to+.045} do box(m,x+.010,L.high/2+.02,z,.080,L.high+.09,.090,frame,"elm") end
    box(m,x+.010,L.high+.045,(L.from+L.to)/2,.080,.090,L.to-L.from+.18,frame,"elm")
    box(m,x+.004,L.high/2,(L.from+L.to)/2,.040,L.high,L.to-L.from,teal,"plaster",WALL,1.3)
    for _,v in ipairs{{.52,.62},{1.62,.72}} do
        box(m,x+.0245,v[1],(L.from+L.to)/2+.03,.006,v[2],.62,"17494c","plaster",WALL,1.3)
        box(m,x+.0275,v[1],(L.from+L.to)/2+.03,.006,v[2]-.05,.57,"267a7a","plaster",WALL,1.3)
    end
    box(m,x+.029,1.10,room.HANDLE[3],.010,.300,.096,"e0a637","metal",prop.BRASS)
end

--- Where the handle was. A black hole in the plate and a few bright splinters.
function room.shot(m)
    local h = room.HANDLE
    m:at({room.DOOR+.0345,h[2],h[3]},ry(90),function()
        local random = rng(633)
        local rim = {}
        for i=0,15 do
            local a = i*pi/8
            rim[i+1] = vec(.021*(1+random:uniform(-.14,.14))*cos(a),.021*(1+random:uniform(-.14,.14))*sin(a),.0012)
        end
        for i=1,16 do m:quad({vec(0,0,.0012),rim[i],rim[i%16+1],vec(0,0,.0012)},"0b0808","grain",{.1,.1},nil,-1) end
        for i=0,6 do
            local a = i*.92+.3
            m:tube({{.020*cos(a),.020*sin(a),.002},{(.036+.010*(i%3))*cos(a),(.036+.010*(i%3))*sin(a),.007}},{.0034,.0004},"ffd978","metal",5,.4,prop.BRASS)
        end
    end)
end

--- The long mirror. We look out of it later, so it is on the wall behind Gus.
local function mirrorwall(m)
    local x = room.MIRROR
    local l,n = room.BACK-.1,room.FRONT+.1
    box(m,x+.05,1.90,(l+n)/2,.10,1.96,n-l,ochre)
    box(m,x+.05,.46,(l+n)/2,.12,.92,n-l,band)
    box(m,x-.012,.935,(l+n)/2,.040,.050,n-l,frame,"elm")
    box(m,x-.020,1.66,.10,.050,1.06,2.60,"4d5a63","metal",prop.TIN)
    m:quad({{x-.0465,1.18,1.35},{x-.0465,1.18,-1.15},{x-.0465,2.14,-1.15},{x-.0465,2.14,1.35}},"ffffff","flat",{1,1},nil,GLASS)
end

--- A window with a blind in the wall behind our first camera. Its stripes fall across the room.
local function front(m)
    local z = room.FRONT
    local l,r = room.DOOR-.1,room.MIRROR+.1
    box(m,(l+r)/2,1.43,z+.05,r-l,2.86,.10,ochre)
    box(m,(l+r)/2,.46,z+.04,r-l,.92,.12,band)
    box(m,-.35,1.72,z-.004,1.72,1.44,.030,frame,"elm")
    for i=0,17 do box(m,-.35,1.06+.078*i,z-.030,1.60,.052,.020,"fff3cf","flat",BLIND) end
end

local function furniture(m)
    local t = room.TABLE
    local z,l = (t.near+t.far)/2,t.near-t.far
    box(m,0,room.TOP-.016,z,t.w,.032,l,steel,"metal",prop.TIN,1.6)
    box(m,0,room.TOP-.036,z,t.w+.012,.024,l+.012,"6b7782","metal",prop.TIN)
    for _,s in ipairs(sides) do for _,q in ipairs{t.near-.10,t.far+.10} do
        box(m,s*(t.w/2-.05),(room.TOP-.05)/2,q,.050,room.TOP-.05,.050,"6b7782","metal",prop.TIN)
    end end
end

--- A steel office chair. The sitter faces +Z.
function room.chair(m)
    m:part("chair",function(m)
        m:box({0,.440,.010},{.440,.040,.430},"49646b","cloth",3,WALL)
        m:box({0,.415,.010},{.420,.020,.410},"6b7782","metal",2,prop.TIN)
        m:box({0,.800,-.235},{.420,.300,.030},"49646b","cloth",3,WALL)
        for _,s in ipairs(sides) do
            m:tube({{s*.200,.010,.200},{s*.200,.410,.190}},.0125,"8b98a4","metal",8,.5,prop.TIN)
            m:tube({{s*.200,.010,-.215},{s*.200,.430,-.205},{s*.200,.940,-.262}},.0125,"8b98a4","metal",8,.5,prop.TIN)
        end
    end)
end

function room.build(m)
    m:quad({{room.DOOR-.1,0,room.FRONT+.1},{room.MIRROR+.1,0,room.FRONT+.1},{room.MIRROR+.1,0,room.BACK-.1},{room.DOOR-.1,0,room.BACK-.1}},"ffffff","lino",{3.4,4.9},nil,FLOOR)
    box(m,.07,room.HIGH+.05,.55,4.6,.10,6.4,"d8c39a")
    box(m,0,room.HIGH-.035,-.55,.34,.07,1.30,"7f8a90","metal",prop.TIN)
    box(m,0,room.HIGH-.074,-.55,.26,.012,1.22,"fff6dc","flat",BLIND)
    back(m)
    doorwall(m)
    mirrorwall(m)
    front(m)
    furniture(m)
end

return room
