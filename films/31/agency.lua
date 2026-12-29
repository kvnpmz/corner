local street = require("house.street")
local box, building, car = street.box, street.building, street.car
local agency = {}
local sin, pi = math.sin, math.pi
local sides = {-1,1}

--- Put a copper lantern above the clock tower at the far bend.
local function tower(m)
    box(m,0,10.2,0,4.32,20.4,4.24,"bf8a61")
    for _,y in ipairs{16.3,19.92,20.45,23.9} do box(m,0,y,0,4.756,.38,4.82,"e6c28a") end
    for _,x in ipairs{-1.8,0,1.8} do
        for _,z in ipairs{-1.8,1.8} do box(m,x,22,z,.59,3.91,.62,"d6a878") end
    end
    m:tube({{0,23.2,0},{0,21.41,0}},{.46,1.1},"675535","metal",9,.29,-11)
    m:tube({{0,24,0},{0,28.8,0}},{3.32,.075},"477066","metal",8,.19,-11)
    m:ball({0,28.72,0},.315,"f4b645","metal",8,.53,-11)
    m:tube({{0,18.26,2.13},{0,18.26,2.25}},1.338,"f5d79e","plaster",16,.3,-11)
    for angle=0,330,30 do
        m:at({0,18.26,2.28},rz(angle),function() box(m,0,1.07,0,.075,.24,.06,"453a36") end)
    end
    for _,angle in ipairs{76,-12} do
        m:at({0,18.26,2.28},rz(angle),function() box(m,0,.44,0,.108,.88,.05,"453a36") end)
    end
end

local function pavement(m,side,curb)
    for z=-50,43 do
        if not (z >= -26 and z < -19 or z >= 22 and z < 29) then
            box(m,curb+side*1.823,-.084,z,3.66,.171,1.02,"bc9e83")
            box(m,curb+side*.073,.039,z,.148,.093,.984,"e3c6a5")
            if z%4 == 2 and z ~= 2 then
                local at = vec(curb+side*.199,0,z)
                m:tube({at,at+{0,.584,0},at+{0,.62,0}},{.096,.069,.058},"36444b","metal",8,.4,-11)
                m:tube({at+{0,.414,0},at+{0,.517,0}},.075,"d2a766","metal",8,.3,-11)
            end
            if z%12 == 6 then
                m:at({curb+side*.573,0,z},function()
                    box(m,0,2,0,.089,4,.089,"2f3739")
                    box(m,-side*.33,3.97,0,.725,.09,.155,"372d26")
                    box(m,-side*.68,3.89,0,.302,.19,.473,"edcb99")
                end)
            end
        end
    end
end

--- Build both sides of the street, leaving space at the kerb for the agents' coupe.
function agency.draw(m)
    local random = rng(88)
    m:quad({{-19,0,-62},{9,0,-62},{9,0,52},{-19,0,52}},"ffffff","setts",{7,28.5},nil,-12)
    for _,side in ipairs(sides) do
        local x = side == -1 and -9.5 or 4.35
        for i=-6,5 do
            if i ~= -3 and i ~= 3 then
                m:at({x+side*random:uniform(-.12,.23),0,i*8+1.5},ry(-90*side),function()
                    building(m,i == 0 and side == 1 and 0 or 1+(i+side*2)%8,random,math.abs(i)>3)
                end)
            end
        end
        pavement(m,side,side == 1 and 1.257 or -6.51)
    end
    for _,bend in ipairs{{10,-43},{170,38}} do
        local angle,z = table.unpack(bend)
        for j=-2,2 do
            m:at({j*7.84-2,0,z+j*1.12},ry(angle),function() building(m,(j+3)%8,random,true) end)
        end
    end
    m:at({-2.96,0,-36.4},tower)
    local paints = {"668489","be6032","d4b876","9a4237","396155"}
    for i,z in ipairs{-35,-29,-17,-11,-4,2,8,13,19,32} do
        car(m,{-5.39,0,z},paints[(i-1)%5+1],i == 4)
    end
    paints = {"698881","ecdcaf","465365"}
    for i,z in ipairs{-36,-29,-16,31} do
        car(m,{.06,0,z},paints[(i-1)%3+1],i == 2)
    end
end

--- Build a yellow motor scooter and the lower half of its rider.
local function vespa(m)
    for _,z in ipairs{-.505,.614} do
        m:tube({{-.076,.254,z},{.076,.254,z}},.257,"211e24","grain",12,.42,-11)
        m:tube({{-.079,.254,z},{.079,.254,z}},.163,"c5a788","metal",10,.34,-11)
    end
    m:ball({0,.483,-.299},{.316,.281,.55},"e6a329","metal",9,.49,-11)
    m:ball({0,.746,-.216},{.281,.116,.419},"453436","grain",9,.49,-11)
    m:tube({{0,.403,-.05},{0,.344,.41},{0,.947,.652},{0,1.045,.67}},{.172,.183,.214,.164},"db9727","metal",9,.54,-11)
    m:ball({0,1.503,.141},{.164,.102,.171},"263443","metal",10,.47,-11)
    m:tube({{-.125,1.527,.251},{.116,1.527,.251}},.009,"91aaa4","metal",6,.36,-11)
    m:ball({0,1.386,.084},{.129,.088,.124},"db9727","metal",9,.5,-11)
    m:ball({0,1.03,.797},.115,"fff9bf","metal",9,.54,-11)
    m:tube({{-.395,1,.611},{.395,1,.611}},.032,"2d2521","metal",7,.31,-11)
    m:ball({0,1.585,.076},{.171,.158,.184},"ffdb8b","metal",9,.34,-11)
    for _,s in ipairs(sides) do
        m:tube({{s*.11,.81,0},{s*.22,.72,.299},{s*.23,.447,.242}},{.117,.095,.06},"373849","cloth",7,.54,-11)
        m:tube({{s*.168,1.262,.058},{s*.295,1.055,.312},{s*.332,1.015,.62}},{.087,.069,.045},"d06731","cloth",7,.45,-11)
        m:ball({s*.332,1.015,.62},.059,"b87d52","grain",6,.3,-11)
    end
end

local tones = {"9f5d43","cc8864","8e5641","ce9873","a0735b"}
local coats = {"9e4434","8d7a32","517b81","ded0a6","4e6545","473649","af705d","5f555d"}
local trousers = {"423943","a58962","36475a"}
local haircuts = {"382624","5c412f","241f27","ab7041"}
local bags = {"945331","997151","ca9544"}

local function section(m,i,part)
    local tone,coat = tones[i%5+1],coats[i%8+1]
    if part == "body" then
        local hair = haircuts[i%4+1]
        m:tube({{0,-.08,0},{0,.28,0},{0,.438,0},{0,.523,0}},{.152,.163,.202,.082},coat,"cloth",7,.32,-11)
        m:tube({{0,.46,0},{0,.618,0}},.077,tone,"flesh",6,.62,-11)
        m:ball({0,.677,.021},{.104,.139,.119},tone,"flesh",8,.37,-11)
        m:ball({0,.748,-.006},{.115,.095,.135},hair,"grain",8,.43,-11)
        for _,j in ipairs(sides) do
            m:ball({.071*j,.726,.047},{.042,.064,.071},hair,"grain",5,.37,-11)
            m:ball({j*.038,.689,.125},{.025,.007,.008},"281912","grain",5,.36,-11)
        end
        m:ball({0,.654,.13},{.019,.026,.022},tone,"grain",5,.46,-11)
        box(m,0,.612,.12,.055,.009,.017,"753c2a")
        if i%4 == 0 then m:ball({0,.626,-.07},{.126,.159,.09},hair,"grain",7,.53,-11) end
    elseif part == "arm" then
        m:tube({O,{0,-.245,-.03},{0,-.492,.044}},{.077,.062,.045},coat,"cloth",6,.43,-11)
        m:ball({0,-.525,.062},{.04,.083,.049},tone,"grain",5,.34,-11)
        if i%3 ~= 1 then box(m,0,-.73,.062,.136,.298,.286,bags[i%3+1],"cloth") end
    elseif part == "leg" then
        m:tube({O,{0,-.394,.032},{0,-.829,0}},{.103,.077,.058},trousers[i%3+1],"cloth",6,.4,-11)
        m:ball({0,-.851,.066},{.069,.054,.135},"312223","grain",6,.33,-11)
    elseif part == "car" then
        car(m,O,coat,i%5 == 1)
    elseif part == "vespa" then
        vespa(m)
    end
end

--- Pass the agency once per walk or drive, with each stride planted on the kerb.
function agency.streetlife(m,f)
    local function add(i,part,o,r)
        m:at(o,r,function()
            m:part("agency"..i..part,function() section(m,i,part) end)
        end)
    end
    local t = f/30
    for i=0,31 do
        local direction = (-1)^(i//2)
        local z = (i//4)*10.6-39 + direction*(.78+.074*(i%5))*t + 2*sin(i*7)
        if z >= -44 and z <= 37 then
            local x
            if i%2 == 1 then
                x = 2.068+(direction>0 and .73 or 0)
            else
                x = -8.39+(direction>0 and .77 or 0)
            end
            x = x+.147*sin(z*.54+i)
            if i%2 == 1 then x = x-.279*math.exp(-((z-2.6)/3)^2) end
            local r = ry(direction>0 and 0 or 180)
            local stride = .56
            local phase = z*direction/stride
            local h = .92+.015*sin(phase*pi)^2
            local pos = vec(x,h,z)
            add(i%8,"body",pos,r*ry(7*sin(phase*pi)))
            for _,s in ipairs(sides) do
                local u = (phase+(s==1 and 1 or 0))%2
                local swing = ease(u,1,2)
                local front = (.5-u+swing*2)*stride
                local a = rx(-math.deg(math.asin(front/.849)))
                local foot = pos+r*{s*.089,.905-h+.081*sin(pi*swing),front}
                add(i%8,"leg",foot+(r*a)*Y*.905,r*a)
                add(i%8,"arm",pos+r*{s*.196,.437,0},r*rx(36*front))
            end
            m:ball(pos+{0,-h+.019,0},{.23,.008,.34},"665146","grain",6,.2,-11)
        end
    end
    for i=0,12 do
        local x = (-14+5.72*(t-4.79*i))*(-1)^i
        if x > -13 and x < 9 then add(i%7,"car",{x,0,-22.5-i%2*2.6},ry(90*(-1)^i)) end
    end
    for j,start in ipairs{6.4,11.8,20.2,32.1,42.65,50.4,57} do
        local i = j-1
        local z = (t-start)*(6+i*.47)
        if z > -38 and z < 31 then add((i+2)%7,"car",{-2.31,0,z},ry(0)) end
    end
    local z = (t-.2)*7.6
    if z < 37 then
        local q = vec(-1.916,0,z)
        add(0,"vespa",q,ry(0))
        add(0,"body",q+{0,.814,-.09},rx(13))
    end
end

return agency
