--- Bottles, their carrier, the glove box, the phone, the electrodes and a collar that stretches.
local d = require("house.drawing")
local prop = {SIZE=1.1, SLOT=.094*1.1, ROW=.074*1.1}
local sides = {-1,1}
local teal,ink = "287275","114854"

function prop.maps(maps)
    local p = d.page(420,138,"fff5d9")
    p:text("LOTION",210,71,ink,99)
    maps.word = p:grain(3,.02)
    for i=1,6 do
        p = d.page(300,264,"fff3d6")
        for _,s in ipairs{{-5,-3},{4,-2},{-2,4},{3,3},{0,0},{6,1},{-6,1},{0,-6},{0,6}} do
            p:text(tostring(i),150+s[1],134+s[2],"14110f",252)
        end
        maps["count"..i] = p:grain(i,.02)
        p = d.page(128,128,"ffc775")
        for _,s in ipairs{{-2,0},{2,0},{0,-2},{0,2},{0,0}} do p:text(tostring(i),64+s[1],65+s[2],"14110f",104) end
        maps["cap"..i] = p:grain(i,.02)
    end
    p = d.page(660,96,"c79a62")
    p:text("LOTION",330,51,"17474d",80)
    maps.crate = p:grain(8,.05)
    p = d.page(400,820,"10333c")
    p:rounded_rectangle({24,56,376,170},26,"1f5a60")
    p:text("LAB",200,114,"fff3d4",78)
    p:rounded_rectangle({24,206,376,560},34,"f6ecd2")
    p:text("MARV",200,268,"17323a",62)
    p:text("CLEAN",200,370,"1b7f4c",96)
    p:line({110,472,176,528,300,430},"1b7f4c",26)
    p:rounded_rectangle({24,600,376,690},26,"1a454e")
    p:rounded_rectangle({120,752,280,764},6,"d8e6df")
    maps.result = p:grain(4,.02)
end

--- The Part 43 bottle with the day's number under the word, on the front and the back.
local function body(m,i)
    m:lathe({0,0,0},{{-.088,0,0},{-.088,.037,.027},{-.077,.043,.032},{.046,.043,.032},{.059,.038,.03},{.072,.022,.022},{.075,0,0}},
        "fff8e4","grain",16,.65,62,nil,nil,nil,nil,.48)
    m:lathe({0,.071,0},{{0,.022,.022},{.018,.022,.022},{.022,.019,.019},{.022,0,0}},"258481","metal",12,.5,62)
    m:lathe({0,.089,0},{{0,.0225,.0225},{.007,.022,.022},{.008,0,0}},"ffc775","grain",12,.4,62)
    for _,y in ipairs{-.0785,.043} do
        m:lathe({0,0,0},{{y,.044,.033},{y+.005,.044,.033}},teal,"grain",16,.5,62,nil,nil,nil,nil,.48)
    end
    for _,s in ipairs(sides) do
        m:at({0,0,0},ry(s==1 and 0 or 180),function()
            m:quad({{-.0355,.0185,.0329},{.0355,.0185,.0329},{.0355,.0415,.0329},{-.0355,.0415,.0329}},"ffffff","word",{1,1},nil,62)
            m:quad({{-.0365,-.0565,.0329},{.0365,-.0565,.0329},{.0365,.0175,.0329},{-.0365,.0175,.0329}},"ffffff","count"..i,{1,1},nil,62)
        end)
    end
    m:at({0,.0972,0},rx(-90),function() m:hang("cap"..i,.03,.03,{0,0,.0002},false,62) end)
end

function prop.bottle(m,i)
    m:at({0,0,0},identity()*prop.SIZE,function() m:part("bottle"..i,function() body(m,i) end) end)
end

--- A cardboard carrier with 6 low cells and an open handle, so the empty ones show.
local function carton(m)
    local w,h = .145,.077
    local kraft,dark = "c79a62","8d6538"
    m:box({0,.002,0},{2*w,.004,2*h},dark,"cloth",3,62)
    for _,s in ipairs(sides) do
        m:box({0,.014,s*h},{2*w,.028,.004},kraft,"cloth",3,62)
        m:box({s*w,.045,0},{.004,.09,2*h},kraft,"cloth",3,62)
        m:box({s*w,.15,0},{.005,.21,.05},kraft,"cloth",3,62)
        m:box({s*w*.985,.15,0},{.004,.2,.052},dark,"cloth",3,62)
        m:box({s*.047,.03,0},{.003,.06,2*h},dark,"cloth",3,62)
    end
    m:box({0,.032,0},{2*w,.064,.003},dark,"cloth",3,62)
    m:box({0,.247,0},{2*w+.005,.034,.03},kraft,"cloth",3,62)
    for _,s in ipairs(sides) do
        m:at({0,.247,s*.0153},ry(s==1 and 0 or 180),function() m:hang("crate",.17,.026,{0,0,0},false,62) end)
    end
end

function prop.carrier(m)
    m:at({0,0,0},identity()*prop.SIZE,function() m:part("carrier",function() carton(m) end) end)
end

--- Slot i in the carrier's own space. 4 to 6 stand in front.
function prop.slot(i)
    local column = (i-1)%3-1
    return vec(column*prop.SLOT,.092*prop.SIZE,(i>3 and .5 or -.5)*prop.ROW)
end

function prop.phone(m)
    m:box({0,0,0},{.078,.164,.011},"154c52","metal",3,62)
    m:box({0,0,.0045},{.073,.159,.004},"0d2328","grain",2,62)
    m:box({-.018,.054,-.0065},{.034,.036,.004},"0f2b31","metal",2,62)
    for i=-1,1,2 do m:ball({-.018,.054+.0085*i,-.009},{.0065,.0065,.0022},"0a171c","metal",9,.6,62) end
    m:hang("result",.069,.1414,{0,0,.0068},false,-1)
end

--- A pad on the forehead and a wire hanging loose from its button.
function prop.electrode(m,wire)
    m:lathe({0,0,0},{{-.002,0,0},{-.002,.0135,.0135},{.002,.0135,.0135},{.0035,.011,.011},{.0035,0,0}},"f2ede2","cloth",12,.4,62)
    m:ball({0,.0045,0},{.0062,.0042,.0062},"b9c0c2","metal",9,.6,62)
    if wire then m:tube(wire,.0021,"c8322b","grain",6,.6,62) end
end

function prop.holster(m)
    m:lathe({0,0,0},{{-.113,0,0},{-.11,.03,.038},{-.091,.037,.05},{.065,.05,.062},{.074,.053,.066},{.076,.044,.054},{.031,.04,.05},{.025,0,0}},
        "4c2721","grain",12,.53,62,nil,nil,nil,nil,.54)
    m:lathe({0,0,0},{{.018,.053,.065},{.054,.055,.067}},"7e432c","grain",12,.58,62,nil,nil,nil,nil,.59)
    m:ball({-.052,.036,.009},.009,"d5a461","metal",8,.6,62)
end

--- The glove box is a tray hinged along the bottom of the dash. Open runs from 0 to 1.
prop.HINGE = vec(-.385,.672,.468)
local LONG,HIGH = .43,.226
local function hinge(open) return rx(-86*open) end

--- The middle of the lid's top edge, for the hand that pulls it down.
function prop.lid(open)
    return prop.HINGE+hinge(open)*vec(-.06,HIGH-.012,-.022)
end

--- Where bottle i lies in the open tray.
function prop.lying(i,open)
    local H = hinge(open or 1)
    return prop.HINGE+vec(0,0,-.004)+H*vec(.1575-.105*(i-1),HIGH/2+.003,.0375),H*rz(180)*ry(180)
end

function prop.glovebox(m,open,gone)
    local dark,skin,edge = "1a1216","5a2f28","8d5140"
    m:at(prop.HINGE,function()
        m:box({0,HIGH/2,.010},{LONG+.030,HIGH+.022,.022},edge,"cloth",3,62)
        m:box({0,HIGH/2,-.0015},{LONG+.004,HIGH-.004,.004},dark,"grain",3,62)
        m:at({0,0,-.004},hinge(open),function()
            m:box({0,HIGH/2,-.010},{LONG,HIGH,.012},skin,"cloth",4,62)
            m:box({0,HIGH/2,-.0175},{LONG-.03,HIGH-.03,.004},"6d3a30","cloth",4,62)
            m:box({0,HIGH-.028,-.022},{.09,.016,.012},"d9b071","metal",2,62)
            for _,s in ipairs(sides) do m:box({s*(LONG/2-.004),HIGH/2,.018},{.008,HIGH,.046},skin,"cloth",4,62) end
            m:box({0,HIGH-.004,.018},{LONG,.008,.046},skin,"cloth",4,62)
            m:box({0,HIGH/2,-.002},{LONG-.012,HIGH-.012,.004},"d8c8ac","cloth",4,62)
            for i=1,4 do
                if i~=gone then
                    m:at({.1575-.105*(i-1),HIGH/2+.003,.0375},rz(180)*ry(180),function() prop.bottle(m,i) end)
                end
            end
        end)
    end)
end

--- The back pocket he keeps number 6 in.
function prop.pocket(m)
    m:box({0,-.075,-.040},{.135,.120,.010},"33435f","cloth",3,62)
    m:box({0,-.018,-.044},{.139,.012,.008},"2a3852","cloth",3,62)
    for _,s in ipairs(sides) do m:box({s*.066,-.075,-.030},{.008,.120,.03},"33435f","cloth",3,62) end
end

--- The front of the shirt in chest space, down from the neck. Angle 0 is under the chin.
local rims = {{72,0,0},{76,-1.5,3},{79,2,6},{84,40,10}}
local angles = {0,10,20,30,40,50,60,68,75,82,90,98,180}
local chest = {
    {{0,12,144},{24,14,142},{46,19,137},{66,25,127},{85,31,116},{99,36,107},{111,40,96},{123,44,84},{136,47,68},{146,49,52},{153,50,35},{155,50,16}},
    {{0,-6,150},{29,-4,148},{56,-1,143},{81,5,134},{104,10,123},{123,14,113},{140,17,103},{157,21,94},{175,25,82},{192,27,67},{206,29,47},{214,29,21}},
    {{0,-34,153},{31,-34,150},{62,-31,146},{90,-27,140},{115,-23,131},{132,-20,122},{146,-18,114},{166,-14,111},{189,-10,109},{214,-6,98},{236,-3,75},{248,-4,44}}
}
local peak,lift = {7,6,2},{9,19,19}

local function rim(row,a)
    local w,drop,depth = table.unpack(rims[row])
    local s,c = sin(a),cos(a)
    local front = math.max(c,0)
    local y = 84-24*c-6*front*front-drop*(.12+.88*front^3.4)+1.4*sin(3*a+.37)+1.8*s
    return vec(-5+w*s+1.8*sin(3*a),y,51+(82+depth)*c-.056*drop)*.001
end

local function front(row,a)
    local deg,side = math.abs(a)*180/pi,a<0 and -1 or 1
    local j = 1
    while j<11 and angles[j+1]<deg do j = j+1 end
    local u = clip((deg-angles[j])/(angles[j+1]-angles[j]),0,1)
    local p = mix(vec(chest[row][j]),vec(chest[row][j+1]),u)
    local k = j-1+u
    return vec(side*p[1]-6*(1-row/4),p[2]+lift[row]*(.25+.75*ease((k-2)/6)),p[3]+peak[row]*exp(-((k-4.3)/1.45)^2))*.001
end

--- Follow the cloth down from the neck by a distance in metres.
local function trail(a)
    local line = {rim(1,a),rim(2,a),rim(3,a),rim(4,a)}
    if math.abs(a)<1.65 then for row=1,3 do line[#line+1] = front(row,a) end end
    return line
end

local function along(line,reach)
    for i=1,#line-1 do
        local gap = length(line[i+1]-line[i])
        if gap>1e-5 then
            if reach<=gap or i==#line-1 then return line[i]+(line[i+1]-line[i])*math.min(reach/gap,1.6) end
            reach = reach-gap
        end
    end
    return line[#line]
end

--- How the collar hangs at one angle. The line down the cloth, the way out from the neck, how much the
--- cloth gives there, how far it has come down, how wide the band is and both of its edges. A grab gives
--- the 2 fists in chest space, his left first, and how hard they pull.
local GIVES = 1.95
local function hang(a,slack,grab)
    local way = trail(a)
    local out = norm(vec(sin(a),.12,cos(a)))
    local far = math.abs(a)
    local give = 1-ease(far,.25,1.62)
    local wide = (length(way[2]-way[1])+length(way[3]-way[2])+length(way[4]-way[3]))*.93+.0015
    local fall = slack*give
    local wave = slack*(.10*sin(3*a+.9)+.06*sin(7*a+2.1))*(.2+.8*give)
    local lifted = .0032+slack*(.05+.03*sin(4*a+1.3))*give
    local top = along(way,fall+wave+.001)+out*lifted
    local low = along(way,fall+wave*.5+wide)+out*(lifted+.0012)
    if grab and grab.pull>0 and far<GIVES then
        local target
        if far<grab.angle then target = mix(grab.R,grab.L,(a/grab.angle+1)*.5)+vec(0,-.012*(1-(a/grab.angle)^2),-.006)
        else target = mix(grab[a<0 and "R" or "L"],along(trail(a<0 and -GIVES or GIVES),.001),(far-grab.angle)/(GIVES-grab.angle)) end
        top = mix(top,target,grab.pull)
        low = mix(low,target+vec(0,-.031,.010),grab.pull)
    end
    return way,out,give,fall,wide,top,low
end

--- A spot on the band in chest space, and the way out from it. Across is 0 at the top edge and 1 at the bottom.
function prop.band(a,slack,across,grab)
    local _,out,_,_,_,top,low = hang(a,slack,grab)
    return mix(top,low,across),out
end

--- A spot on the shirt, this many metres down the cloth from the bottom edge of the band.
function prop.shirt(a,slack,down)
    local way,_,_,fall,wide = hang(a,slack)
    return along(way,fall+wide+down)
end

local STEPS = 44
--- Hang a loose copy of the collar over the shirt. Slack is how far today has pulled it down, in metres.
function prop.collar(m,skin,slack,grab)
    local band = {{},{},{},{}}
    local bare,tent = {{},{},{},{},{}},{{},{},{}}
    for i=1,STEPS do
        local a = -pi+2*pi*(i-1)/STEPS
        local way,out,give,fall,wide,top,low = hang(a,slack,grab)
        local belly = (top+low)*.5+out*.0045
        band[1][i],band[2][i],band[3][i] = low,belly,top
        band[4][i] = mix(top,low,.45)-out*.0042
        local under = fall+wide*.7
        bare[1][i] = along(way,under)+out*.0012
        bare[2][i] = along(way,under*.62)+out*.0034
        bare[3][i] = way[3]+out*.0032
        bare[4][i] = way[2]+out*.0022+vec(0,.0045,0)
        bare[5][i] = way[1]-out*.004+vec(0,.003,0)
        local down = along(way,fall+wide+.040*give)
        tent[1][i] = down+out*.0002
        tent[2][i] = mix(low,down,.5)+out*(.0015*give)
        tent[3][i] = low-out*.002
    end
    local deep = {}
    for i,v in ipairs{.92,1,.97,.9,.8} do deep[i] = lit(skin,v) end
    m:rings(bare,deep,"flesh",.85,8)
    if grab and grab.pull>0 then m:rings(tent,{lit("e9e4d6",.93),lit("e9e4d6",.9),lit("e9e4d6",.84)},"cloth",.8,8) end
    m:rings(band,{lit("f3ecde",.80),lit("f3ecde",1.02),lit("f3ecde",.97),lit("f3ecde",.55)},"rib",.7,8,{2.82,.57})
end

return prop
