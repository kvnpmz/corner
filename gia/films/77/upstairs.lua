local d=require("house.drawing")
local w=require("laundry")
local u={}
local gold,cream,red,stem="d09a54","ffebc1","a83138","487263"
local function rose(m,s)
    m:ball({-.98*s,-.3*s,-.02*s},{s,.39*s,.16*s},stem,"twill",7)
    m:ball({.88*s,-.37*s,-.02*s},{.84*s,.33*s,.18*s},stem,"twill",7)
    for i=1,5 do
        local a=i*1.2566
        m:ball({s*.56*cos(a),s*.59*sin(a),0},{s*.56,s*.47,s*.24},red,"cloth",7)
    end
    m:ball({0,0,s*.18},{.48*s,.48*s,.16*s},"ee8b55","cloth",7)
end
local function china(m)
    m:lathe(O,{{0,.031},{.009,.032},{.015,.026},{.025,.045},{.05,.059},{.091,.067},{.094,.065},{.094,.061},{.073,.058},{.071,0}},cream,"grain",24,.6)
    m:lathe(O,{{.087,.067},{.092,.068},{.095,.064},{.095,.062}},gold,"metal",24)
    m:lathe(O,{{.077,.06},{.078,0}},"693224","grain",24)
    m:tube({{.06,.076,0},{.084,.08,0},{.094,.071,0},{.091,.047,0},{.073,.035,0},{.049,.031,0}},.007,cream,"metal")
    m:at({0,.054,.058},function() rose(m,.018) end)
end
function u.room(m)
    for i=-8,8 do
        m:box({0,-.024,i*.122},{3,.047,.121},i%3==0 and "a85f32" or "b87546","elm",2.8)
    end
    m:box({0,.52,-.81},{3,1.1,.09},"544032","elm")
    for i=-9,9 do
        m:box({i*.13,.48,-.751},{.123,.97,.045},"50847c","plaster")
    end
    for _,y in ipairs{.04,.124,.635,.711} do
        m:box({0,y,-.727},{3,.072,.091},"934d28","elm")
        m:box({0,y+.037,-.671},{3,.014,.02},gold)
    end
    m:box({.327,.004,-.434},{1.658,.009,.91},"873039","twill",2.4)
    for i=0,5 do
        m:box({.327,.011,.016-i*.019},{1.648,.003,i%2==0 and .009 or .014},({gold,red,stem,cream,red,gold})[i+1],"twill")
    end
    for i=-16,16 do
        m:box({.024*i,.006,.039},{.011,.005,.042+.008*sin(i)},cream,"twill")
    end
    for i=0,2 do
        local x=.06+i*.146
        m:lathe({x,.01,-.183},{{0,.027},{.048,.017},{.055,.036},{.139,.027},{.183,.051}},"612d21","elm",12)
    end
    m:lathe({.491,.178,-.416},{{0,.445,.314},{.024,.467,.32},{.148,.47,.32},{.182,.453,.316},{.183,0}},"9c4344","cloth",20,.6,0,nil,nil,nil,0,.23)
    m:lathe({.491,.34,-.42},{{0,.44,.324},{.028,.457,.337},{.119,.462,.328},{.157,.419,.307},{.16,0}},"b8544c","cloth",20,.6,0,nil,nil,nil,0,.29)
    m:lathe({.491,.309,-.42},{{0,.465,.331},{.012,.467,.333}},gold,"cloth",20,.6,0,nil,nil,nil,0,.28)
    for i=0,4 do m:at({.109+i*.113,.251,-.091},function() rose(m,.024) end) end
    m:ball({.121,.56,-.387},{.101,.174,.288},"a53d42","cloth",16)
    m:at({.118,0,.208},function()
        m:lathe(O,{{0,.047},{.008,.05},{.014,.087},{.025,.105},{.029,.105},{.031,.104},{.017,.068},{.013,0}},cream,"grain",24)
        m:lathe(O,{{.026,.105},{.031,.105},{.032,.098}},gold,"metal",24)
    end)
end
local function brush(m)
    for i=-7,7 do
        local x=i*.019
        m:tube({{x,.002+.001*cos(i),0},{x*.9,.092,0}},{.019,.012},i%3==0 and "b87532" or "d0974f","rib",6)
        m:tube({{x,.002,.021},{x*.9,.083,.012}},{.012,.009},i%4==0 and "b57939" or "e9b655","rib",6)
    end
    m:box({0,.102,0},{.287,.053,.063},"90412a","elm")
    m:box({0,.094,.031},{.279,.009,.007},gold,"metal")
    for _,x in ipairs{-.118,.118} do m:ball({x,.111,.033},.006,gold,"metal") end
    m:tube({{0,.112,0},{0,1.42,0}},.017,"a9642f","elm")
    m:lathe(O,{{.124,.032},{.164,.025},{.175,.019},{.214,.019}},"3c5c59","metal")
    m:lathe(O,{{.175,.021},{.183,.021}},gold,"metal")
end
function u.beat(f)
    local t=f-when("moment.thump")
    local t2=f-when("moment.second")
    local rise=(ease(t,-10,-4)-ease(t,-4,0))*.173+(ease(t2,-12,-5)-ease(t2,-5,0))*.219
    local bounce=.019*(ease(t,0,2)-ease(t,2,4)+ease(t2,0,2)-ease(t2,2,5))
    return rise+bounce
end
function u.action(m,f)
    local h=u.beat(f)
    local a=-6+42*h
    m:at({-.085-.15*h,h+math.abs(sin(a*.01745))*.137,.099},ry(-8)*rz(a),function() m:part("broom",brush) end)
    local y=u.jump(f)
    m:at({.118,.014+y,.208},rz(-y*110),function() m:part("china",china) end)
end
function u.jump(f)
    local a,b=(f-when("moment.thump"))/30,(f-when("moment.second"))/30
    return math.max(0,1.07*a-4.9*a*a,1.51*b-4.9*b*b)
end
function u.shadows(f)
    return {d.shadow({-.085,0,.099},{.176,.049},.54/(1+15*u.beat(f))),d.shadow({.118,0,.208},{.12,.103},.56)}
end
local function trim(m)
    for _,x in ipairs{-.355,.355} do
        m:box({x,2.862,0},{.034,1.47,.545},"436465","metal",2)
    end
    m:box({0,2.862,-.253},{.709,1.47,.05},"18242a","metal")
    m:box({0,2.862,.239},{.709,1.47,.05},"234149","metal",2)
    for i=0,2 do
        m:box({0,2.165+.549*i,.267},{.77,.043,.05},gold,"metal")
    end
    m:hang("parcel",.561,.136,{0,2.318,.269},false)
end
function u.chute(m)
    m:at(w.hamper,trim)
end
local function parcel(m,i)
    if i==6 then
        m:lathe(O,{{-.104,.01},{-.087,.261,.131},{-.046,.347,.18},{0,.398,.213},{.041,.35,.196},{.09,.259,.14},{.128,.026},{.129,0}},cream,"cloth",24,.76,0,nil,nil,nil,0,.49)
        m:lathe(O,{{-.012,.392,.209},{0,.405,.221},{.013,.389,.214}},red,"cloth",24,.58,0,nil,nil,nil,0,.49)
        for j=-1,1 do m:at({j*.176,.001,.215},function() rose(m,.043) end) end
        return
    end
    local c=({"f0ddbd","c17e72","e7d9c5","8faba5","fae6bb"})[i]
    for j=-1,1 do
        local r=(i==1 and .264 or .313)-.008*j+.011*sin(i*3+j)
        local z=(i==1 and .167 or .197)+.012*cos(i+3*j)
        local h=.069*j
        m:lathe({.012*sin(i+j),h,.008*cos(i-j)},{{-.048,0},{-.048,r*.88,z*.92},{-.033,r,z},{.004,r+.008,z+.008},{.036,r,z},{.041,r*.9,z*.94},{.042,0}},c,"twill",20,.5,0,nil,nil,nil,0,.34)
    end
end
--- Each hem unrolls after its own folded bundle meets the pile.
local function hem(m,i,j)
    if i<3 or i==6 then return end
    local l=(i==5 and .443 or .224)*(.52+.48*ease(j,-2,7))
    local x=(i%2==0 and .119 or -.153)
    local function edge(k,b)
        local u=k/14
        local y=.093-u*l*(.84+.16*sin(k*.44+i))+.01*sin(8*u+b)
        local z=.116+.137*ease(u,0,.34)+.028*u+.037*u*sin(i+u*4.2+k*0.01+j*.42)*(1-ease(j,0,10))+.016*cos(1.37*b+i)
        return {x+.028*b+.018*sin(u*4.1+i)+.023*u*b/5,y,z}
    end
    for k=0,13 do
        for b=-5,4 do
            local c=k==12 and (i%2==1 and red or cream) or ({"e6b89a","e8d2a8","e5b0a1","dae2cb","f4deb6"})[i]
            m:quad({edge(k+1,b),edge(k+1,b+1),edge(k,b+1),edge(k,b)},c,"cloth")
        end
    end
end
function u.land(i) return when("moment.spill")+17+(i-1)*7 end
--- A soft landing compresses the pile. The last pillow rocks once on the others.
function u.height(i,f)
    local t=f-u.land(i)
    local rest=.232+.183*(i-1)
    if t<0 then return rest+(2.25-rest)*(1-((t+17)/17)^2) end
    local v=math.max(0,1.34*t/30-4.9*(t/30)^2)
    return rest+v*.82-.024*(ease(t,0,1)-ease(t,1,5))
end
function u.delivery(m,f)
    m:at(w.hamper,function()
        local t=f-when("moment.spill")
        local swing=ease(t,-10,0)-ease(t,47,57)
        m:at({0,2.123,-.229},rx(85*swing),function()
            m:box({0,0,.25},{.69,.029,.501},"6d8178","metal")
            m:box({0,-.021,.25},{.621,.029,.432},"283942","metal")
        end)
        for i=1,6 do
            local j=f-u.land(i)
            if j>=-17 then
                local fall=ease(j,-17,0)
                local twist=6*sin(i*7.38)+(-1)^i*(15*sin(fall*math.pi)+7*(ease(j,0,4)-ease(j,4,11)))
                m:at({.037*sin(i*3.7)*fall,u.height(i,f),.023*cos(i)*fall},rz(twist)*ry(sin(i*5)*13*fall)*rx(58*(1-fall)),function()
                    m:part("linen"..i,function() parcel(m,i) end)
                    hem(m,i,j)
                end)
            end
        end
    end)
end
return u
