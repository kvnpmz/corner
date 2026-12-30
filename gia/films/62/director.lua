--- The Director. A big fatherly man in a camel overcoat, a dove grey homburg and a white walrus moustache.
local d = require("house.drawing")
local g = require("house.guest")
local director = {}
local sides = {-1,1}
local CAMEL,SEAM,FELT,BAND,GOLD,TIE,VELVET = "c99a5b","9d7240","a9a7a6","2c2a33","e8b451","b3222c","4a2f28"
local WHITES = {"efeae0","ddd6ca","cdc5b8","f7f3ea"}

--- His suit is cut from the same camel cloth as the coat.
function director.paint(id)
    local p = d.page(256,256,"b88b4f")
    for i=0,63 do
        p:line({0,i*4,255,i*4},i%2==0 and "b08349" or "c09457",2)
        p:line({i*4,0,i*4,255},i%3==0 and "a97d45" or "bd9154",1)
    end
    return {suit=p:grain(4)}
end

function director.cast(id,maps)
    return {id=id,fit={adapter="formal",seed=6201,tie=false,ring=false,cloth=maps.suit,hand="c98a63"}}
end

function director.pose(row,f)
    return g.pose(row,f)
end

local function strand(m,points,radii,shade)
    m:tube(points,radii,WHITES[shade%4+1],"grain",8,.4)
end

--- White hair under the hat, white sideburns, bushy brows and the moustache.
local function whiskers(m,p)
    local lift = .010*(p.brow or 0)
    m:ball({0,.014,-.072},{.102,.094,.066},"d9d3c8","grain",20,.4)
    m:lathe({0,0,0},{{.026,.1005,.086,0,-.016},{.062,.1160,.1100,0,-.015},{.098,.1155,.1310,0,-.016},{.118,.100,.118,0,-.016}},"ddd7cc","grain",22,.4)
    for i=0,9 do
        local x = -.088+.0195*i
        local z = .1135-4.1*x*x
        strand(m,{{x,.061,z},{x+.005,.078,z+.007},{x+.011,.102,z-.006}},{.0085,.0125,.0110},i)
    end
    for _,s in ipairs(sides) do
        for i=0,3 do
            local z = .010+.013*i
            strand(m,{{s*(.0930-.0009*i),.046,z},{s*(.0965-.0012*i),.008,z+.003},{s*(.0935-.0022*i),-.034,z+.009},{s*(.0840-.0040*i),-.064+.004*i,z+.020}},{.0095,.0125,.0120,.0050},i+(s>0 and 1 or 0))
        end
        for i=0,4 do
            local t = i/4
            local x,y,z = .013+.046*t,.0150+.0085*sin(math.pi*(.18+.62*t)),.1125-.020*t*t
            strand(m,{{s*x,y+lift,z},{s*(x+.009),y+.0060+lift,z+.0010},{s*(x+.018),y+.0015+lift,z-.0070}},{.0062,.0082,.0030},i)
        end
        strand(m,{{s*.002,-.0455,.1190},{s*.018,-.0500,.1200},{s*.034,-.0585,.1130},{s*.048,-.0710,.1015},{s*.058,-.0860,.0890},{s*.062,-.0960,.0800}},{.0110,.0155,.0150,.0122,.0082,.0024},1)
        for i=0,4 do
            strand(m,{{s*(.004+.002*i),-.0425-i*.0052,.1315-i*.0006},{s*(.022+.001*i),-.0475-i*.0055,.1318-i*.0012},{s*(.040+.001*i),-.0590-i*.0050,.1225-i*.0016},{s*(.054+.001*i),-.0745-i*.0040,.1075-i*.0016},{s*(.062-.001*i),-.0915-i*.0015,.0915}},{.0030,.0042,.0040,.0034,.0014},i)
        end
    end
    m:ball({0,-.0455,.1225},{.0100,.0085,.0100},"e2dbcf","grain",10,.4)
end

function director.homburg(m)
    m:part("homburg",function(m)
        m:lathe({0,0,0},{{.004,.110,.126},{.000,.136,.160},{.008,.154,.180},{.028,.161,.188},{.036,.156,.183},{.018,.142,.168},{.010,.116,.132},{.060,.114,.130},{.112,.104,.121},{.136,.087,.105},{.140,.057,.078},{.123,.022,.052},{.119,0,0}},FELT,"cloth",30,.35)
        m:lathe({0,0,0},{{.012,.1185,.1345},{.046,.1170,.1330}},BAND,"cloth",30,.4)
        m:box({.119,.031,.012},{.007,.038,.046},BAND,"cloth")
    end)
end

function director.build(m,actor,p)
    g.build(m,actor,p)
    m:at(p.H,p.R.head,function() whiskers(m,p) end)
end

local function coat(m,p)
    local S,C,P,F = p.S,p.C,p.P,p.R.root
    local hip = P.root+F*vec(0,.02,.016)
    local knee = (P["lowerleg01.L"]+P["lowerleg01.R"])*.5
    local hem = mix(knee,(P["foot.L"]+P["foot.R"])*.5,.28)
    local mid = mix(hip,S,.50)+C*vec(0,0,.020)
    local skirt = mix(knee,hip,.35)
    m:hoops({
        {hem+F*vec(0,-.006,0),F,.262,.226},{hem,F,.270,.234},{skirt+F*vec(0,0,.004),F,.252,.220},
        {hip+F*vec(0,-.06,.012),F,.256,.234},{hip+F*vec(0,.07,.014),slerp(F,C,.2),.250,.230},{mid,slerp(F,C,.7),.242,.218},
        {S+C*vec(0,-.200,.026),C,.246,.194},{S+C*vec(0,-.115,.020),C,.254,.178},{S+C*vec(0,-.050,.012),C,.242,.156},
        {S+C*vec(0,.000,.004),C,.214,.136},{S+C*vec(0,.040,0),C,.172,.116},{S+C*vec(0,.064,-.004),C,.118,.096}
    },CAMEL,"cloth",32,.6,0,{4,4})
    local function on(x,y,z) return S+C*vec(x,y,z) end
    m:quad({on(-.058,.040,.112),on(0,-.158,.214),on(.058,.040,.112),on(0,.062,.100)},"f4eee0","cloth",{2,2})
    m:tube({on(0,.030,.122),on(0,.008,.138),on(0,-.060,.178),on(0,-.150,.220)},{.015,.018,.022,.014},TIE,"cloth",9,.5)
    m:tube({on(-.112,.066,.010),on(-.082,.090,-.058),on(0,.098,-.086),on(.082,.090,-.058),on(.112,.066,.010)},{.027,.028,.028,.028,.027},VELVET,"cloth",12,.6)
    for _,s in ipairs(sides) do
        m:tube({on(s*.060,.066,-.006),on(s*.118,.056,-.008),on(s*.178,.026,-.004)},{.050,.056,.058},CAMEL,"cloth",14,.7,0,{2,2})
        m:tube({on(s*.112,.066,.010),on(s*.108,.052,.066),on(s*.078,.016,.126),on(s*.052,-.028,.158)},{.027,.029,.025,.010},VELVET,"cloth",11,.6)
        m:quad({on(s*.062,.022,.140),on(s*.150,-.026,.146),on(s*.124,-.098,.190),on(s*.004,-.190,.232)},CAMEL,"cloth",{2,2})
        m:quad({on(s*.004,-.190,.232),on(s*.124,-.098,.190),on(s*.150,-.026,.146),on(s*.062,.022,.140)},CAMEL,"cloth",{2,2})
        m:tube({on(s*.062,.022,.143),on(s*.150,-.026,.149),on(s*.124,-.098,.194),on(s*.004,-.190,.235)},.0036,SEAM,"cloth",6,.4)
        for i=0,2 do
            local o = mix(S+C*vec(0,-.250,.206),hip+F*vec(0,-.010,.228),i/2)
            m:ball(o+C*vec(s*.062,0,0),{.0150,.0150,.0080},GOLD,"metal",12,.8)
        end
    end
    m:tube({on(.008,-.190,.230),mid+C*vec(.010,0,.204),hip+F*vec(.010,-.04,.228),skirt+F*vec(.012,0,.228),hem+F*vec(.014,.01,.238)},.0040,SEAM,"cloth",6,.4)
    for side,s in pairs{L=1,R=-1} do
        local sh,el,w = P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        m:tube({sh-C*vec(.085*s,-.010,0),sh-C*vec(.040*s,-.010,0),mix(sh,el,.12),mix(sh,el,.45),mix(sh,el,.80),el,mix(el,w,.35),mix(el,w,.70),mix(el,w,.90)},{.062,.080,.083,.078,.073,.071,.067,.063,.061},CAMEL,"cloth",18,.7,0,{3,4})
        m:ball(el,{.081,.081,.081},CAMEL,"cloth",16,.7)
        m:tube({mix(el,w,.78),mix(el,w,.91)},{.0660,.0650},SEAM,"cloth",18,.6)
        m:tube({mix(el,w,.88),mix(el,w,.99)},{.0420,.0400},"f4eee0","cloth",16,.6)
    end
end

function director.dress(m,actor,p)
    g.dress(m,actor,p)
    m:at(p.H,p.R.head,function() m:at({0,.072,-.010},rx(-6)*rz(-3),director.homburg) end)
    coat(m,p)
end

return director
