local d = require("house.drawing")
local profiles = {}

--- Photograph both dates in the same daylight with contrasting backgrounds.
function profiles.portrait(key)
    local red = key=="C"
    local p = d.perform({
        y=.96,seat=0,by=red and -11 or 14,yaw=red and -5 or 8,roll=red and 10 or -5,
        smile=.49,brow=.2,gazeX=red and .16 or -.21,rx=-.26,ry=.92,lx=.26,ly=.92
    },0)
    local aim = p.H+{0,-.029,0}
    local clear = red and {1,.76,.52} or {.68,.91,1}
    return d.portrait(key,p,aim+{0,.019,1.13},aim,37,clear,446)
end

local function heart(page,x,y,r,color)
    local pts = {}
    for i=0,69 do
        local t = i*pi/35
        local u = sin(t)^3
        local v = (13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16
        pts[#pts+1] = {x+r*u,y-r*v}
    end
    page:polygon(pts,color)
end

function profiles.popup(k,photo)
    local blue = k=="F"
    local page = d.page(1200,900,"b61155")
    local cream,plum = "fff2ca","490f37"
    page:rectangle({8,8,1191,891},"ec417c","ffabb0",8)
    for i=0,21 do
        local a = i*2*pi/22
        local points = {{300,325}}
        for _,t in ipairs{a,a+.129} do points[#points+1]={300+1800*cos(t),325+1800*sin(t)} end
        page:polygon(points,"da2767")
    end
    page:rectangle({0,0,1200,96},plum)
    heart(page,65,44,34,"ff6292")
    page:fit("HOT SINGLES IN YOUR AREA",{128,13,1062,82},cream)
    page:rectangle({1105,5,1194,91},"ff688b")
    for _,s in ipairs{-1,1} do page:line({1123,48-25*s,1175,48+25*s},plum,13) end
    for _,v in ipairs{{60,165,24},{485,192,41},{505,485,21},{1135,217,20},{71,487,15},{1099,523,41}} do
        heart(page,v[1],v[2],v[3],"ffb0bb")
    end
    page:ellipse({52,115,528,591},plum)
    page:ellipse({52,104,528,580},cream)
    page:paste(photo,67,119,true)
    local name = blue and "OLGA" or "SVETLANA"
    page:fit(name,{548,156,1144,263},plum,true)
    page:fit(name,{548,149,1144,256},cream,true)
    if k~="H" then
        local num = blue and "2" or k
        page:fit(num,{557,295,795,545},plum)
        page:fit(num,{557,284,795,534},"fff467")
        page:fit(num=="1" and "MILE" or "MILES",{811,295,1138,400},cream)
        page:fit("AWAY",{811,427,1138,532},cream)
    else
        page:fit("IS HERE!",{541,292,1150,534},"fff467")
    end
    page:rounded_rectangle({56,607,1144,861},48,plum)
    page:rounded_rectangle({56,593,1144,846},48,cream)
    if blue then
        page:fit("ENTER YOUR PASSWORD",{145,615,1055,685},plum)
        page:rounded_rectangle({118,708,1082,826},29,"ffffff",plum,7)
    else
        heart(page,210,704,75,"ed235c")
        heart(page,990,704,75,"ed235c")
        page:fit("MEET NOW",{316,650,884,794},plum)
    end
    return page:grain(53,.023)
end

function profiles.maps()
    local portrait = profiles.portrait("C")
    local maps = {}
    for _,k in ipairs{"4","3","2","1","H","F"} do
        maps["ad"..k] = profiles.popup(k,k=="F" and profiles.portrait("F") or portrait)
    end
    return maps
end

return profiles
