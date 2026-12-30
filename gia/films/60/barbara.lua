--- The most wanted arms dealer in the world. An ordinary guest, drawn a third larger than life about the
--- spot he stands on, with an overcoat, a fur collar, a scar and eyebrows that can be read across a street.
local d = require("house.drawing")
local g = require("house.guest")
local prop = require("things")
local barbara = {SCALE=1.30}
local sides = {-1,1}
local CLOTH,HAIR,GOLD,FLESH,SCAR,STEELHAIR = 60,61,68,62,72,74
local coat,edge,fur,wool,trouser = "6b2233","45151f","2a2226","26252c","2b2930"

function barbara.paint(id)
    return {}
end

function barbara.cast(id,maps)
    return {id=id,fit={adapter="formal",seed=6017,tie=false,ring=false,hand="b9714b"}}
end

function barbara.pose(row,f)
    return g.pose(row,f)
end

--- The spot on the ground everything grows from.
function barbara.ground(p)
    return p.ground and vec(p.ground) or vec(p.origin[1],0,p.origin[3])
end

--- Where a point of the ordinary body really is, and the other way round.
function barbara.big(p,v)
    local o = barbara.ground(p)
    return o+(vec(v)-o)*barbara.SCALE
end

function barbara.small(o,v)
    return o+(vec(v)-o)/barbara.SCALE
end

local function grown(m,p,fn)
    local o = barbara.ground(p)
    m:at(o*(1-barbara.SCALE),identity()*barbara.SCALE,fn)
end

--- The house haircut in steel grey, a finger thicker so that it covers the hair he was born with. In millimetres.
local line = {{0,60,98},{18,64,94},{37,61,83},{46,56,73},{53,41,60},{59,38,50},{68,8,32},{71,-20,22},{74,-24,13},{74,4,10},{74,13,-5},{76,6,-26},{68,-31,-44},{56,-52,-65},{29,-58,-86},{0,-65,-96}}
local rings = {{81,59,104,0},{82,79,99,-3},{65,106,84,-9},{42,118,55,-11},{9,122,15,-7}}
local back = {0,6,14,13,8,2,0}
local clumps = {
    {{{42,59,72},{32,91,85},{-9,106,86},{-45,93,79},{-58,71,61},{-63,49,54}},{7,21,26,20,14,2},"9b9b9f"},
    {{{32,70,78},{17,87,95},{-3,88,99},{-26,76,99},{-45,67,84},{-54,64,68}},{7,12,14,13,10,3},"b4b4b6"},
    {{{0,86,97},{-25,82,98},{-40,65,92},{-44,46,86},{-56,35,70}},{8,9,11,7,.3},"8d8d92"},
    {{{-35,82,85},{-58,81,73},{-68,61,54},{-75,46,30},{-79,41,8},{-78,54,-18}},{6,13,17,13,9,.5},"b2b1b2"},
    {{{33,65,83},{53,78,68},{69,63,48},{78,49,11},{78,44,-18},{70,47,-41}},{5,15,17,14,11,2},"aaa9ab"},
    {{{48,53,69},{66,49,49},{76,29,21},{77,23,-4},{78,33,-21}},{3,9,10,8,1},"d9d7d4"},
    {{{-49,55,70},{-63,52,55},{-74,36,33},{-77,20,11},{-81,22,-16}},{3,11,10,8,1},"dddbd8"},
    {{{-62,18,-45},{-70,-8,-47},{-66,-36,-52},{-56,-49,-56}},{7,12,9,2},"c3c1c0"},
    {{{62,18,-45},{70,-8,-47},{66,-36,-52},{56,-49,-56}},{7,12,9,2},"c3c1c0"},
    {{{-60,42,52},{-52,56,66},{-42,64,80},{-22,67,92},{0,66,98},{22,68,93},{40,64,81},{52,52,66},{60,40,51}},{3,7,9,9,9,9,9,8,3},"94949a"},
    {{{-58,60,58},{-44,74,79},{-22,79,91},{0,79,96},{22,79,92},{43,74,80},{57,60,60}},{4,8,8,8,8,8,4},"8b8b90"},
    {{{52,47,63},{60,37,52},{68,11,35},{71,-14,25},{73,-26,17}},{4,7,7,6,2},"a3a3a7"},
    {{{-52,47,63},{-60,37,52},{-68,11,35},{-71,-14,25},{-73,-26,17}},{4,7,7,6,2},"a3a3a7"},
    {{{66,34,44},{74,8,33},{75,-14,27},{72,-28,24}},{6,8,7,2},"dedcd9"},
    {{{-66,34,44},{-74,8,33},{-75,-14,27},{-72,-28,24}},{6,8,7,2},"dedcd9"}
}
local function thick(v,more) return vec(v[1]*.001055*(1.030+more),v[2]*.001055+.003+more*.09,v[3]*.001055*(1.022+more)) end

local function silver(m)
    local random,rows = rng(719),{{},{},{},{},{},{},{},{}}
    for i=1,2*#line-2 do
        local j = i-#line
        local v = line[math.abs(j)+1]
        local a = math.atan(j<0 and -v[1] or v[1],v[3])
        local root = vec(j<0 and -v[1] or v[1],v[2]+2*sin(4*a+.3)-3*cos(7*a)+2*cos(a),v[3])
        rows[1][i],rows[2][i] = vec(root[1]*.93,root[2],root[3]*.918),root
        for k,r in ipairs(rings) do
            local p = vec(r[1]*sin(a)+r[4],r[2]+(k<5 and 9*cos(a)-6*sin(3*a) or 0),r[3]*cos(a)-7)
            if k==1 then p = mix(root,p,.42) p = vec(p[1]*1.06,p[2],p[3]*1.044) end
            if k<5 then p = p+vec(random:uniform(-2,2),random:uniform(-2,2),random:uniform(-2,2)) end
            rows[k+2][i] = p
        end
        for k=1,7 do
            local out = back[k]*clip(-2*cos(a),0,1)+(k<3 and 2 or 0)
            rows[k][i] = thick(rows[k][i]+vec(out*sin(a),k<3 and -3.5 or 0,out*cos(a)),k>2 and .042 or .026)
        end
        rows[8][i] = thick({0,125,-9},.038)
    end
    m:rings({rows[1],rows[2],rows[3]},"8f8e91","locks",.5,STEELHAIR,{4,1})
    m:rings({rows[3],rows[4],rows[5]},"9d9ca0","locks",.8,STEELHAIR,{4,1})
    m:rings({rows[5],rows[6],rows[7],rows[8]},"a7a6a9","locks",.8,STEELHAIR,{4,1})
    for n,v in ipairs(clumps) do
        local path,fat = {},{}
        for i,q in ipairs(v[1]) do
            local y,k = q[2],1.09
            if n<5 then y,k = 81+(y-73)*.81,.98 end
            path[i],fat[i] = thick({q[1],y,q[3]},.034),v[2][i]*.001055*k
        end
        m:tube(path,fat,v[3],"locks",8,.6,STEELHAIR,{1,1})
    end
end

--- Heavy black brows that move further than most, a moustache and a scar down the left side. The brows sit
--- low and close when he is himself and stop just under his hair. His forehead folds over them.
local function face(m,p)
    local rise = clip(p.rise or p.brow or 0,-1,1.15)
    local up,inner = .012*rise,.014*rise
    for _,s in ipairs(sides) do
        m:tube({{s*.010,.021+inner,.1125},{s*.024,.031+up,.1120},{s*.041,.036+up*1.10,.1055},{s*.057,.032+up*1.05,.0945},{s*.069,.022+up*.85,.0815}},
            {.0058,.0092,.0096,.0078,.0032},"17100f","grain",10,.5,HAIR)
        for i=1,2 do
            local fold = clip(rise-.35*i,0,.6)
            if fold>.05 then
                local y = .050+.008*i
                m:tube({{0,y-.001,.1075},{s*.022,y+.001,.1060},{s*.044,y-.001,.0985}},{.0016*fold+.0002,.0018*fold+.0002,.0004},"5e2f1c","grain",6,.5,FLESH)
            end
        end
        m:tube({{s*.002,-.0565,.1175},{s*.016,-.0570,.1165},{s*.032,-.0625,.1095},{s*.045,-.0750,.0990},{s*.050,-.0920,.0890}},
            {.0085,.0120,.0110,.0082,.0030},"2a211f","grain",10,.5,HAIR)
    end
    for _,v in ipairs{{.0042,"8e3b2c",-.0008},{.0021,"e9b49c",.0012}} do
        local r,c,out = table.unpack(v)
        m:tube({{.0400,.068,.0985+out},{.0425,.054,.1015+out},{.0445,.042,.1020+out}},{r*.4,r,r*.8},c,"flat",7,.6,SCAR)
        m:tube({{.0470,-.016,.0975+out},{.0490,-.030,.0970+out},{.0480,-.046,.0960+out},{.0440,-.062,.0945+out}},{r*.7,r,r*.9,r*.3},c,"flat",7,.6,SCAR)
    end
end

--- A black roll neck from the coat up to his jaw, whichever way his head goes.
local function rollneck(m,p)
    local S,C,H,R = vec(p.chest),p.C,p.H,p.R.head
    local rim,band = transpose(C)*(H+R*vec(0,-.098,-.020)-S),vec(-.005,.084,.051)
    local function ring(u,more)
        local k = 1-u
        local a,e,z = k^3+3*u*k^2,3*u^2*k,u^3
        local at = rim*a+vec(0,-.021,-.013)*(3*u*k^2)+(band+vec(0,.016,.015))*e+band*z
        return {S+C*at,slerp(R*rx(26),C*rx(16),u),.060*a+.055*e+.072*z+more,.069*a+.075*e+.082*z+more}
    end
    m:hoops({{S+C*vec(0,-.150,.030),C,.170,.140},{S+C*vec(0,-.030,.034),C,.140,.130},ring(1,.016),ring(.8,.013),ring(.6,.012),ring(.4,.011),ring(.2,.010),ring(.06,.009)},
        wool,"rib",24,.7,CLOTH,{7,3})
    m:hoops({ring(.62,.013),ring(.60,.023),ring(.42,.026),ring(.20,.024),ring(.08,.021),ring(.05,.010)},wool,"rib",24,.7,CLOTH,{7,1})
end

--- Fur round the neck and down both edges, open in front.
local function collar(m,p)
    m:at(vec(p.chest),p.C,function()
        local path,fat = {},{}
        for i=0,28 do
            local a = -2.74+5.48*i/28
            local front = math.max(0,-cos(a))
            path[i+1] = {.140*sin(a),.058+.030*cos(a)-.150*front^1.5,.014-.104*cos(a)+.066*front}
            fat[i+1] = .050+.005*sin(5*a)+.004*sin(11*a)
        end
        m:tube(path,fat,fur,"cloth",14,.7,HAIR,{3,8})
        for _,s in ipairs(sides) do
            m:tube({{s*.056,-.075,.160},{s*.076,-.150,.172},{s*.074,-.215,.176},{s*.062,-.265,.176},{s*.052,-.295,.172}},{.052,.050,.040,.024,.002},fur,"cloth",14,.7,HAIR,{3,5})
        end
    end)
end

local function overcoat(m,p)
    local S,C,P = vec(p.chest),p.C,p.P
    local flat = p.R.root
    local hip = P.root+flat*vec(0,.02,.018)
    local mid = mix(hip,S,.50)+C*vec(0,0,.016)
    local feet = (P["foot.L"]+P["foot.R"])*.5
    local knee = (P["lowerleg01.L"]+P["lowerleg01.R"])*.5
    local down = mix(knee,feet,.46)
    m:hoops({
        {down+flat*vec(0,-.010,.004),flat,.272,.232},{down+flat*vec(0,0,.004),flat,.278,.238},
        {mix(knee,hip,.22)+flat*vec(0,0,.004),flat,.266,.230},{hip+flat*vec(0,-.10,.006),flat,.254,.216},
        {hip+flat*vec(0,.08,0),slerp(flat,C,.20),.238,.196},{mix(hip,mid,.60),slerp(flat,C,.48),.232,.188},{mid,slerp(flat,C,.75),.236,.184},
        {S+C*vec(0,-.190,.018),C,.244,.178},{S+C*vec(0,-.110,.014),C,.250,.168},{S+C*vec(0,-.050,.008),C,.240,.150},
        {S+C*vec(0,-.004,.002),C,.206,.130},{S+C*vec(0,.034,-.002),C,.160,.112},{S+C*vec(0,.062,-.002),C,.118,.094}
    },coat,"cloth",30,.75,CLOTH,{3,3})
    for i=0,3 do
        local u = i/3
        local o = mix(S+C*vec(0,-.345,.202),hip+flat*vec(0,-.050,.226),u)
        local r = slerp(C,flat,u)
        for _,s in ipairs(sides) do m:at(o+r*vec(s*.064,0,-.008),r,function() m:ball({0,0,0},{.0160,.0160,.0090},"f0bd57","flat",14,.6,GOLD) end) end
    end
    m:tube({S+C*vec(.004,-.330,.186),mix(S+C*vec(.004,-.300,.202),hip+flat*vec(.004,-.02,.220),.6),hip+flat*vec(.004,-.06,.222),mix(knee,hip,.22)+flat*vec(.006,0,.236),down+flat*vec(.010,.02,.242)},.0050,edge,"cloth",6,.5,CLOTH)
end

local function sleeves(m,p,only)
    local P,C = p.P,p.C
    for _,s in ipairs(only or sides) do
        local side = s==1 and ".L" or ".R"
        local sh,el,w = P["upperarm01"..side],P["lowerarm01"..side],P["wrist"..side]
        m:tube({sh+C*vec(-.095*s,.010,0),sh+C*vec(-.050*s,.012,0),sh+C*vec(-.008*s,-.002,0),mix(sh,el,.10)+C*vec(.012*s,0,0),mix(sh,el,.30)+C*vec(.008*s,0,0),mix(sh,el,.72),el,mix(el,w,.45),mix(el,w,.84)},
            {.052,.078,.094,.101,.098,.088,.083,.075,.068},coat,"cloth",18,.75,CLOTH,{2,3})
        m:tube({mix(el,w,.64),mix(el,w,.66),mix(el,w,.87),mix(el,w,.89)},{.071,.080,.074,.062},edge,"cloth",18,.6,CLOTH)
        m:tube({mix(el,w,.84),mix(el,w,.96)},{.048,.039},wool,"rib",14,.6,CLOTH)
    end
end

--- Trousers and shoes. The overcoat covers most of them.
local function legs(m,p)
    local P = p.P
    for _,s in ipairs(sides) do
        local side = s==1 and ".L" or ".R"
        local hip,knee,ankle = P["upperleg01"..side],P["lowerleg01"..side],P["foot"..side]
        m:tube({mix(knee,ankle,.10),mix(knee,ankle,.24),mix(knee,ankle,.6),ankle+vec(0,.012,0)},{.066,.080,.079,.084},trouser,"cloth",14,.7,CLOTH,{2,3})
        m:at(ankle,p.R["foot"..side],function()
            m:lathe({0,-.092,.052},{{0,0,0},{0,.062,.146},{.022,.064,.148},{.024,.058,.140},{.062,.052,.118,0,-.012},{.100,.050,.074,0,-.040},{.112,0,0,0,-.040}},"191416","grain",20,.6,HAIR,nil,nil,nil,nil,.80)
        end)
    end
end

--- Where the ring sits on the forefinger, in the ordinary body.
function barbara.knuckle(p,finger)
    local a,c,w = p.P[finger.."-1.R"],p.P[finger.."-2.R"],p.P["wrist.R"]
    return w+(mix(a,c,.62)-w)*.84,norm(c-a)
end

--- Gold with a red stone on the forefinger of the right hand, and a plain one next to it.
local function rings(m,p)
    local _,palm = d.hand_axes(p,"R")
    for _,v in ipairs{{"finger2",.0130},{"finger4",.0120}} do
        local q,way = barbara.knuckle(p,v[1])
        m:tube({q-way*.0050,q-way*.0030,q+way*.0030,q+way*.0050},{v[2]*.93,v[2]*1.03,v[2]*1.03,v[2]*.93},"f0b93c","metal",18,.6,GOLD)
        m:ball(q-palm*(v[2]+.002),{.0070,.0070,.0070},v[1]=="finger2" and "b3162b" or "ffe08a","metal",10,.6,GOLD)
    end
end

--- Only the arm he holds up, for the picture through his own eyes.
function barbara.arm(m,p)
    grown(m,p,function()
        m:hands("B",p,"R")
        sleeves(m,p,{-1})
        rings(m,p)
    end)
end

function barbara.build(m,actor,p)
    grown(m,p,function()
        g.build(m,actor,p)
        m:at(p.H,p.R.head,function() m:part("silver",silver) face(m,p) end)
    end)
end

function barbara.dress(m,actor,p)
    grown(m,p,function()
        legs(m,p)
        rollneck(m,p)
        overcoat(m,p)
        collar(m,p)
        sleeves(m,p)
        rings(m,p)
        if p.barrel then
            local o,R = prop.hold(p.P["wrist.R"],p.barrel)
            m:at(o,R,function() prop.pistol(m) prop.flash(m,p.since,transpose(R)*vec(0,1,0)) end)
        end
    end)
end

return barbara
