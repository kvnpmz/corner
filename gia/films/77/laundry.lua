local d=require("house.drawing")
local laundry={base=vec(1.29,0,.24),bottle=vec(1.045,.982,.447),hamper=vec(-1.365,.026,.538)}
local ivory,ink,petrol,rim,butter="f4e8cc","192837","14636b","a8a999","ffc362"
local function wheel(m,x,y,z,r,h,col,mat)
    m:tube({{x,y,z},{x,y,z+h}},r,col,mat or "metal",32,.3,0,nil,{0,1,0})
end
local function hoop(m,z,r,t,col)
    m:at({0,.446,z},rx(90),function()
        m:lathe(O,{{0,r+t},{.012,r+t},{.024,r+t*.75},{.027,r},{0,r}},col,"metal",32,.55)
    end)
end
--- Clutch, spin and final coast use the same stops as the motor sound.
function laundry.speed(f)
    return (.16+.84*ease(f,when("moment.rev")-28,when("moment.rev")+8))*(1-ease(f,when("moment.ding")-38,when("moment.ding")-3))
end
local function ramp(t,a,b)
    local u=math.min(1,math.max(0,(t-a)/(b-a)))
    return (b-a)*(u^3-.5*u^4)+math.max(0,t-b)
end
function laundry.angle(f)
    local rev,stop=when("moment.rev"),when("moment.ding")
    return -24*(f*.16+.84*ramp(f,rev-28,rev+8)-ramp(f,stop-38,stop-3))
end
local function enamel(m)
    m:box({0,.061,0},{.676,.11,.625},"38414a","metal")
    m:box({0,.51,0},{.762,.878,.716},"b9b39e","metal",.91)
    m:box({0,.431,.361},{.742,.705,.036},"eee3cb","plaster")
    m:box({0,.874,.365},{.754,.17,.041},petrol,"metal")
    m:box({0,.965,0},{.785,.034,.769},ivory,"metal")
    m:box({0,.792,.387},{.745,.014,.006},rim)
    m:box({-.226,.887,.39},{.245,.118,.015},"21424b","metal")
    m:box({-.226,.89,.401},{.232,.101,.023},ivory)
    m:box({-.226,.914,.415},{.172,.014,.019},"977649","metal")
    m:hang("brand",.145,.039,{-.226,.863,.418},false)
    wheel(m,.198,.875,.38,.067,.015,ink)
    wheel(m,.198,.875,.395,.053,.038,ivory)
    m:box({.198,.905,.435},{.008,.031,.01},"993b28")
    for i=-6,6 do
        local a=i*.34
        m:at({.198,.875,.388},rz(i*19.48),function()
            m:box({0,.071,0},{.004,.008,.005},butter)
        end)
    end
    wheel(m,.313,.872,.387,.028,.016,ink)
    wheel(m,0,.446,.377,.306,.021,"746154")
    wheel(m,0,.446,.399,.27,.014,"132431")
    hoop(m,.395,.266,.044,"c8bb9e")
    hoop(m,.415,.243,.029,ink)
    hoop(m,.439,.225,.02,"58848a")
    m:box({.284,.448,.433},{.057,.141,.041},"efe3c5","metal")
    m:box({.283,.448,.456},{.041,.092,.036},"92857b","metal")
    m:box({-.276,.45,.429},{.068,.146,.052},ink)
    for _,y in ipairs{.402,.492} do wheel(m,-.274,y,.452,.011,.006,rim) end
    for i=0,5 do m:box({.215+i*.021,.123,.38},{.01,.042,.006},"6e6560") end
end
local function drum(m)
    local colors={"9e4e3d","418793","d8b281","475976","bc6666","a4967d","5f8783","969bc2","c67a51","45697c"}
    for j=1,10 do
        m:at(O,rz(j*36),function()
            m:ball({0,.137,.003},{.089,.086,.015},colors[j],"twill",10,.33)
            m:ball({-.057,.105,.009},{.05,.071,.012},colors[j%10+1],"cloth",8,.44)
            m:ball({.03,.184,.018},{.03,.016,.005},"d1d0a5","cloth",8)
        end)
    end
end
local function glass(m)
    for i=1,2 do
        local arc={}
        for j=0,8 do
            local a=i*math.pi+.43+j*.12
            arc[j+1]={.20*math.cos(a),.446+.20*math.sin(a),.46}
        end
        m:tube(arc,{.002,.005,.009,.011,.012,.012,.008,.005,.001},i==2 and "617f93" or "d8e1ce","paint",6)
    end
end
function laundry.wash(m,f)
    local shift=.003*laundry.speed(f)
    m:at(laundry.base+vec(shift*sin(f*1.19),0,0),rz(.11*laundry.speed(f)*sin(f*.84)),function()
        m:part("enamel",enamel)
        m:at({0,.446,.421},rz(laundry.angle(f)),function() m:part("clothes",drum) end)
        m:part("glass",glass)
        local going=f<when("moment.ding")
        m:ball({.313,.872,.404},{.019,.019,.007},going and "ffaa42" or "8cedaa","grain",10,.55,-1)
        m:hang(f<when("moment.rev") and "wash" or going and "spin" or "done",.186,.082,{.006,.877,.388},false,-1)
    end)
end
function laundry.pump(m)
    m:lathe(laundry.bottle,{{0,.061,.044},{.008,.071,.052},{.148,.071,.052},{.169,.065,.048},{.185,.036,.032},{.192,.026},{.194,0}},ivory,"plaster",16,.6,0,nil,nil,nil,0,.51)
    m:at(laundry.bottle,function()
        m:lathe(O,{{.033,.072,.053},{.114,.072,.053}},petrol,"grain",16,.5,0,nil,nil,nil,0,.51)
        m:hang("lotion",.12,.048,{0,.077,.055},false)
        m:lathe(O,{{.182,.032},{.187,.036},{.213,.036},{.217,0}},petrol,"rib",14,.4)
        m:lathe(O,{{.213,.012},{.24,.012},{.24,0}},rim,"metal",12)
    end)
end
function laundry.press(f)
    local t=f-when("moment.ek")
    return ease(t,-2,4)-ease(t,9,15)
end
function laundry.cap(f)
    return laundry.bottle+vec(0,.267-.026*laundry.press(f),0)
end
function laundry.head(m)
    m:lathe(O,{{-.032,.011},{-.014,.011},{-.014,.032},{-.009,.034},{-.001,.032},{0,0}},petrol,"metal",14)
    m:box({.042,-.007,0},{.108,.014,.027},petrol,"metal")
    m:box({.095,-.014,0},{.019,.022,.027},petrol,"metal")
    m:box({.098,-.026,0},{.011,.005,.014},ink)
end
--- A wicker hamper has an open rim, crossed cane, a dark liner and two ears.
function laundry.basket(m)
    m:lathe(O,{{0,.312,.207},{.31,.393,.28},{.31,.371,.26},{.067,.311,.208},{.067,0}},"6d3a27","elm",24,.4,0,nil,nil,nil,0,.65)
    for i=0,8 do
        local y=.025+i*.032
        local x,z=.321+y*.26,.216+y*.235
        m:lathe(O,{{y,x-.002,z-.002},{y+.012,x+.009,z+.009},{y+.028,x+.003,z+.003}},i%2==0 and "bf8143" or "ac6634","elm",24,.2,0,nil,nil,nil,0,.65)
    end
    for _,s in ipairs{-1,1} do
        for i=-4,4 do
            local u=i*.197
            local z=s*(1-math.abs(u)^(2/.65))^(.65/2)
            m:tube({{u*.333,.025,.225*z},{u*.401,.313,.29*z}},.008,"d08b4e","elm",5)
        end
        m:tube({{s*.38,.282,-.106},{s*.42,.39,-.078},{s*.42,.39,.078},{s*.38,.282,.106}},.018,"b87946","elm")
    end
    m:lathe(O,{{.294,.39,.28},{.308,.406,.295},{.337,.404,.293},{.34,.371,.26},{.315,.367,.257}},"daa065","elm",24,.45,0,nil,nil,nil,0,.65)
end
function laundry.fold(m,color,w,h)
    m:lathe(O,{{0,w*.95,w*.62},{.013,w,w*.67},{h*.73,w,w*.67},{h,w*.95,w*.63},{h,0}},color,"cloth",16,.34,0,nil,nil,nil,0,.31)
    m:box({-.54*w,h*.53,.668*w},{.032,h*.7,.006},"f5dabc","twill")
end
function laundry.full(m,n)
    laundry.basket(m)
    local c={"c35544","e6bc78","78afaf","efe5ce","455076","874251"}
    for i=0,4 do
        m:at({.008*sin(n+i),.195+i*.083,.01*cos(n-i)},ry(9*sin(i+2*n))*rz(3*sin(n+i)),function()
            laundry.fold(m,c[(i+n)%6+1],.3-.012*i,.089)
        end)
    end
    m:hang("apt"..n,.23,.106,{0,.168,.273},false)
end
return laundry
