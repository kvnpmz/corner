local d=require("house.drawing")
local paper={}
local ruby,ink,bone="b92e22","131426","fff4d5"
local function identity()
    local p=d.perform({y=.96,seat=0,by=4,yaw=-7,roll=-3,smile=-.08,brow=-.24,rx=-.26,ry=.92,lx=.26,ly=.92},0)
    local aim=p.H+{0,-.007,0}
    local photo=d.portrait("G",p,aim+{0,.012,1.1},aim,24,{.46,.68,.75},436)
    local q=d.page(920,646,"eadebb")
    q:rectangle({0,0,920,103},"172839")
    q:fit("SPECIAL AGENT",{39,10,881,93},"f5d17f")
    q:paste(photo,0,104)
    q:fit("GUS",{454,160,903,406},"142334")
    q:rectangle({461,425,896,431},"38334a")
    for i=0,48 do local x=463+9*i q:rectangle({x,450,x+(i*7%5)+2,501},"38334a") end
    q:rectangle({0,538,920,646},"a42520")
    q:fit("6 PM CURFEW",{32,545,888,635},"fff8dc")
    return q:grain(4)
end
local function month(added)
    local q=d.page(2000,1740,"fff3d6")
    q:rectangle({0,0,2000,222},"a33229")
    q:rectangle({0,0,2000,29},"772c26")
    q:fit("JUNE 2026",{225,58,1775,201},"fff2ce",true)
    for _,x in ipairs{143,1856} do
        q:polygon({{x,85},{x+38,131},{x,177},{x-38,131}},"ecb561")
    end
    local days={"MON","TUE","WED","THU","FRI","SAT","SUN"}
    for i,day in ipairs(days) do
        local x=48+(i-1)*272
        q:fit(day,{x+13,242,x+259,297},i>=6 and ruby or "5e5346")
    end
    for j=0,34 do
        local x=48+(j%7)*272
        local y=314+(j//7)*272
        local a=j+1
        q:rectangle({x,y,x+272,y+272},j%7>=5 and "f5dfc6" or bone,"786c5e",4)
        if j<30 then
            q:text(tostring(a),x+48,y+53,"553f35",61,nil,"mm")
            if a==3 then
                q:ellipse({x+6,y+11,x+89,y+96},nil,ruby,8)
                q:arc({x+5,y+7,x+93,y+94},166,310,"ce4129",4)
            end
            for _,b in ipairs{174,247} do q:line({x+12,y+b,x+260,y+b},"dfceb4",2) end
            q:fit("6 PM GOON",{x+10,y+103,x+262,y+168},ink)
            if added and a==4 then q:fit("6:00:03 BEER",{x+9,y+188,x+263,y+243},ink) end
        end
    end
    return q:grain(5)
end
local function card()
    local q=d.page(942,520,"fff0d5")
    q:rectangle({13,14,929,503},nil,"9e8267",4)
    for _,y in ipairs{307,464} do q:line({50,y,896,y},"96adaf",4) end
    q:fit("THE BAR    6 PM",{46,34,896,144},"605c5a")
    q:fit("BEER WITH GUS",{49,165,893,291},"605c5a")
    q:fit("JUNE 3, 2036",{45,319,897,451},"585455")
    return q:grain(11)
end
local function clock(time)
    local p=d.page(800,394,"132329")
    p:fit("PM",{587,24,743,103},"f9c778")
    p:fit("WED   03",{56,25,450,101},"8ff1c3")
    p:fit(time,{43,114,757,355},"eaffbb")
    return p:grain(2)
end
function paper.maps()
    local maps={identity=identity(),month=month(false),beerday=d.sign("6:00:03 BEER",740,132,bone,ink):grain(5),card=card()}
    for _,i in ipairs{-2,-1,0,3} do maps["time"..i]=clock(i<0 and "5:59:"..(60+i) or "6:00:0"..i) end
    maps.label=d.sign("LOTION",560,235,"fff7da","175352"):grain(4)
    maps.van=d.sign("BERLIN",840,217,"203848","ffe8b7","98a992"):grain(4)
    maps.prison=d.sign("PRISON TRANSPORT",1280,164,"eedeb8","203748"):grain(5)
    maps.lager=d.sign("LAGER",300,125,"eed195","621e13","ab542c"):grain(4)
    return maps
end
return paper
