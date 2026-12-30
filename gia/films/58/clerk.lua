--- The clerk. The studio's own figure with a bun, a cap, big glasses and an airline scarf.
local d = require("house.drawing")
local g = require("house.guest")
local clerk = {paint=g.paint}

function clerk.cast(id,maps)
    return {id=id, fit={adapter="women",seed=5821,band="263f63",locks_tint={1.55,.95,.62}}}
end

function clerk.pose(row,f)
    return g.pose(row,f)
end

function clerk.build(m,actor,p)
    g.build(m,actor,p)
    m:at(p.H,p.R.head,function()
        -- Dark hair to the shoulders, parted on one side and tucked behind the ears.
        local DARK,LIGHT = "9a5a38","bd7648"
        m:lathe({0,0,-.030},{{-.205,.070,.040,0,-.010},{-.180,.098,.056,0,-.012},{-.120,.108,.070,0,-.014},{-.050,.110,.082,0,-.012},{.020,.108,.090,0,-.006},{.070,.100,.092,0,0},{.108,.076,.078,0,.004},{.128,.040,.044,0,.004},{.134,0,0,0,.004}},DARK,"locks",26,.9,0)
        for _,s in ipairs{-1,1} do
            m:tube({{s*.020-.022,.124,.040},{s*.066-.008,.104,.062},{s*.094,.060,.052},{s*.106,.000,.024},{s*.108,-.060,.012},{s*.106,-.120,.022},{s*.112,-.172,.040},{s*.092,-.206,.052}},{.016,.024,.026,.026,.027,.029,.026,.008},DARK,"locks",12,.9,0)
            m:tube({{s*.030-.020,.126,.030},{s*.080,.094,.050},{s*.108,.030,.030},{s*.120,-.040,.004},{s*.120,-.110,.008},{s*.126,-.160,.022},{s*.112,-.196,.030}},{.014,.018,.017,.016,.018,.016,.006},LIGHT,"locks",10,.9,0)
            -- Gold hoops.
            local hoop = {}
            for i=0,12 do local a = 2*pi*i/12 hoop[i+1] = {s*.101,-.078+.0165*math.cos(a),.022+.0165*math.sin(a)} end
            m:tube(hoop,.0030,"f2c14a","grain",7,.8,62)
        end
        -- The fringe is swept across from the parting.
        for i=0,3 do
            m:tube({{-.040+.010*i,.118,.066},{-.006+.020*i,.100,.092},{.034+.016*i,.066+.010*i,.092-.005*i},{.072+.008*i,.026+.014*i,.070-.006*i}},{.013,.017,.016,.005},i%2==0 and LIGHT or DARK,"locks",9,.9,0)
            m:tube({{-.046,.118-.004*i,.060},{-.066-.004*i,.092-.006*i,.074-.006*i},{-.086-.004*i,.052-.010*i,.060-.008*i}},{.013,.016,.006},i%2==0 and DARK or LIGHT,"locks",9,.9,0)
        end
        -- Cat's eye glasses that catch the light of the screen.
        for _,s in ipairs{-1,1} do
            local ring,top = {},{}
            for i=0,20 do
                local a = 2*pi*i/20
                local c,q = math.cos(a),math.sin(a)
                local lift = (s*c>0 and .015*s*c*(q>0 and 1 or .35) or 0)
                ring[i+1] = {s*.0355+.0290*c,-.012+.0225*q+lift,.1235-.013*c*s}
                if i<=10 then top[#top+1] = {s*.0355+.0290*c,-.012+.0225*q+lift+.0014,.1240-.013*c*s} end
            end
            m:tube(ring,.0027,"d6402e","grain",8,.7,62)
            m:tube(top,.0046,"d6402e","grain",8,.7,62)
            m:tube({{s*.066,.004,.110},{s*.085,-.002,.050},{s*.090,-.012,-.006}},.0026,"d6402e","grain",7,.6,62)
        end
        m:tube({{-.0070,-.010,.1250},{0,-.007,.1275},{.0070,-.010,.1250}},.0028,"d6402e","grain",7,.6,62)
        -- A small airline cap, a little to one side.
        m:at({.018,.108,.004},rz(-9)*rx(-7),function()
            m:box({0,.016,0},{.158,.042,.098},"263f63","cloth",4,0)
            m:box({0,.039,-.003},{.142,.012,.082},"34557f","cloth",4,0)
            m:box({.0,.010,.050},{.159,.012,.004},"f2c14a","cloth",4,0)
            m:ball({.0,.024,.052},{.011,.011,.004},"f2c14a","grain",10,.8,62)
        end)
    end)
end

--- A navy jacket over a white blouse, with the airline's orange scarf.
function clerk.dress(m,actor,p)
    local P,C,S,R = p.P,p.C,p.S,p.R.root
    local NAVY,DARK = "2f4d7a","22395c"
    local function hoop(o,rot,w,h)
        local list = {}
        for i=0,27 do
            local t = 2*pi*i/28
            list[i+1] = o+rot*vec(w*math.cos(t),0,-h*math.sin(t))
        end
        return list
    end
    local hip = P.root+R*vec(0,.030,.030)
    local waist = mix(hip,S,.42)+C*vec(0,0,.020)
    m:rings({hoop(hip+R*vec(0,-.70,0),R,.15,.15),hoop(hip+R*vec(0,.02,0),R,.196,.160),hoop(hip+R*vec(0,.06,0),R,.188,.154)},DARK,"cloth",.7,0,{4,3})
    m:rings({hoop(hip+R*vec(0,-.02,.004),R,.208,.170),hoop(waist,C,.160,.134),hoop(S+C*vec(0,-.190,.036),C,.172,.136),hoop(S+C*vec(0,-.120,.052),C,.182,.134),
        hoop(S+C*vec(0,-.040,.048),C,.180,.120),hoop(S+C*vec(0,.012,.040),C,.166,.104),hoop(S+C*vec(0,.040,.038),C,.112,.084),hoop(S+C*vec(0,.050,.040),C,.072,.067)},NAVY,"cloth",.8,0,{5,4})
    -- Blouse, lapels, buttons and a badge. They follow the front of the jacket.
    local rows = {{-.300,.158,.134,.024},{-.190,.172,.136,.036},{-.120,.182,.134,.052},{-.040,.180,.120,.048},{.012,.166,.104,.040},{.040,.112,.084,.038},{.056,.072,.067,.040}}
    local function on(x,y,lift)
        local a,c = rows[1],rows[2]
        for i=2,#rows do a,c = rows[i-1],rows[i] if y<=c[1] then break end end
        local u = clip((y-a[1])/(c[1]-a[1]),0,1)
        local w,h,z = mix(a[2],c[2],u),mix(a[3],c[3],u),mix(a[4],c[4],u)
        return S+C*vec(x,y,z+h*math.sqrt(math.max(.05,1-(x/w)^2))+(lift or .003))
    end
    local function wide(y) return .058*clip((y+.170)/.215,0,1) end
    for j=0,8 do
        local y0,y1 = .046-.024*j,.046-.024*(j+1)
        for i=-2,1 do
            m:quad({on(wide(y1)*i/2,y1),on(wide(y1)*(i+1)/2,y1),on(wide(y0)*(i+1)/2,y0),on(wide(y0)*i/2,y0)},"fbf4e4","cloth",{.4,.4})
        end
        for _,s in ipairs{-1,1} do
            local function lap(y) return wide(y)-.004,wide(y)+.040*clip((y+.175)/.10,0,1)*(1-.45*clip((y-.0)/.05,0,1)) end
            local a0,b0 = lap(y0) local a1,b1 = lap(y1)
            local quad = s==1 and {on(a1,y1,.009),on(b1,y1,.008),on(b0,y0,.008),on(a0,y0,.009)} or {on(-b1,y1,.008),on(-a1,y1,.009),on(-a0,y0,.009),on(-b0,y0,.008)}
            m:quad(quad,DARK,"cloth",{.5,.5})
        end
    end
    for _,s in ipairs{-1,1} do
        local side = s==1 and "L" or "R"
        local sh,el,w = P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        m:tube({sh-C*vec(.085*s,-.004,0),sh-C*vec(.050*s,-.010,0),sh-C*vec(.012*s,.004,0),mix(sh,el,.14),mix(sh,el,.40),mix(sh,el,.75),el,mix(el,w,.35),mix(el,w,.70),mix(el,w,.90)},{.044,.058,.066,.064,.058,.052,.049,.045,.038,.035},NAVY,"cloth",16,.9,0,{3,5})
        m:tube({mix(el,w,.885),mix(el,w,.915)},{.0375,.0372},"f2c14a","cloth",16,.6,0)
        m:tube({mix(el,w,.91),mix(el,w,.965)},{.0330,.0325},"fbf4e4","cloth",16,.6,0)
    end
    for i=0,1 do m:ball(on(0,-.195-.062*i,.002),{.009,.009,.005},"f2c14a","grain",10,.8,62) end
    m:at(S,C,function()
        m:hoops({{{0,.050,.030},rx(10),.084,.080},{{0,.068,.030},rx(8),.076,.072},{{0,.086,.028},rx(6),.064,.062}},"e8752f","cloth",22,.8)
        m:ball({.026,.046,.124},{.019,.017,.014},"e8752f","cloth",10,.8)
    end)
    for i,v in ipairs{{{.030,.030},{.040,-.020},{.046,-.076},{.040,-.112}},{{.022,.030},{.014,-.016},{.004,-.060},{.004,-.092}}} do
        local line = {}
        for q,xy in ipairs(v) do line[q] = on(xy[1],xy[2],.017) end
        for q=1,#line-1 do
            local w0,w1 = ({.008,.019,.024,.012})[q],({.008,.019,.024,.012})[q+1]
            m:quad({line[q+1]-C*vec(w1,0,0),line[q+1]+C*vec(w1,0,0),line[q]+C*vec(w0,0,0),line[q]-C*vec(w0,0,0)},i==1 and "e8752f" or "d5622a","cloth",{.4,.4})
        end
    end
    m:at(on(-.105,-.070,.006),C*ry(-16)*rx(6),function() m:box({0,0,0},{.066,.024,.005},"f6efdc","lacquer",1) m:box({0,.0005,.003},{.044,.006,.002},"3b4a5a","flat",1) end)
end

return clerk
