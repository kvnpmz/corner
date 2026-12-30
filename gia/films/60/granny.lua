--- The sweetest old lady anybody ever put on a profile, and her cat. She is only ever a photograph.
local d = require("house.drawing")
local g = require("house.guest")
local granny = {}
local sides = {-1,1}
local PAINT = 64

function granny.paint(id)
    return {}
end

function granny.cast(id,maps)
    return {id=id,fit={adapter="women",seed=7101,ring=false,hand="b9805c",locks_tint={5.6,5.6,5.9}}}
end

function granny.pose(row,f)
    return g.pose(row,f)
end

--- White curls set once a week for 50 years.
local function curls(m)
    local random = rng(71)
    m:ball({0,.060,-.030},{.112,.098,.106},"e9e6e6","grain",22,.6,PAINT)
    for ring=0,4 do
        local up = .150-.045*ring
        local wide = ({.040,.082,.104,.112,.106})[ring+1]
        local count = ({5,10,13,14,13})[ring+1]
        for i=0,count-1 do
            local a = 2*pi*(i+.5*(ring%2))/count
            local z = wide*cos(a)-.024
            local low = z>.045 and .062 or -1
            local y = math.max(up+random:uniform(-.006,.006),low)
            if not (z>.050 and ring>2) then
                m:ball({wide*sin(a),y,z*.96},{.031,.028,.030},random:choice{"f7f4f2","ece9ea","ffffff","dedadd"},"grain",10,.6,PAINT)
            end
        end
    end
    for _,s in ipairs(sides) do
        for i=0,3 do m:ball({s*.098,.036-.032*i,.030-.010*i},{.026,.024,.028},i%2==0 and "f7f4f2" or "e4e0e2","grain",10,.6,PAINT) end
        m:ball({s*.101,-.070,.022},{.010,.010,.010},"fff4e2","metal",9,.7,PAINT)
    end
end

--- Round gold glasses, a little red on her lips and the lines you get from smiling.
local function face(m)
    for _,s in ipairs(sides) do
        local ring = {}
        for i=0,24 do
            local a = i*pi/12
            ring[i+1] = {s*.042+.034*cos(a),-.004+.030*sin(a),.112-s*.010*cos(a)}
        end
        m:tube(ring,.0031,"d9a23c","metal",7,.6,PAINT)
        m:tube({{s*.076,.002,.100},{s*.094,.006,.040},{s*.098,.004,-.010}},.0026,"d9a23c","metal",6,.6,PAINT)
        m:ball({s*.058,-.050,.086},{.022,.017,.010},"e79a86","flat",12,.7,PAINT)
        for i=0,2 do m:tube({{s*.080,.004-.010*i,.082},{s*.090,.010-.015*i,.066}},.0011,"8a4d3a","flat",4,.5,PAINT) end
    end
    m:tube({{-.009,-.002,.120},{0,.003,.124},{.009,-.002,.120}},.0028,"d9a23c","metal",6,.6,PAINT)
end

--- A lilac cardigan over a cream collar, with pearls.
local function knit(m,p)
    local S,C,P = p.S,p.C,p.P
    local flat = p.R.root
    local hip = P.root+flat*vec(0,.02,.03)
    m:hoops({{hip,flat,.225,.185},{mix(hip,S,.5)+C*vec(0,0,.02),C,.205,.165},{S+C*vec(0,-.150,.034),C,.212,.142},{S+C*vec(0,-.050,.036),C,.205,.122},{S+C*vec(0,.022,.034),C,.165,.104},{S+C*vec(0,.052,.036),C,.090,.082}},
        "a98ac9","rib",26,.75,PAINT,{8,4})
    for _,s in ipairs(sides) do
        local side = s==1 and ".L" or ".R"
        local sh,el,w = P["upperarm01"..side],P["lowerarm01"..side],P["wrist"..side]
        m:tube({sh-C*vec(.060*s,0,0),sh,mix(sh,el,.3),el,mix(el,w,.5),mix(el,w,.95)},{.050,.074,.072,.062,.056,.046},"a98ac9","rib",14,.75,PAINT,{5,4})
        m:tube({mix(el,w,.90),mix(el,w,1.0)},{.050,.046},"8d6db3","rib",14,.7,PAINT)
    end
    m:at(S,C,function()
        for _,s in ipairs(sides) do
            m:tube({{s*.030,.066,.105},{s*.068,.040,.122},{s*.066,-.018,.150},{s*.020,-.035,.162}},{.016,.024,.022,.006},"fff3dc","cloth",10,.7,PAINT)
        end
        for i=0,16 do
            local a = -1.25+2.5*i/16
            m:ball({.082*sin(a),.040-.062*cos(a),.075+.090*cos(a)},{.0095,.0095,.0095},"fffaf0","metal",9,.7,PAINT)
        end
        for i=0,2 do m:ball({0,-.100-.080*i,.182-.006*i},{.012,.012,.008},"fff3dc","metal",10,.7,PAINT) end
    end)
end

--- The cat is asleep and has been since 2019.
local function cat(m,p)
    local o = p.P.root+vec(0,.300,.245)
    local fur,pale,dark = "e39a45","fff0d6","b8692a"
    m:at(o,ry(0),function()
        m:ball({0,-.035,-.020},{.165,.105,.115},fur,"grain",22,.7,PAINT)
        m:ball({.020,-.055,.052},{.100,.070,.060},pale,"grain",18,.7,PAINT)
        for i=-2,2 do m:tube({{.045*i,.062-.010*math.abs(i),-.040},{.050*i,.055-.012*math.abs(i),.035}},.010,dark,"grain",8,.6,PAINT) end
        m:at({-.075,.075,.070},rz(10)*rx(8),function()
            m:ball({0,0,0},{.078,.066,.066},fur,"grain",22,.7,PAINT)
            m:ball({0,-.022,.046},{.036,.026,.030},pale,"grain",14,.7,PAINT)
            m:ball({0,-.010,.076},{.009,.006,.006},"d0605f","flat",9,.6,PAINT)
            for _,s in ipairs(sides) do
                m:tube({{s*.044,.040,0},{s*.060,.098,-.004}},{.030,.002},fur,"grain",9,.6,PAINT)
                m:tube({{s*.046,.046,.012},{s*.058,.084,.006}},{.016,.001},"f0a7a0","grain",8,.6,PAINT)
                m:tube({{s*.018,.008,.063},{s*.031,.001,.062},{s*.044,.008,.054}},.0032,"4a2513","flat",6,.5,PAINT)
                for i=0,1 do m:tube({{s*.030,-.022-.008*i,.064},{s*.086,-.016-.018*i,.056}},.0011,"fffaf0","flat",4,.4,PAINT) end
            end
            for i=-1,1 do m:tube({{.018*i,.062,.010},{.015*i,.044,.050}},.0055,dark,"grain",7,.6,PAINT) end
        end)
        m:tube({{.140,-.060,.020},{.130,-.080,.090},{.030,-.090,.115},{-.060,-.085,.112}},{.026,.028,.026,.014},fur,"grain",12,.7,PAINT)
    end)
end

function granny.build(m,actor,p)
    g.build(m,actor,p)
    m:at(p.H,p.R.head,function() curls(m) face(m) end)
end

function granny.dress(m,actor,p)
    knit(m,p)
    cat(m,p)
end

--- Her picture, taken by a grandchild.
function granny.photo(size)
    local p = d.perform({y=.96,seat=0,by=8,yaw=4,roll=-6,pitch=3,smile=.95,brow=.45,blink=.16,lx=.10,ly=1.18,lz=.36,rx=-.10,ry=1.18,rz=.36},0)
    local aim = p.H+vec(0,-.185,0)
    return d.portrait("W",p,aim+vec(0,.050,1.35),aim,40,{.74,.90,.80},size)
end

return granny
