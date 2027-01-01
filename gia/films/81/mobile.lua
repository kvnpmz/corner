local d=require("house.drawing")
local phone={}
local navy,ivory,red,gold,teal="152637","fff3cf","ce432e","ffbd54","127777"
local function heart(q,x,y,r,c)
    local pts={}
    for i=0,39 do
        local t=i*math.pi/20
        pts[#pts+1]={x+r*sin(t)^3,y-r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16}
    end
    q:polygon(pts,c)
end
--- The print shop makes two copies from the same camera file.
local function caseprint()
    local p=d.perform({y=.96,by=-3,yaw=-8,pitch=-2,gazeX=9,gazeY=-1,roll=3,smile=.12,brow=.06,rx=-.25,ry=.9,lx=.25,ly=.9},0)
    local aim=p.H+{0,-.011,0}
    local face=d.portrait("M",p,aim+{0,0,1.06},aim,19.6,{.99,.72,.29},516)
    local sheet=d.page(544,1110,"f8df9d")
    sheet:rectangle({10,10,534,1100},nil,red,7)
    sheet:rectangle({10,239,534,773},red)
    sheet:paste(face,14,248)
    for _,x in ipairs{88,272,456} do heart(sheet,x,850,51,red) end
    heart(sheet,438,119,71,red)
    return sheet:grain(5)
end
local function alarm(lit)
    local q=d.page(500,1000,navy)
    q:status(ivory,"6:00")
    q:rectangle({0,128,500,637},lit and red or "962c24")
    q:ellipse({159,171,341,353},nil,ivory,15)
    q:line({250,203,250,262,291,288},ivory,12)
    q:line({141,200,180,162},ivory,21)
    q:line({320,162,359,200},ivory,21)
    q:fit("GOON",{26,389,474,527},ivory)
    q:fit("ALARM",{84,534,416,610},gold)
    q:rounded_rectangle({65,758,435,888},60,teal)
    q:fit("DONE",{102,780,398,863},ivory)
    return q:grain(4)
end
local function watch(on)
    local q=d.page(660,420,on and red or navy)
    if on then
        q:fit("GOON",{26,58,634,234},ivory)
        q:fit("AGAIN",{126,252,534,370},"fff2a7")
    else
        q:fit("6:01",{34,60,626,353},"b0f8de")
    end
    return q:grain(4)
end
local function broken()
    local q=d.page(500,1000,"1a1e2b")
    for j=1,24 do
        local t=j*2.4
        local x,y=250,474
        for i=1,6 do
            local u=t+.37*sin(i*j)
            local nx,ny=x+97*cos(u),y+102*sin(u)
            q:line({x,y,nx,ny},i==1 and "ddd6af" or "81838a",10-i)
            if i==3 then q:line({x,y,x+75*cos(u-.85),y+66*sin(u-.85)},"858897",4) end
            x,y=nx,ny
        end
    end
    q:ellipse({132,356,368,592},"080919","624338",13)
    return q:grain(8)
end
local function choose(sent)
    local q=d.page(500,1000,"172637")
    q:status(ivory,"6:02")
    heart(q,250,395,156,"fd6843")
    q:fit(sent and "SENT" or "SEND",{53,671,447,815},"95ebcf")
    return q:grain(4)
end
function phone.maps()
    local badge=d.page(800,380,teal)
    badge:rectangle({12,12,788,368},nil,gold,7)
    badge:fit("ROSE",{47,48,753,312},ivory)
    return {photo=caseprint(),ringing=alarm(true),ringdim=alarm(false),shattered=broken(),notify=watch(true),clear=watch(false),sent=choose(true),send=choose(false),badge=badge:grain(4),
        board=d.sign("PHONE REPAIR",1480,248,teal,ivory,gold):grain(7),price=d.sign("2 FOR 1",480,161,ivory,red):grain(4),
        sell=d.sign("PHONES",1260,301,red,ivory,gold):grain(4),shop=d.sign("ROSE  MOBILE",1476,231,teal,ivory,gold):grain(4),
        range=d.sign("RANGE   04",695,149,"352831","f5c572","be7949"):grain(4),
        line=d.sign("MOBILE",825,132,ivory,teal):grain(5)}
end
function phone.draw(m,c,screen,print)
    m:box(O,{.086,.174,.014},c,"grain",2)
    for _,i in ipairs{-1,1} do
        m:tube({{i*.042,-.084,0},{i*.042,.084,0}},.0074,c,"grain",10)
        m:tube({{-.042,i*.085,0},{.042,i*.085,0}},.0074,c,"grain",10)
    end
    m:box({.05,.026,0},{.0025,.031,.006},"e6c58a","metal")
    m:box({-.05,.017,0},{.0025,.016,.006},"e6c58a","metal")
    m:box({0,0,.007},{.085,.173,.002},"111125")
    if screen then m:hang(screen,.081,.163,{0,0,.0085},false,-1) end
    m:box({0,.084,.0088},{.017,.002,.001},"92939c","metal")
    m:at(O,ry(180),function()
        if print then m:hang("photo",.085,.173,{0,0,.0076},false,-1) end
        m:box({-.02,.067,.01},{.04,.026,.006},navy,"grain")
        for j=1,2 do
            local x=-.047+.018*j
            m:tube({{x,.067,.012},{x,.067,.015}},.0085,"beab8a","metal",12)
            m:tube({{x,.067,.015},{x,.067,.016}},.0064,"101222","metal",14)
            m:ball({x-.002,.069,.016},.0016,"63b8b3")
        end
    end)
end
function phone.watch(m,on)
    m:tube({{-.029,0,0},{.025,0,0}},.061,navy,"grain",18)
    m:at({0,0,.016},function()
    m:box({0,0,.042},{.084,.059,.021},"122030","grain")
    m:box({0,0,.052},{.082,.057,.005},"cd9b56","metal")
    m:box({0,0,.055},{.078,.052,.004},"292330","grain")
    m:hang(on and "notify" or "clear",.073,.046,{0,0,.0575},false,-1)
    m:box({.043,.004,.045},{.005,.016,.01},"ffa64b","metal")
    end)
end
return phone
