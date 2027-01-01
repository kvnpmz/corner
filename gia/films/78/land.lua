local land={}
local ink,rust,glass,brass="1b2130","815045","354959","efb866"
--- A row of hooded lights carries the stop order all the way down the line.
function land.signal(m)
    m:part("semaphore",function()
        m:box({0,.23,0},{.43,.72,.48},"5e5154","plaster")
        m:tube({{0,.54,0},{0,4.18,0}},.073,ink,"metal")
        for i=1,5 do
            m:tube({{0,.058+i*.49,0},{0,.303+i*.49,0}},.077,"e0c5a4","metal")
        end
        m:box({0,3.276,-.074},{.65,1.25,.128},"a96f4e","metal")
        m:box({0,3.28,.024},{.596,1.173,.128},"171825","metal")
        for _,y in ipairs{3.014,3.558} do
            local red=y>3.15
            m:tube({{0,y,.071},{0,y,.23}},.246,"2d2b3a","metal",18)
            m:tube({{0,y,.22},{0,y,.253}},.218,"0f1320","metal",18)
            m:ball({0,y,.24},{.186,.186,.07},red and "ff1826" or "244752","grain",18,.72,red and 61 or 8)
            m:box({0,y+.252,.239},{.561,.043,.367},ink,"metal")
        end
        for _,x in ipairs{-.186,.186} do m:tube({{x,.19,-.21},{x,3.98,-.21}},.017,rust,"metal",6) end
        for i=1,12 do m:box({0,i*.312,-.218},{.401,.031,.033},rust,"metal") end
    end)
end
function land.sky(m)
    m:quad({{-70,-8,-61},{70,-8,-61},{70,68,-61},{-70,68,-61}},"fff5e8","plaster",{5,3},nil,60)
    for j=1,3 do
        local z=-56+7*j
        for i=-10,10 do
            local x=i*5.43+3*sin(i*j)
            local y=(8+4*cos(i*.9+j*5)+3*sin(i*1.8+j))*(1-.21*j)
            local c=({"706075","544c61","354356"})[j]
            m:ball({x,-3,z},{8.4,y+3,4},c,"plaster",9,.19)
            if j==3 then
                for k=1,6 do
                    local ht=1.7+1.5*sin(i*k*.784)
                    m:tube({{x+k,0,z+5},{x+k,ht*1.44,z+5}},{ht*.435,.024},"313e46","grain",6,.18)
                end
            end
        end
    end
end
local function telegraph(m,x,a,b,count)
    for i=0,count do
        local z=a+(b-a)*i/count
        m:at({x,0,z},function()
            m:part("post",function()
                m:tube({{0,0,0},{0,6.41,0}},{.127,.084},"54373b","elm",7)
                for _,y in ipairs{5.24,5.97} do
                    m:box({0,y,0},{2.133,.115,.14},"63403c","elm")
                    for _,k in ipairs{-.9,-.51,.51,.9} do
                        m:tube({{k,y,0},{k,y+.26,0}},.036,ink,"metal",6)
                        m:tube({{k,y+.136,0},{k,y+.22,0}},.071,"75908b","metal",7)
                    end
                end
            end)
        end)
        if i<count then
            for _,off in ipairs{-.9,-.51,.9} do
                local pts={}
                for k=0,8 do
                    local t=k/8
                    pts[#pts+1]={x+off,6.156-.66*sin(pi*t),z+t*(b-a)/count}
                end
                m:tube(pts,.016,ink,"metal",5)
            end
        end
    end
end
function land.track(m,long)
    local len=long and 76 or 36
    m:box({0,-.327,10-len/2},{3.52,.19,len},"635158","plaster",.92)
    for i=1,math.floor(len/.67) do
        local z=10-.67*i
        m:box({0,-.187,z},{2.46,.10,.271},i%3==0 and "523436" or "463136","elm")
        if i<25 then
            for _,x in ipairs{-.868,.868} do
                m:box({x,-.108,z},{.131,.068,.143},"332933","metal")
            end
        end
    end
    for _,x in ipairs{-.75,.75} do
        m:box({x,-.08,10-len/2},{.069,.123,len},"7c5044","metal")
        m:box({x,-.026,10-len/2},{.109,.052,len},"c3a484","metal",1.6,8)
        m:box({x,-.002,10-len/2},{.055,.005,len},"ffd6a0","metal",2)
    end
end
local function ground(m)
    m:box({0,-.534,-14},{110,.46,88},"7c5951","plaster",.41,30)
end
local function water(m)
    m:at({-7,0,-13},function()
        for _,x in ipairs{-1.02,1.02} do
            for _,z in ipairs{-1.02,1.02} do
                m:box({x,2.4,z},{.143,5.37,.143},rust,"metal")
                m:tube({{-x,.14,z},{x,4.62,z}},.05,rust,"metal")
            end
        end
        m:lathe(O,{{4.64,0},{4.64,1.86},{4.91,1.96},{7.18,1.96},{7.18,0}},"8a4940","elm",18,.25,0,{5,2})
        for _,y in ipairs{4.68,5.06,6.74,7.12} do m:tube({{0,y,0},{0,y+.09,0}},1.998,ink,"metal",20) end
        m:lathe(O,{{7.19,2.27},{7.32,2.27},{8.3,0}},glass,"metal",16,.23)
    end)
end
function land.valley(m)
    land.sky(m)
    ground(m)
    land.track(m,true)
    for _,j in ipairs{-1,1} do
        telegraph(m,5.57*j,1,-50,5)
        for i=0,8 do
            m:at({j*1.886,0,-.64-i*6.53},land.signal)
            m:box({j*3.04,.302,-1-i*6.53},{.187,1.24,.19},"8c684f","elm")
        end
    end
    water(m)
end
function land.road(m)
    land.sky(m)
    m:box({0,-.088,-1},{90,.176,75},"ac8066","plaster",.52,30)
    for i=-18,18 do
        local x=i*1.74
        m:box({x,.43,-4.24},{.146,.923,.152},"623e36","elm")
        m:box({x,.85,-4.24},{.151,.177,.16},"e5c089","elm")
        if i<18 then
            for _,h in ipairs{.37,.695} do m:box({x+.88,h,-4.18},{1.78,.102,.079},"844641","elm") end
        end
    end
    for _,i in ipairs{-1,1} do telegraph(m,5.94*i,-6,-42,4) end
    for i=-8,8 do
        local x=i*2.45
        local h=1.1+1.55*(1+sin(i*8))
        m:tube({{x,0,-13},{x,h+.23,-13}},{.25,.08},"664137","elm")
        m:ball({x,h*.87,-13},{1,h*.921,1.11},"4f604c","plaster",9,.25)
        m:ball({x+.54,h*.94,-13},{.77,h*.58,.9},"78824c","plaster",7,.31)
        for k=1,7 do
            m:ball({x+k*.212,.111,-3.852-.137*(k%2)},{.24,.153*(1+.73*sin(k*i)),.27},k%2==0 and "ab7136" or "77704b","plaster",7,.11)
        end
    end
    water(m)
end
function land.grade(m)
    land.sky(m)
    ground(m)
    land.track(m,false)
    water(m)
    telegraph(m,-3.8,3,-34,4)
    m:at({2.18,0,-7},land.signal)
    for i=1,11 do
        m:box({3.97,.26,5-i*1.75},{.135,1.25,.158},"71493c","elm")
    end
end
function land.siding(m)
    land.sky(m)
    ground(m)
    m:at(O,ry(90),function() land.track(m,false) end)
    m:box({3.113,2.04,2.595},{.153,5,.164},ink,"metal")
    m:tube({{3.113,-.38,2.595},{3.113,1.376,2.595}},.118,ink,"metal")
    m:box({1.532,4.21,2.492},{3.25,.121,.144},ink,"metal")
    m:tube({{3.113,3.38,2.492},{.825,4.19,2.492}},.05,rust,"metal")
    m:at({0,1.108,2.596},function()
        m:box({0,3.31,0},{.706,1.3,.194},ink,"metal")
        for _,y in ipairs{3.043,3.599} do
            m:tube({{0,y,.091},{0,y,.292}},.269,"332636","metal",20)
            m:ball({0,y,.278},{.231,.231,.091},y>3.2 and "ff1828" or glass,"grain",20,.73,y>3.2 and 61 or 8)
            m:box({0,y+.282,.231},{.654,.037,.524},ink,"metal")
        end
    end)
    telegraph(m,-3.1,-3.77,-41,4)
    water(m)
end
return land
