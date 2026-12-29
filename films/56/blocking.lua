local b = {
    OFF = 621, HEEL = 854, TAPS = {985, 995}, SIGN = 1500, ON = 1551,
    BACK = 1571, DRINK = 1606, BELT = 1676, DRIVE = 1733, END = 1791
}

--- The coupe pulls away from the curb.
function b.distance(f)
    return 1.11 * (math.max(f - b.DRIVE, 0) / 30)^2
end

--- Pull up from the windscreen as the car leaves.
function b.camera(f, shot)
    local d = b.distance(f)
    local e = ease(f, b.DRIVE + 6, b.END)
    return vec(-.056-.996*e, 1.405+.25*e, 2.57+3.45*e+d), vec(0, .914-.062*e, d), 37+5*e
end

local steps = {
    right = {{-5,16,-.635,.105},{39,59,-.241,.078},{321,330,-.116,.051},{332,353,.76,.226},{372,393,1.18,.081}},
    left = {{14,39,-.384,.105},{302,326,.132,.087},{351,374,1.093,.144}},
    returnRight = {{811,833,.82,.078},{861,881,.024,.096}},
    returnLeft = {{791,812,.98,.095},{831,b.HEEL,.51,.106},{873,898,-.311,.112}},
    lastRight = {{1555,1578,.771,.249},{1595,1610,1.224,.075}},
    lastLeft = {{1576,1594,1.12,.145}},
    doorRight = {{860,880,-1.48,.079}},
    doorLeft = {{880,898,-1.685,.065}}
}

local function step(f, z, path)
    local y = 0
    for _, row in ipairs(path) do
        local a, stop, finish, lift = table.unpack(row)
        local u = ease(f, a, stop)
        z = mix(z, finish, u)
        y = y + lift * math.sin(u * math.pi)
    end
    return {z, y}
end

--- Keep the heels planted between strides across the rug, boards and doorstep.
function b.feet(f)
    if f < 794 then
        return {step(f, -1.05, steps.right), step(f, -1.23, steps.left)}
    elseif f < 872 then
        return {step(f, 1.177, steps.returnRight), step(f, 1.38, steps.returnLeft)}
    elseif f < 1558 then
        return {step(f, -1.036, steps.doorRight), step(f, -1.261, steps.doorLeft)}
    end
    return {step(f, -.11, steps.lastRight), step(f, .117, steps.lastLeft)}
end

function b.walk(f)
    local feet = b.feet(f)
    local r, h = table.unpack(feet[1])
    local l, k = table.unpack(feet[2])
    local z = (r+l)*.5 + .11*ease(f,1636,1654)
    local y = .957 - .56*math.max(0,math.abs(r-l)*.5-.115)^1.36 + .052*(k+h)
    local yaw = 0
    local x = .023*math.sin(f*.119)*math.min(1,(h+k)*9)
    if f >= 794 and f < 1558 then
        yaw = 180-29*ease(f,867,895)
        x = x-.08*ease(f,868,892)
    end
    return {x,y,z,yaw}
end

function b.ankles(f)
    local yaw = f >= 794 and f < 1558 and 180 or 0
    local out = {}
    for i, foot in ipairs(b.feet(f)) do
        local z, h = table.unpack(foot)
        local right = i == 1
        local s = right and -1 or 1
        local u = right and ease(f,865,881) or ease(f,880,898)
        local a = yaw
        if f >= 872 and f < 1558 and (right or f >= 880) then a = a - 29*u end
        local x = s*.115*(yaw == 0 and 1 or -1)
        if yaw ~= 0 and f >= 872 then x = x - .073*u end
        local turn = ry(a+6*s)
        out[right and "R" or "L"] = {vec(x,.092+h,z), turn*rx(math.min(12,h*70)), null}
    end
    return out
end

local headKeys = {
    {0,6,8,0},{21,4,0,-5},{41,-6,-6,-2},{65,-9,1,2},{109,-6,3,0},
    {128,15,5,1},{168,24,7,0},{198,7,18,1},{222,6,20,-3},{244,-5,0,4},
    {269,-5,1,4},{298,-3,5,1},{325,-5,22,0},{363,-7,20,0},{381,-6,6,-4},
    {407,-7,3,-3},{430,-11,11,-6},{464,-7,9,-4},{489,-5,3,-3},{513,-6,4,0},
    {531,14,7,0},{555,35,2,1},{599,37,2,2},{627,48,-1,-1},{644,38,1,0},
    {664,4,27,-3},{681,0,23,1},{707,19,7,0},{731,24,2,-1},{772,31,3,-3},
    {791,32,1,0},{793,32,1,0},{794,-13,3,0},{824,-9,3,0},{871,-5,2,0},
    {884,1,3,0},{900,-15,32,-6},{909,-14,31,-6},{922,11,6,3},{951,12,4,0},
    {967,1,21,-1},{979,7,12,-4},{1001,11,4,1},{1036,9,2,1},{1065,11,2,-4},
    {1089,5,0,-6},{1134,7,1,1},{1163,9,1,2},{1197,11,-3,3},{1235,11,-1,0},
    {1255,11,1,0},{1277,-14,33,1},{1298,-12,29,1},{1317,13,3,0},{1355,11,1,1},
    {1384,9,3,-1},{1418,7,4,0},{1459,6,3,-2},{1478,4,2,1},{1491,1,-6,-3},
    {1505,5,2,-3},{1558,0,20,0},{1603,-4,22,-5},{1658,-8,18,3},
}

local eyeKeys = {
    {0,0,0},{30,2,3},{50,2,1},{114,3,1},{121,21,-7},
    {155,9,-4},{165,17,-2},{187,5,-18},{211,2,-19},{237,-6,1},
    {273,-2,-2},{311,-4,-19},{366,1,-19},{382,7,-1},{417,7,-4},
    {423,-16,-2},{437,-5,1},{475,4,0},{516,3,0},{523,23,-5},
    {563,12,-3},{616,10,-4},{625,18,1},{648,11,2},{656,-4,-20},
    {687,-2,-19},{697,17,-1},{822,15,-5},{825,5,-3},{882,5,-4},
    {888,-17,-24},{907,-9,-21},{913,19,-4},{923,11,-1},{950,12,-2},
    {957,4,-23},{976,2,-16},{984,17,-4},{1020,13,-1},{1062,14,0},
    {1071,21,3},{1095,13,0},{1118,15,-2},{1131,18,1},{1193,12,-2},
    {1253,13,-1},{1260,-14,-25},{1295,-9,-19},{1303,22,-1},{1330,11,1},
    {1412,13,1},{1456,15,-1},{1476,1,1},{1498,-7,1},{1559,1,-12},
}

local faceKeys = {
    {0,.28,-.14},{49,-.41,-.49},{126,-.53,-.42},{171,.19,-.2},{216,.78,-.54},
    {254,.32,-.39},{282,.11,-.5},{373,.48,-.22},{417,.63,-.41},{457,-.26,-.21},
    {500,-.16,-.24},{520,.69,-.48},{597,.24,-.47},{625,1,-.57},{680,.61,-.46},
    {745,.19,-.32},{815,.38,-.3},{863,.77,-.47},{910,.45,-.2},{936,-.39,-.35},
    {1000,-.35,-.17},{1068,.52,-.32},{1112,.61,-.36},{1130,-.5,-.48},{1204,.33,-.15},
    {1260,-.13,-.3},{1292,.59,.02},{1341,.07,.11},{1399,-.46,-.14},{1448,-.47,-.34},
    {1494,-.79,-.66},{1587,.16,.19},
}

local blinks = {78,226,330,420,471,587,681,760,915,1008,1128,1211,1270,1311,1398,1460,1630}

--- Gus looks first, then turns his head, keeping his chin down when Marv asks for quiet.
function b.base(actor, f, events, speech)
    if actor ~= "G" then return nil end
    local x,y,z,yaw = table.unpack(b.walk(f))
    local head,chin,tilt = keys(f,headKeys)
    local side,up = keys(f,eyeKeys)
    local sniff = pulse(f,41,5)+pulse(f,1491,6)
    local nerves = ease(f,410,435)-ease(f,910,934)
    local fear = ease(f,508,533)-ease(f,897,917)
    local dead = ease(f,1107,1139)-ease(f,1497,1511)
    local brow,sour = keys(f,faceKeys)
    local bend = 4*nerves+4*fear+6*(ease(f,969,982)-ease(f,1009,1031))+16*ease(f,1597,1650)
    local blink = 0
    for _,t in ipairs(blinks) do blink = math.max(blink,pulse(f,t,2.22)) end
    return {
        x=x, y=y+.003*math.sin(f*.131), z=z, hips=yaw, by=yaw+head*.36,
        bx=bend+1.32*math.sin(f*.086)-2.8*sniff, bz=1.4*math.sin(f*.061),
        pitch=chin+.74*math.sin(f*.151), yaw=yaw+head, roll=tilt,
        brow=brow-.19*sniff, smile=sour-.28*sniff, blink=math.max(blink,.59*sniff)+.076*dead,
        gazeX=side, gazeY=up, seat=0
    }
end

return b
