local d=require("house.drawing")
local ink,pearl,gold,scarlet="193539","fff1c7","f8be62","ad412e"
local art={}
local function mail(to)
    local q=d.page(784,596,"f5e3bc")
    q:rectangle({0,0,784,102},ink)
    q:rectangle({0,102,784,111},gold)
    q:rectangle({0,511,784,596},ink)
    q:rectangle({28,27,104,81},pearl)
    q:line({28,27,66,59,104,27},ink,6)
    q:fit("GIA   /   INTERNAL MAIL",{132,18,734,87},pearl)
    q:fit("TO   /   "..to,{37,131,735,211},scarlet)
    q:line({39,227,745,227},"b8986f",3)
    q:fit("Are you thinking",{30,249,754,343},ink)
    q:fit("about gooning?",{30,356,754,462},ink)
    q:fit("12:00 PM     •     AGENT MARV",{38,531,746,579},gold)
    for y=0,592,6 do q:line({0,y,784,y},"927e61",1) end
    return q:grain(3)
end
local function badge()
    local p=d.page(610,610,"274849")
    for _,r in ipairs{300,291,230,220} do p:ellipse({305-r,305-r,305+r,305+r},nil,gold,5) end
    for i=1,32 do
        local theta=i*math.pi/16
        local x,y=305+257*cos(theta),305+257*sin(theta)
        p:polygon({{x-9,y},{x,y-12},{x+9,y},{x,y+12}},gold)
    end
    for _,s in ipairs{-1,1} do
        for j=0,3 do
            local y=145+j*24
            p:polygon({{305+s*47,y+40},{305+s*(139-17*j),y},{305+s*(124-17*j),y+22},{305+s*47,y+55}},gold)
        end
    end
    p:polygon({{305,136},{342,183},{305,246},{268,183}},pearl)
    p:fit("GIA",{118,253,492,395},pearl,true)
    p:fit("★   ★   ★",{177,416,433,455},gold)
    return p:grain(6)
end
local function dial()
    local p=d.page(650,650,"f9e9bb")
    for i=1,60 do
        local a=math.pi*i/30
        local function at(r) return 325+r*sin(a),325-r*cos(a) end
        local x,y=at(i%5==0 and 266 or 289)
        p:line({x,y,at(306)},ink,i%5==0 and 12 or 3)
        if i%5==0 then
            local u,v=at(220)
            p:text(tostring(i//5),u,v,ink,68,nil,"mm")
        end
    end
    p:fit("GIA",{255,420,395,475},scarlet,true)
    return p:grain(5)
end
local function feed(i)
    local q=d.page(440,326,"5b8178")
    local van=145+(i*57)%150
    q:rectangle({van-49,87,van+49,207},"406761")
    for _,s in ipairs{-1,1} do
        local u=van+s*48
        local edge=s<0 and 0 or 440
        q:polygon({{u,87},{edge,0},{edge,326},{u,207}},"82a596")
        for j=1,3 do
            local x=u+(edge-u)*j*.23
            q:rectangle({x-10,89-j*13,x+10,207+19*j},"395951")
        end
        q:line({u,207,edge,326},"173935",5)
        q:line({u,87,edge,0},"173935",5)
    end
    q:line({van,207,van,326},"42685b",4)
    q:ellipse({25,22,45,42},"ff8a73")
    q:fit("CAM  0"..i,{21,258,197,309},pearl)
    for y=2,324,5 do q:line({0,y,439,y},"324b48",2) end
    return q:grain(11)
end
function art.maps()
    local a={staff=mail("ALL STAFF"),private=mail("AGENT GUS"),seal=badge(),dial=dial()}
    for i=1,4 do a["feed"..i]=feed(i) end
    for _,r in ipairs{
        {"lotion","LOTION",456,152,"fff4dc","12635b"},{"instructor","GOON PREVENTION",990,152,ink,pearl,gold},
        {"marv","AGENT MARV",820,182,"88422c",pearl,gold},{"security","SECURITY",490,116,"182239",pearl},
        {"pay","PAYROLL",735,174,ink,pearl,gold},{"fraud","FRAUD SQUAD",826,156,"6a2728",pearl,gold},
        {"agency","GOON INTELLIGENCE AGENCY",1680,167,ink,pearl,gold},{"stairs","STAIRS",460,147,scarlet,pearl,pearl},
        {"exit","EXIT",356,142,scarlet,pearl},{"lesson","TAKE A WALK",873,169,ink,gold,pearl},
        {"monitor","SURVEILLANCE",917,121,ink,pearl,gold},{"session","IN SESSION",884,192,scarlet,pearl,gold},
        {"office","SPECIAL AGENTS",945,156,ink,pearl,gold},{"lift","LIFT",311,136,ink,pearl,gold}
    } do a[r[1]]=d.sign(r[2],r[3],r[4],r[5],r[6],r[7]):grain(5) end
    return a
end
return art
