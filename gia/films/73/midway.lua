local d=require("house.drawing")
local fair=require("fair")
local art={}
local garnet,red,navy,cream,gold,wood="761d32","c32d39","183b57","ffe0a5","e59731","662d23"
local function rays()
    local p=d.page(768,768,"db925d")
    local function at(t)
        return {384+820*cos(t),467+820*sin(t)}
    end
    for i=0,15 do
        local t=i*pi/8
        p:polygon({{384,467},at(t),at(t+.18)},i%2==1 and "f8c176" or "f5b96b")
    end
    p:ellipse({278,361,490,573},"ffe39a")
    for i=0,17 do
        local x=i*73%748
        local y=522+37*i%180
        p:ellipse({x-126,y,x+80,y+44},"bc6d52")
    end
    for i=0,40 do
        local x=i*197%758
        local y=322+i*271%415
        p:line({x,y,x+23+i%23,y-2},"f5b775",3)
    end
    return p:grain(11)
end
local function waves()
    local p=d.page(768,243,"143551")
    for j=0,4 do
        for i=-1,6 do
            local x,y=i*128+(j%2)*64,7+j*44
            p:ellipse({x,y,x+140,y+174},"a4d4c4")
            p:ellipse({x,y+6,x+140,y+180},j%2==0 and "397983" or "1e5770")
            p:ellipse({x+15,y+18,x+125,y+188},"194560")
            p:ellipse({x+10,y+22,x+120,y+192},"347483")
            p:ellipse({x+30,y+33,x+86,y+154},"173f59")
        end
    end
    return p:grain(9)
end
function art.maps(t)
    t.shoot=d.sign("DUCK SHOOT",920,170,"96232e","fff2bb","f2ad4b",true):grain(7)
    t.prize=d.sign("PRIZE",400,138,"1a3a67","ffe09c","e9aa3f",true):grain(6)
    t.sunburst=rays()
    t.pond=waves()
end
local function bulb(m,x,y,z,k,lit)
    m:ball({x,y,z},{.025*k,.025*k,.015*k},"793825","metal",8)
    m:ball({x,y,z+.013*k},{.019*k,.019*k,.014*k},lit and "fff5bc" or "ef9631","grain",9,.7,-1)
    m:ball({x-.003*k,y+.005*k,z+.026*k},.006*k,"ffffde","flat",6,.7,-1)
end
local function awning(m,x,y,z,n,w)
    for i=-n,n do
        local c=i%2==0 and red or cream
        local b=x+i*w
        m:box({b,y+.45,z},{w,.92,.043},c,"cloth")
        m:ball({b,y,z},{w*.505,w*.46,.029},gold,"elm",16)
        m:ball({b,y+.011,z+.006},{w*.501,w*.46,.029},c,"cloth",16)
        m:box({b,y+w*.29,z+.021},{w,w*.62,.016},c,"cloth")
    end
end
local function jewel(m,x,y,z,size)
    m:at({x,y,z},rz(45),function()
        m:box(O,{size,size,.015},gold,"metal")
        m:box({0,0,.009},{size*.7,size*.7,.012},garnet,"elm")
        m:ball({0,0,.018},size*.185,"ffe08c","metal",10)
    end)
end
--- A miniature pier show with two hinged plates on a real rail.
function art.range(m)
    m:at(fair.target(0,0,0),ry(-90),function()
        m:box({0,0,-.71},{4,4,.04},navy,"elm")
        m:hang("sunburst",1.86,1.86,{0,.136,-.676},false,-1)
        m:box({0,-.508,-.173},{2.24,.118,.896},wood,"elm")
        m:box({0,-.451,-.17},{2.26,.015,.9},"874331","elm")
        m:box({0,-.496,.285},{2.08,.081,.048},red,"elm")
        m:box({0,-.46,.307},{2.2,.014,.023},gold,"metal")
        m:box({0,-.543,.296},{2.2,.023,.027},gold,"metal")
        m:box({0,-1.081,.219},{2.27,1.08,.088},garnet,"elm")
        m:hang("pond",1.626,.509,{0,-.788,.27})
        for i=-6,6 do bulb(m,i*.104,-.498,.311,.72,i%2==0) end
        for i=-5,5 do
            m:box({i*.20,-1.34,.28},{.195,.62,.027},i%2==0 and red or cream,"elm")
        end
        m:box({0,-1.024,.313},{2.4,.041,.057},gold,"metal")
        m:box({0,.566,-.058},{1.26,.33,.112},wood,"elm")
        m:box({0,.574,.008},{1.235,.316,.05},gold,"elm")
        m:box({0,.574,.036},{1.192,.29,.019},navy,"elm")
        m:hang("shoot",1.088,.20,{0,.571,.052},false,-1)
        for i=-7,7 do
            for _,y in ipairs{.447,.70} do bulb(m,i*.074,y,.05,.67,i%3~=0) end
        end
        awning(m,0,.897,.154,6,.18)
        for _,s in ipairs{-1,1} do
            local x=s*.633
            m:box({x,.19,-.073},{.093,1.46,.117},garnet,"elm")
            m:box({x-s*.041,.19,-.007},{.014,1.46,.019},gold,"metal")
            for j=-4,8 do bulb(m,x,.095*j,-.008,.84,j%3~=1) end
            for i=0,3 do
                m:tube({{s*(.72+i*.066),-.44,-.23},{s*(.684+i*.066),.23,-.22},{s*(.49+i*.086),.874,-.188}},
                    {.103,.09,.118},i%2==0 and garnet or red,"cloth",11)
            end
            local u=s*fair.width
            m:box({u,-.438,-.101},{.104,.021,.34},navy,"metal")
            m:tube({{u-.068,-.42,0},{u+.068,-.42,0}},.027,wood,"elm",12)
            for _,a in ipairs{-.049,.049} do
                m:box({u+a,-.425,.009},{.024,.051,.058},gold,"metal")
                m:ball({u+a,-.424,.04},.007,cream,"metal")
            end
        end
        m:lathe({-.009,-.444,0},{{0,.087},{.015,.087},{.023,.067},{.03,.057},{.03,0}},navy,"elm",20)
    end)
end
--- Reverse view across the midway at dusk. The line of fire runs away from this set.
function art.stall(m)
    m:box({0,0,0},{9,.01,8},wood,"elm")
    m:box({0,1.6,-2.21},{10,6,.07},"26344d","plaster")
    for i=-12,12 do
        local x=i*.356
        m:box({x,.801,-1.92},{.35,1.523,.22},i%2==0 and "772f3b" or "974440","elm")
        m:box({x,1.28,-1.738},{.32,.78,.19},navy,"elm")
        m:box({x,.941,-1.622},{.36,.067,.14},gold,"elm")
    end
    m:box({0,1.682,-1.72},{9,.092,.157},garnet,"elm")
    awning(m,0,2.101,-1.62,14,.326)
    for i=-17,17 do bulb(m,i*.214,1.682,-1.636,1.18,i%3~=0) end
    for _,x in ipairs{-1.07,-.508,.706,1.52,2.268} do
        m:box({x,1.54,-.91},{.081,3.08,.078},wood,"elm")
        m:box({x,1.54,-.864},{.053,3.08,.016},red,"elm")
        for j=0,16 do bulb(m,x,.76+j*.093,-.854,.97,j%3~=0) end
        jewel(m,x,1.89,-.83,.081)
    end
    local last
    for i=-22,22 do
        local x=i*.136
        local y=2.252-.122*cos(2.5*x-.11)
        local p=vec(x,y,-.476)
        if last then m:tube({last,p},.006,wood,"elm") end
        m:box(p-vec(0,.018,0),{.016,.035,.016},"512922","metal")
        m:ball(p-vec(0,.045,0),{.022,.032,.022},i%4==0 and "ff9651" or "ffebae","flat",9,.6,-1)
        last=p
    end
    m:box({0,.855,.707},{2.712,.068,.377},wood,"elm")
    m:box({0,.894,.712},{2.72,.011,.387},"b26733","elm")
    m:box({0,.803,.9},{2.72,.094,.013},garnet,"elm")
    m:box({0,.85,.905},{2.76,.015,.018},gold,"metal")
end
return art
