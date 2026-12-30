local o=require("objects")
local d=require("house.drawing")
local aim=require("aim")
local g={}
local dresses={A={"234649","041f32","c8cfdb"},B={"c088e4","763f95","ffe3ce"},W={"d13e54","691134","b8bcdc"}}

local function coiffure(m,k)
    local wool=dresses[k][3]
    if k=="A" then
        m:ball({0,.104,-.094},{.092,.079,.079},wool,"rib",14,.75,8)
        m:tube({{-.07,.114,-.07},{0,.156,-.056},{.07,.126,-.08}},.011,"d9ac54","metal",8,.6,8)
    end
    for _,s in ipairs{-1,1} do
        for j=0,4 do
            local y=j*.009
            if k=="B" then
                m:ball({(.085-j*.013)*s,.065+j*.016,.047+j*.004},{.038,.035,.044},j%2==0 and wool or "d8bcb3","rib",10,.7,8)
                m:ball({s*.082,.053-j*.026,-.041},{.042,.039,.069},wool,"rib",10,.7,8)
            else
                m:tube({{-.037*s,.128+y,.019},{s*.042,.086+y,.095},{s*.087,.048+y,.05},{s*.094,.026+y,-.024},{s*.04,.103+y,-.113}},
                  {.018,.015,.017,.018,.012},j%2==0 and wool or "8c8d9f","cloth",8,.57,8)
            end
        end
        if k~="B" then
            m:tube({{s*.049,.102,.079},{s*.081,.045,.065},{s*.082,-.032,.05},{s*.083,-.098,.03}},
              {.014,.014,.01,.002},wool,"rib",8,.69,8)
        end
        if k=="W" and s==-1 then m:ball({-.098,-.018,.011},{.019,.026,.017},"edf0bb","metal",10,.64,8) end
    end
end

function g.dress(k,m,p)
    local silk,hem=table.unpack(dresses[k])
    local S,C,P,R=p.S,p.C,p.P,p.R
    m:at(S,C,function() m:band(k) end)
    m:at(p.H,R.head,function() coiffure(m,k) end)
    local hip=P.root+R.root*{0,0,.04}
    local mid=mix(hip,S,.52)+C*{0,0,.024}
    m:hoops({{hip-R.root*{0,.13,0},R.root,.23,.18},{hip,R.root,.204,.166},{mid,C,.163,.134},
         {S+C*{0,-.127,.046},C,.192,.126},{S+C*{0,-.026,.049},C,.21,.113},
         {S+C*{0,.035,.041},C,.158,.099},{S+C*{0,.049,.036},C,.07,.072}},silk,"cloth",20,.72,8,{2,2})
    m:at(S,C,function()
        m:lathe({0,0,.041},{{.012,.129,.112},{.067,.094,.083},{.094,.099,.088}},hem,"rib",18,.56,8)
        for _,s in ipairs{-1,1} do
            m:tube({{s*.114,.041,.086},{s*.085,.006,.137},{s*.048,-.02,.157},{0,-.032,.171}},.014,k=="A" and "e5cea1" or hem,"rib",9,.7,8)
        end
        for j=1,3 do m:ball({0,-.045-j*.043,.171},{.009,.011,.006},hem,"elm",8,.6,8) end
    end)
    for _,s in ipairs{1,-1} do
        local side=s==1 and ".L" or ".R"
        local sh,el,w=P["upperarm01"..side],P["lowerarm01"..side],P["wrist"..side]
        local knee,foot=P["lowerleg01"..side],P["foot"..side]
        m:tube({sh-.045*s*C:col(1),sh,mix(sh,el,.25),el,mix(el,w,.5),w},
               {.065,.077,.068,.053,.052,.039},silk,"cloth",10,.71,8)
        m:tube({mix(el,w,.825),w},{.047,.043},hem,"rib",10,.58,8)
        m:tube({P["upperleg01"..side],knee,mix(knee,foot,.48),foot},{.095,.066,.057,.034},hem,"cloth",9,.6,8)
        m:at(foot,R["foot"..side],function()
            m:ball({0,-.045,.059},{.054,.047,.128},"271629","elm",9,.53,8)
            m:ball({0,-.01,-.014},{.055,.048,.062},"331626","elm",8,.52,8)
        end)
    end
end

function g.raise(k,f)
    if f<230 then
        local t=({P=117,B=115,H=119,W=116})[k]
        return ease(f,t,t+9)-ease(f,t+29,t+46)
    elseif k=="B" then
        return ease(f,381,395)-ease(f,413,428)+ease(f,967,987)-ease(f,1167,1179)+ease(f,1701,1714)
    end
    return 0
end

local function bidder(p,side,x,y,z)
    local s=side=="R" and -1 or 1
    return d.spec(p.S+p.C*{x,y,z},p.C*{s*.8,-1,-.4},p.C*{-.27*s,.19,1},p.C*{-s,0,-.27},"hold")
end

function g.pose(k,p,f)
    local u=g.raise(k,f)
    local arms={}
    local s=(k=="H" or k=="W") and 1 or -1
    local side=s==1 and "L" or "R"
    local rock=k=="B" and (pulse(f,399,4)-pulse(f,408,4)) or 0
    local knit=.014*sin(f*.54)
    local lift=k=="B" and -.23+knit or -.32
    arms[side]=bidder(p,side,s*mix(.19,.245,u)+rock*.025,mix(lift,.065,u),.324-.095*u)
    if k=="B" then
        arms.L=bidder(p,"L",.137,-.184-knit,.336)
        if f>=1699 and f<1761 then
            local present=ease(f,1732,1747)
            local tip=p.H+p.R.head*vec(.106,-.011-.19*(1-present),.14+.046*(1-present))
            local adjust=d.touching("L",tip,{1,-.97,.15},{-.62,.71,.25},{-.5,-.2,-.9},"pinch","pinch")
            arms.L=d.blend(arms.L,{ease(f,1710,1729)-ease(f,1750,1760),adjust,{.06,.01,.086}})
        end
        if f>=1761 then
            local at=d.crew("G",f)
            local hit=at.H+at.R.head*{-.105,-.069,.086}+vec(-.0167,-.011,.004)
            local a=ease(f,1760,1770)-ease(f,1771,1777)*.19+ease(f,1777,1783)*.19-ease(f,1784,1794)
            local pat=d.touching("L",hit,{.32,-1,.16},{.04,.86,.54},{1,.01,-.15},"flat","palm")
            arms.L=d.blend(arms.L,{a,pat,{.018,.092,.051}})
        end
    elseif k=="P" then
        local cover=ease(f,580,593)-ease(f,628,631)+ease(f,1531,1540)-ease(f,1547,1556)
        local swap=ease(f,1539,1549)
        local palm=d.touching("L",p.H+p.R.head*{.043-.089*swap,-.015,.171},{1,-1,.4},{-.55,.94,0},{0,0,-1},"flat","palm")
        arms.L=d.blend(bidder(p,"L",.213,-.29,.34),{cover,palm,{.016,.055,.142}})
    elseif k=="H" then
        arms.R=bidder(p,"R",-.141,-.18,.35)
    elseif k=="W" then
        local mute=d.touching("R",p.H+p.R.head*{-.108,-.022,.018},{-.86,-1,.4},{.22,.98,0},{1,-.3,0},"two","index")
        arms.R=d.blend(bidder(p,"R",-.151,-.217,.32),{ease(f,1506,1517),mute,{-.128,.07,.087}})
    end
    return d.repose(p,arms)
end

function g.patch(m,p,f)
    m:at(p.H,p.R.head,function()
        for _,s in ipairs{-1,1} do
            m:ball({s*.083,.015,-.026},{.025,.068,.08},"a4a2a2","rib",10,.6,8)
            m:tube({{0,-.056,.12},{s*.029,-.058,.111},{s*.06,-.075,.097}}, {.008,.016,.007},"d3c2a7","rib",9,.6,8)
        end
        for j=0,5 do
            m:tube({{-.096,.065+j*.009,.047},{-.069,.073+j*.009,.092},{.019,.063+j*.01,.12},{.088,.055+j*.009,.076}},
            {.013,.016,.016,.019},j%2==0 and "8e8987" or "afaba5","rib",7,.68,8)
        end
        m:ball({0,.092,-.009},{.12,.087,.134},"a5a3a2","cloth",12,.66,8)
        if f>=554 and f<631 then return end
        local s=1-2*ease(f,1539,1549)
        m:tube({{-.093,.019,-.05},{-.085,.011,.072},{s*.043,-.012,.123},{.085,.015,.078},{.094,.017,-.05}},.006,"221828","rib",8,.55,8)
        m:ball({s*.043,-.012,.117},{.043,.034,.012},"161520","elm",12,.6,8)
    end)
end

local function mother(m,p,f)
    local late=f>=1699
    m:at(p.H,p.R.head,function()
        if late then
            if f>=1732 then
                local u=ease(f,1732,1747)
                m:at({.019*(1-u),-.009-.19*(1-u),.139+.046*(1-u)},rz(-13*(1-u)),function() o.glasses(m,true) end)
            end
        else
            m:at({0,-.029,.127},function() o.glasses(m,false) end)
        end
    end)
    m:at(p.S,p.C,function()
        if late then m:at({0,-.114,.19},rz(-7),function() o.glasses(m,false) end) end
        for _,s in ipairs{-1,1} do
            local target=p.C.T*(p.H+p.R.head*{s*.077,-.026,.1}-p.S)
            m:tube({target,{s*.127,.048,.141},{s*.126,-.051,.166},{s*.074,-.117,.195}},.0028,"9c1a41","rib",6,.4,8)
        end
    end)
    if late then return end
    local at=d.grip(p,"L")
    m:at(at+vec(-.078,-.08,.022),rz(3*sin(f*.54)),function()
        m:box({0,0,0},{.207,.143,.032},"201930","rib",3,8)
        m:hang("stitch",.18,.088,{0,0,.017},false,8)
        for j=1,9 do m:ball({-.106+.021*j,.066,0},{.012,.016,.017},"43324d","rib",7,.73,8) end
    end)
    for _,side in ipairs{"L","R"} do
        local s=side=="L" and 1 or -1
        m:at(at+vec(-.093,0,0),rz(s*(60+5*sin(f*.54))),function()
            m:tube({{0,-.189,0},{0,.092,0},{0,.117,0}},{.005,.005,.001},"e3ac63","elm",8,.65,8)
            m:ball({0,-.189,0},.01,"e85246","elm",8,.65,8)
        end)
    end
end

function g.details(k,m,p)
    local f=p.frame
    local u=g.raise(k,f)
    local s=(k=="H" or k=="W") and 1 or -1
    local side=s==1 and "L" or "R"
    local v=aim.pair(f)
    if v and v.draw then require("memory").scope(m,p,f) end
    if k=="P" then g.patch(m,p,f) end
    if k=="B" then mother(m,p,f) end
    if k=="H" then
        if not (v and v.draw) then
        local pt=d.grip(p,"R")
        local turn=ease(f,730,748)
        if v then turn=turn+.32*aim.recoil(v,f) end
        m:at(pt,rx(-98*turn)*rz(74*(1-turn)),function()
            m:tube({{-.055,0,0},{.076,0,0}},.025,"d8913d","elm",9,.6,8)
            m:tube({{0,0,0},{0,-.845,0}},.023,"362237","elm",9,.6,8)
            m:tube({{0,-.785,0},{0,-.869,0}},.031,"b8824c","metal",12,.7,8)
            m:tube({{0,-.87,0},{0,-.872,0}},.022,"110f1b","flat",12,.2,8)
            local a=ease(f,750,764)
            if a<1 then
                m:at({.205*a,-.87-.135*a,.3*a},rz(62*a),function()
                    m:tube({{0,.034,0},{0,-.041,0}},.04,"221f2a","rib",10,.7,8)
                end)
            end
        end)
        end
        m:at(p.H,p.R.head,function()
            for j=0,5 do
                m:tube({{-.101,.047+j*.008,.044},{-.069,.067+j*.008,.091},{.029,.052+j*.01,.116},{.09,.073+j*.009,.05}},
                    {.011,.015,.014,.009},j%2==1 and "c1b09b" or "dac5ac","rib",7,.7,8)
            end
            m:ball({0,.092,0},{.115,.079,.127},"dad0ba","rib",12,.7,8)
            for _,i in ipairs{1,-1} do
                m:ball({i*.084,.033,-.01},{.026,.063,.093},"cdc4ac","rib",9,.6,8)
                o.oval(m,i*.039,-.013,.115,.031,.026,.003,"1d1624")
            end
            m:tube({{-.01,-.01,.118},{.01,-.01,.118}},.003,"161329","metal",7,.6,8)
        end)
    end
    if (k=="B" or f<200) and (k~="P" or f<560) then
        local wave=k=="B" and 13*(pulse(f,399,4)-pulse(f,408,4)) or 0
        m:at(mix(p.P['wrist.'..side],d.grip(p,side),.83),p.C*rz(-s*(10+wave))*rx(62*(1-u)),function() o.paddle(m,({B=2,P=8,H=5,W=6})[k]) end)
    end
end
return g
