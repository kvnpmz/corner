local prop = require("things")
local crowd = {}

--- Bend an arm or a leg at the joint that points along the pole.
local function joint(a,b,l1,l2,pole)
    local c = b-a
    local n = length(c)
    local u = c*(1/n)
    local reach = math.min(n,l1+l2-.002)
    local k = (l1*l1-l2*l2+reach*reach)/(2*reach)
    local h = math.sqrt(math.max(0,l1*l1-k*k))
    local side = norm(pole-u*dot(pole,u))
    return a+u*k+side*h,a+u*reach
end

local skins = {"d6a07a","8a5838","eebf9c","b4784f","70462f","dba985"}

--- Everybody who works there. The later rows stand a little higher.
crowd.staff = {
    {at={-1.16,4.95},turn=168,coat="2f3750",shirt="f0eadb",tie="b52f37",skin=1,hair="4a3026",cut="short",size=1.02},
    {at={1.36,5.10},turn=196,coat="f1ede2",shirt="8fb0c9",skin=4,hair="2a2126",cut="bun",size=.96,woman=true},
    {at={-1.70,5.30},turn=162,coat="6d3b36",shirt="ead9b4",skin=5,hair="231c20",cut="short",size=1.0},
    {at={-.30,5.62},turn=177,coat="37405a",shirt="f0eadb",tie="d29a3c",skin=2,hair="231c20",cut="short",size=1.03,lift=.18},
    {at={.64,5.70},turn=186,coat="c04a45",shirt="f0dcc6",skin=3,hair="a4562c",cut="long",size=.97,woman=true,lift=.06},
    {at={1.06,5.86},turn=190,coat="3b5777",shirt="cfd9e6",tie="22304a",skin=3,hair="b98a48",cut="short",size=1.0,hat="cap",lift=.04},
    {at={-1.26,6.10},turn=167,coat="d6b98a",shirt="7a5b48",skin=1,hair="c9c2ba",cut="bald",size=1.0,lift=.12},
    {at={-.74,6.05},turn=172,coat="7a588c",shirt="efe0ea",skin=6,hair="d8b25a",cut="long",size=.96,woman=true,lift=.14},
    {at={1.66,6.20},turn=198,coat="557a5e",shirt="efe3c6",skin=6,hair="c9c2ba",cut="bun",size=.94,woman=true,lift=.12},
    {at={-.98,6.66},turn=170,coat="34343f",shirt="f0eadb",tie="3c6ea8",skin=4,hair="35251e",cut="short",size=1.03,lift=.22},
    {at={.80,6.62},turn=187,coat="f3efe4",shirt="f3efe4",skin=2,hair="231c20",cut="short",size=1.0,hat="chef",lift=.16},
    {at={1.36,6.95},turn=193,coat="8a5a3a",shirt="f1e4c8",skin=3,hair="7a4127",cut="short",size=1.02,lift=.24},
    {at={-1.72,6.80},turn=160,coat="c9c2b2",shirt="59708a",skin=4,hair="35251e",cut="long",size=.96,woman=true,lift=.20},
    {at={-.44,7.10},turn=177,coat="3a5b78",shirt="d8e2ec",skin=5,hair="231c20",cut="bun",size=.98,woman=true,lift=.32},
    {at={.10,7.15},turn=181,coat="8b3a42",shirt="f0eadb",skin=1,hair="9c6632",cut="short",size=1.04,lift=.32},
    {at={-1.28,7.30},turn=166,coat="414a5a",shirt="f0eadb",tie="8b2f3a",skin=2,hair="a7a19b",cut="bald",size=1.05,lift=.32},
    {at={.56,7.45},turn=186,coat="2f3750",shirt="f0eadb",tie="b9862f",skin=6,hair="d0a052",cut="short",size=1.02,lift=.38}
}

--- A plain face. Level brows, open eyes and a small closed smile.
function crowd.head(m,c)
    local skin,hair = skins[c.skin],c.hair
    m:lathe({0,0,0},{{-.122,.022,.036,0,.046},{-.106,.050,.066,0,.026},{-.078,.072,.084,0,.016},{-.040,.084,.094,0,.008},{.004,.089,.101},{.048,.088,.100},{.086,.074,.084},{.104,.046,.054},{.112,0,0}},skin,"flesh",16,.12)
    for _,s in ipairs{-1,1} do
        m:ball({s*.033,.008,.0905},{.0175,.0098,.0085},"f5eee4","flat",10,.4)
        m:ball({s*.0325,.0075,.0962},{.0078,.0086,.0042},"3a2418","flat",9,.6)
        m:tube({{s*.015,.0125,.0965},{s*.033,.0195,.0985},{s*.051,.0125,.0905}},c.woman and {.0030,.0050,.0044} or {.0028,.0042,.0028},"4a2a20","flat",5)
        m:tube({{s*.013,.0345,.0985},{s*.034,.0405,.0975},{s*.056,.0345,.0850}},c.woman and {.0026,.0042,.0020} or {.0038,.0062,.0030},c.brow or (c.cut=="bald" and "8d8580" or "4a3026"),"grain",6)
        m:ball({s*.090,-.008,-.002},{.013,.028,.019},skin,"flesh",9)
        m:ball({s*.044,-.026,.080},{.021,.015,.011},"c47c5f","flesh",9,.1)
        if c.pearls then m:ball({s*.098,-.040,.004},{.0095,.0110,.0095},"fff4e2","grain",9,.6) end
    end
    m:tube({{0,.014,.098},{0,-.018,.111},{0,-.032,.116}},{.008,.0115,.0135},skin,"flesh",8)
    m:tube({{-.029,-.0575,.086},{-.016,-.0645,.0955},{0,-.0665,.099},{.016,-.0645,.0955},{.029,-.0575,.086}},c.woman and {.0030,.0062,.0072,.0062,.0030} or {.0026,.0044,.0052,.0044,.0026},c.lips or (c.woman and "b2343c" or "98463c"),"flat",7)
    if c.cut=="bald" then
        for _,s in ipairs{-1,1} do
            m:tube({{s*.085,.030,.018},{s*.091,.018,-.030},{s*.066,.006,-.082},{0,0,-.104}},{.012,.024,.026,.024},hair,"grain",8,.3)
        end
        return
    end
    m:lathe({0,0,0},{{.034,.0945,.093,0,-.018},{.060,.097,.104,0,-.010},{.092,.088,.098,0,-.006},{.118,.062,.072,0,-.008},{.133,.028,.034,0,-.008},{.137,0,0,0,-.008}},hair,"grain",16,.25)
    m:ball({0,.020,-.050},{.095,.084,.064},hair,"grain",14,.25)
    m:tube({{-.080,.058,.050},{-.045,.078,.088},{.010,.080,.097},{.060,.070,.076},{.084,.052,.040}},{.016,.021,.021,.020,.014},hair,"grain",9,.3)
    if c.cut=="long" then
        for _,s in ipairs{-1,1} do
            m:tube({{s*.070,.076,.040},{s*.096,.020,.026},{s*.102,-.060,.010},{s*.096,-.150,.006}},{.026,.032,.034,.018},hair,"grain",10,.3)
        end
        m:tube({{0,.06,-.070},{0,-.05,-.082},{0,-.165,-.066}},{.084,.092,.054},hair,"grain",12,.3)
    elseif c.cut=="bun" then
        m:ball({0,.118,-.062},{.052,.048,.050},hair,"grain",12,.3)
        for _,s in ipairs{-1,1} do m:ball({s*.080,.028,.020},{.022,.048,.044},hair,"grain",9,.3) end
    else
        for _,s in ipairs{-1,1} do m:ball({s*.084,.024,-.004},{.016,.040,.048},hair,"grain",9,.3) end
    end
    if c.hat=="cap" then
        m:lathe({0,.082,0},{{0,.103,.112},{.030,.106,.115},{.052,.130,.138},{.070,.118,.126},{.082,0,0}},"2c4060","cloth",18,.2)
        m:box({0,.088,.118},{.150,.010,.075},"171923","grain",1,0,nil,rx(14))
        m:ball({0,.112,.118},{.014,.016,.006},"dca94c","metal",8)
    elseif c.hat=="chef" then
        m:lathe({0,.078,0},{{0,.100,.108},{.070,.104,.112},{.085,.135,.142},{.150,.140,.147},{.185,.090,.095},{.195,0,0}},"f6f2e8","cloth",18,.2)
    end
end

local function body(m,c)
    local skin = skins[c.skin]
    local w = c.woman and .88 or 1
    m:lathe({0,0,0},{{.70,.178*w,.140},{.90,.172*w,.130},{1.04,.150*w,.114},{1.16,.164*w,.124},{1.29,.186*w,.130},{1.375,.186*w,.112},{1.425,.140*w,.092},{1.460,.066,.064}},c.coat,"twill",18,.2,0,{3,2})
    m:tube({{0,1.42,.004},{0,1.54,.012}},.055,skin,"flesh",12)
    m:at({0,1.440,.002},rx(9),function(m) m:lathe({0,0,0},{{0,.074,.074},{.026,.066,.065}},c.shirt,"cloth",14) end)
    m:quad({{0,1.120,.1345},{.026,1.250,.1375},{.026,1.340,.1290},{0,1.340,.1300}},c.shirt,"cloth")
    m:quad({{0,1.120,.1345},{0,1.340,.1300},{-.026,1.340,.1290},{-.026,1.250,.1375}},c.shirt,"cloth")
    m:quad({{-.044,1.340,.1255},{.044,1.340,.1255},{.056,1.415,.0960},{-.056,1.415,.0960}},c.shirt,"cloth")
    m:quad({{-.056,1.415,.0960},{.056,1.415,.0960},{.046,1.452,.0700},{-.046,1.452,.0700}},c.shirt,"cloth")
    for _,s in ipairs{-1,1} do
        m:tube({{s*.006,1.112,.133},{s*.036,1.250,.138},{s*.056,1.340,.129},{s*.074,1.428,.078}},{.008,.017,.019,.012},c.coat,"twill",7,.3)
    end
    if c.tie then m:tube({{0,1.432,.092},{0,1.405,.106},{0,1.330,.1335},{0,1.250,.1395},{0,1.150,.1370}},{.012,.014,.016,.019,.009},c.tie,"cloth",7,.3) end
    for _,y in ipairs{1.07,.97} do m:ball({0,y,.131},.009,"d6b26a","metal",7) end
end

local function legs(m,c)
    if c.woman then
        m:lathe({0,0,0},{{.46,.185,.150},{.62,.190,.155},{.80,.176,.142}},c.coat,"twill",16,.2,0,{3,1})
    end
    for _,s in ipairs{-1,1} do
        m:tube({{s*.082,.86,0},{s*.090,.48,.012},{s*.092,.09,0}},c.woman and {.080,.050,.036} or {.092,.068,.054},c.woman and "3a2a30" or "2a2a35","cloth",10,.2)
        m:box({s*.094,.045,.045},{.095,.090,.255},"221a1f","elm")
    end
end

--- A mitten of a palm with four fingers and a thumb. The fingers point up and the palm faces the other hand.
function crowd.hand(m,at,s,skin,turn)
    m:at(at,turn,function(m)
        m:ball({0,.052,0},{.017,.054,.046},skin,"flesh",10)
        for i=0,3 do
            local z = -.034+.0225*i
            m:tube({{-s*.002,.082,z},{-s*.003,.122,z*1.03},{-s*.006,.160-.007*math.abs(i-1.6),z*1.02}},{.0125,.0122,.0092},skin,"flesh",7)
        end
        m:tube({{0,.030,-.034},{-s*.008,.064,-.060},{-s*.012,.098,-.070}},{.015,.0135,.010},skin,"flesh",7)
        m:ball({0,.004,0},{.023,.028,.030},skin,"flesh",9)
    end)
end

--- Who starts first in the dark, who joins him and when. The rest follow inside 2 seconds.
local order = {[4]=0,[5]=24,[1]=34}

--- The frame of somebody's first clap and how many frames pass between 2 of them.
function crowd.beat(i)
    return when("moment.first")+(order[i] or 42+(i*11)%17),9.4+((i*7)%5)*.83
end

--- How far apart the palms are. They linger apart and meet quickly, on the frame crowd.beat gives.
function crowd.gap(i,f)
    local start,period = crowd.beat(i)
    local u = (f-start)/period
    if u<-.5 then return .170 end
    return .170*math.abs(sin(math.pi*u))^.75
end

function crowd.arm(m,c,s,wrist,turn)
    local w = c.woman and .88 or 1
    local shoulder = vec(s*.176*w,1.362,.002)
    local elbow,reached = joint(shoulder,wrist,.258,.238,vec(s*.55,-1,-.05))
    m:ball(shoulder,{.054,.058,.060},c.coat,"twill",12,.2)
    m:tube({shoulder,mix(shoulder,elbow,.5),elbow},{.054,.050,.044},c.coat,"twill",11,.2)
    m:ball(elbow,.0445,c.coat,"twill",10,.2)
    m:tube({elbow,mix(elbow,reached,.88)},{.044,.035},c.coat,"twill",11,.2)
    m:tube({mix(elbow,reached,.84),mix(elbow,reached,.95)},.0325,c.shirt,"cloth",11,.2)
    crowd.hand(m,reached,s,skins[c.skin],turn)
end

--- Stand one of them in the street. The act function moves both arms.
local function person(m,c,i,f,act)
    local bob = .006*sin(f*.21+i*1.9)
    local nod = 2.2*sin(f*.13+i*2.3)
    m:at({c.at[1],c.lift or 0,c.at[2]},ry(c.turn)*(c.size or 1),function(m)
        m:part("legs"..i,function(m) legs(m,c) end)
        m:at({0,bob,0},rz(.8*sin(f*.09+i)),function(m)
            m:part("body"..i,function(m) body(m,c) end)
            m:at({0,1.628,.014},rx(nod)*ry(3*sin(f*.05+i*3)),function(m)
                m:part("head"..i,function(m) crowd.head(m,c) end)
            end)
            act(m)
        end)
    end)
end

--- Draw one of them clapping, one palm across the other.
function crowd.person(m,c,i,f)
    local gap = crowd.gap(i,f)
    person(m,c,i,f,function(m)
        for _,s in ipairs{-1,1} do
            crowd.arm(m,c,s,vec(s*(.030+.5*gap),1.176+.028*sin(i*2.1),.262+s*.010),rz(s*(25-gap*110))*rx(24))
        end
    end)
end

--- She has packed for somebody. The hat leans against her, where it can be seen.
crowd.traveller = {
    at={-.60,4.46},turn=176,coat="2f9a8d",shirt="fff3df",skin=3,hair="b0562a",cut="bun",size=.98,woman=true,
    lips="c1272f",brow="7a3a20",pearls=true
}

function crowd.packed(m,f)
    local c = crowd.traveller
    person(m,c,#crowd.staff+1,f*.6,function(m)
        for _,s in ipairs{-1,1} do crowd.arm(m,c,s,vec(s*.262,1.000,.165),rx(84)*rz(s*4)) end
        m:at({0,.985,.262},nil,function(m)
            prop.suitcase(m)
            m:at({.035,.262,-.012},rx(40)*rz(-7)*.80,prop.sunhat)
        end)
    end)
end

function crowd.all(m,f)
    for i,c in ipairs(crowd.staff) do crowd.person(m,c,i,f) end
    crowd.packed(m,f)
end

return crowd
