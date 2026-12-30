local d = require("house.drawing")
local lights = require("house.lights")
local b = require("blocking")
local apt = require("apartment")
local prop = require("things")
local set = {paint="light.glsl", maps=prop.maps}

--- Turn the phone out for speaker, then clear the pocket before sliding it down.
function set.cell(p, f)
    local lift = ease(f,645,663)
    local tuck = ease(f,668,680)
    local drop = ease(f,678,686)
    local C, H = p.C, p.R.head
    local base = p.H + H*{-.113,-.06,.022}
    local mid = p.S + C*{-.122,-.043,.272}
    local chest = p.S + C*{-.105,-.015-.091*drop,.146}
    local origin = mix(mix(base,mid,lift),chest,tuck) + C*{-.048*sin(pi*lift),0,0}
    if lift == 0 then return origin,H*ry(-90)*rz(21) end
    return origin,C*ry(-90-110*ease(f,645,657)+33*tuck)*rz(21*(1-lift))*rx(16*(lift-tuck))
end

function set.holster(p)
    return p.origin + p.seat*{-.224,.035,.036}
end

function set.pistol(p, f)
    local raise = ease(f,703,712)-ease(f,1276,1285)
    local lower = ease(f,712,731)-ease(f,1261,1276)
    local sway = .036*sin((f-817)*.145)*(ease(f,799,822)-ease(f,939,964))
    local C = p.seat
    local R = C*ry(-90)*rz(-90)
    local w = set.holster(p) + C*{-.042*raise-.056*lower,.167*raise-.188*lower,.023*raise+(.116+sway)*lower}
    return w-R*{-.163,.055,.03}, R, w
end

local carry = {
    {0,.236,1.012,.071,-72},{15,.167,1.013,.039,-75},{21,.191,1.024,.184,-46},{32,.262,1.126,.369,-9},
    {67,.299,1.052,.217,-23},{152,.289,1.06,.237,-11},{184,.332,1.16,.347,5},{212,.388,1.034,.36,13},
    {218,.388,1.046,.359,13},{234,.388,1.036,.358,13},{264,.317,1.155,.321,4},{299,.29,1.06,.227,0}
}

--- Hold the can by its loop. Reach the sill for real only the second time.
function set.can(p, f)
    local hand = p.origin + p.seat*{.29,.128,.227}
    if f < 300 then
        local x,y,z,turn = keys(f,carry)
        return p.origin + {x,y-p.origin.y,z},ry(turn)
    end
    if f < 794 or f >= 1558 then
        local second = f >= 1558
        local lift = second and ease(f,1588,1608) or ease(f,472,565)-ease(f,627,683)
        local shake = second and 0 or ease(f,514,529)-ease(f,654,678)
        local tilt = second and ease(f,1599,1615)-ease(f,1627,1637) or ease(f,537,603)-ease(f,622,633)
        local h = mix(hand,vec(.167,1.516,1.495),lift) + vec(.009*sin(.72*f),.014*sin(.54*f),0)*shake
        if second then
            local u = ease(f,1630,1643)
            return mix(h,vec(.399,1.176,1.745),u),ry(-43+116*u)*rx(tilt*39)
        end
        return h,ry(-43*lift)*rx(tilt*24+2.1*shake*sin(.64*f))
    end
    local tap = 0
    for _, t in ipairs(b.TAPS) do tap = tap+pulse(f,t,2.52) end
    local reach = ease(f,952,981)-ease(f,1003,1031)
    local contact = vec(-.08,1.16,apt.DOOR+.022)-ry(168)*prop.TIP
    contact[3] = contact[3]+.067*(1-tap)
    return mix(hand,contact,reach),ry(180-12*reach-13*ease(f,1031,1051))
end

function set.pot(f)
    local lift = ease(f,1657,1680)
    return prop.BASE + {.101*lift,.22*lift,-.20*lift}
end

--- Wrap the thumb around the glass, touch Speaker and slide the fingertips out.
local function speaker(f, phone, C, o, R)
    local grip = ease(f,642,648)
    local tap = pulse(f,665,4)
    local out = ease(f,647,655)-ease(f,686,700)
    local pole = mix(vec(-.76,-1,.2),vec(-1,.015-.35*ease(f,676,687),.15),out)
    local slide = ease(f,686,690)
    pole[2] = pole[2]+.075*(slide-ease(f,690,695))
    local turn = R*ry(-18*slide)*rx(3.36)*ry(8.31)*rz(-21)
    local w = o+R*(vec(.111,.021,-.0022)+slide*vec(.126,-.039,.066))
    local screen = d.spec(w,C*pole,turn*{-1,-.451,.23},turn*{0,.052,-1},"slab")
    screen.thumb = mix(vec(-15.18,75,78),vec(-70,48.15,50.52),tap)
    screen.oppose = -30.51+120.51*tap
    return d.blend(phone,{grip,screen,R*{.042,0,.003}})
end

--- Take the call, draw the pistol, reach for the pot and finally drive.
function set.pose(k, f)
    if f >= 1724 then
        return d.ride(f,true,nil,{0,0,b.distance(f)},nil,{
            yaw=-24*(1-ease(f,1728,1747)), pitch=6*(1-ease(f,1732,1747)), blink=.99*pulse(f,1742,2), smile=.29
        })
    end
    local p = d.body(k,f)
    local C = p.seat
    local o, R = set.cell(p,f)
    local wrist = R*{.035,-.076,.042}
    local phone = d.spec(o+wrist,C*{-.52,-1,.62},R*{-.64,.74,0},R*{0,0,-1},"slab")
    if 642 < f and f < 704 then phone = speaker(f,phone,C,o,R) end
    local w
    o,R,w = set.pistol(p,f)
    local right = d.spec(w,C*{-.62,-1,-.66},R*{1,0,0},R*{0,0,-1},"trigger")
    right = d.blend(phone,{ease(f,690,703),right,C*{-.075,0,.153}})
    if 689 < f and f < 701 then
        right.fwd = mix(right.fwd,C*{.45,-.35,.78},ease(f,689,694)-ease(f,695,701))
        right.palm = mix(right.palm,C*{-.03,1,.15},ease(f,689,694)-ease(f,694,700))
    end
    local loose = d.spec(p.origin+C*{-.302,.009,.115},C*{-.48,-1,-.69},C*{0,-1,.03},C*{1,0,0},"loose")
    right = d.blend(right,{ease(f,1285,1302),loose,C*{-.095,0,.093}})
    o,R = set.can(p,f)
    local left = d.touching("L",o,C*{.73,-1,-.83},R*{-.74,.1,.625},R*{-.05,-1,.05},"hold","pinch")
    if f >= 1643 then
        local function grasp(side, s, arm, a)
            local goal = d.touching(side,set.pot(f)+{s*.117,.067,0},{s*.67,-1,-.47},
                {-s*.37,.017,.992},{-s,.34,-.22},"cup","pinch")
            return d.blend(arm,{ease(f,a,1657),goal,{s*.047,.084,-.082}})
        end
        left = grasp("L",1,left,1643)
        right = grasp("R",-1,right,1635)
    end
    d.repose(p,{L=left,R=right},b.ankles(f))
    p.grip_error = {length(p.P["wrist.R"]-right.wrist),length(p.P["wrist.L"]-left.wrist)}
    return p
end

function set.details(k, m, p)
    local f = p.frame
    if f >= 1724 then
        m:belt(p,1,{0,0,b.distance(f)})
        return
    end
    local o,R = set.cell(p,f)
    m:at(o,R,function() prop.phone(m,f>=665) end)
    if f >= 633 then
        m:at(p.S,p.C,function()
            local shift = .016*ease(f,643,664)
            m:box({-.105,-.176,.137+shift},{.113,.117,.027},"d9cec7","grain",3,8)
            m:box({-.105,-.119,.152+shift},{.114,.008,.006},"ab9686","cloth",3,8)
            m:box({-.105,-.124,.153+shift},{.112,.006,.005},"fffbeb","cloth",3,8)
        end)
    end
    o,R = set.can(p,f)
    m:at(o,R,prop.can)
    if f < 1558 then
        m:at(set.holster(p),p.seat,function()
            m:box({.026,-.159,.051},{.073,.189,.114},"412326","elm",3,8)
            m:box({.026,-.091,.049},{.079,.033,.125},"774435","elm",3,8)
            m:box({.052,-.063,.038},{.032,.274,.068},"502f2a","elm",3,8)
            m:ball({-.016,-.092,.044},.009,"d08f46","metal",10,.75,8)
        end)
        o,R = set.pistol(p,f)
        m:at(o,R,function() m:pistol(0,"prop") end)
    end
end

function set.move(m, f)
    local name = d.shot(f).set
    if name == "entry" then apt.swing(m,f) end
    if name == "bay" or name == "window" or name == "returning" or name == "sill" then
        m:at(set.pot(f),function() prop.plant(m,5*sin(f*.37)*ease(f,1658,1669)) end)
        if 1611 <= f and f < 1634 then
            local o,R = set.can(set.pose("G",f),f)
            local mouth = o+R*prop.TIP
            for j=0,3 do
                for i=0,6 do
                    local t = ((i+f*.23+j*.28)%7)/7
                    if f-6*t >= 1611 and f-6*t <= 1628 then
                        local r = mouth+{.008*j-.014-.123*t,-.048*t-.093*t*t,.025*t+.005*j}
                        m:ball(r,{.007,.019,.007},"aaf7ff","grain",5,.7,-1)
                    end
                end
            end
        end
    end
    if name == "sign" or (1549 <= f and f < 1558) then prop.hanger(m,f-b.SIGN) end
    if name == "street" then m:at(prop.POT+{0,0,b.distance(f)},function() prop.seat(m,f-b.BELT) end) end
end

function set.car(f)
    local name = d.shot(f).set
    if name == "street" then
        local distance = b.distance(f)
        return {pos={0,0,distance},controls={travel=distance},glass=false}
    end
    if name == "window" or name == "bay" or name == "returning" then
        return {pos={-2.4,-.445,7.615},rot=ry(174),glass=.64}
    end
end

function set.extra(f)
    local spots = {d.shadow(set.pot(f),{.127,.115},.81)}
    if 1640 <= f and f < 1676 then spots[2] = d.shadow({.399,.952,1.745},{.121,.11},.75) end
    return spots
end

function set.values(f)
    return {lamp=(f < b.OFF or f >= b.ON) and 1 or 0, room=d.shot(f).set ~= "street" and 1 or 0}
end

local function light(base, changes)
    for k,v in pairs(base) do if changes[k] == nil then changes[k] = v end end
    return changes
end

local moon = light(lights.night,{cool={.53,.525,.715},warm={.53,.377,.195},sun={-.36,.68,.58},car={1.1,.847,1.06}})
local amber = light(moon,{cool={.645,.57,.67},warm={.65,.414,.32},sun={.61,.72,.21}})
set.sets = {
    home=apt.background,board=apt.ironing,sofa=apt.sofa,entry=apt.entry,sign=apt.close,close=apt.close,
    corridor=apt.corridor,window=apt.bay,sill=apt.sill,bay=apt.bay,returning=apt.bay,street=apt.street
}
set.light = {}
for name in pairs(set.sets) do set.light[name] = name == "street" and amber or moon end

return set
