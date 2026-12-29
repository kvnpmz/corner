local p={}
local tau=math.pi*2

function p.hat(m)
    m:part("fedora",function(m)
        m:lathe({0,0,0},{{-.009,.084,.11},{-.006,.154,.181},{.001,.158,.186},{.004,.108,.13},{.069,.101,.124},{.082,.09,.108},{.101,.069,.09},{.094,.045,.061},{.09,0}},"211c2a","cloth",20,.32)
        m:lathe({0,0,0},{{.017,.109,.132},{.044,.106,.13}},"713536","cloth",20,.35)
        m:lathe({0,0,0},{{.042,.1062,.1302},{.044,.1062,.1302}},"d99955","cloth",20,.35)
        m:box({-.108,.031,-.012},{.006,.023,.04},"8e5046","cloth")
        m:ball({-.112,.031,-.012},.006,"c59540")
    end)
end

local function glasses(m,shade)
    for _,k in ipairs{-1,1} do
        local oval={}
        for i=0,12 do
            local u=i*tau/12
            oval[#oval+1]={k*.039+.031*cos(u),.019*sin(u),.104-k*.009*cos(u)}
        end
        m:tube(oval,.0026,shade and "241e2b" or "c18c43","grain",5)
        if shade then
            m:at({k*.039,0,.103},ry(14*k),function(m)
                m:ball({0,0,0},{.032,.0185,.004},"1d1b2b","grain",14)
                m:tube({{-.016,.01,.003},{-.005,.014,.003}},.0012,"7f8585","grain",4)
            end)
        end
        m:tube({{k*.07,.005,.095},{k*.084,.008,.045},{k*.089,.013,-.015}},.0028,shade and "261f2b" or "c18c43","grain",5)
    end
    m:tube({{-.009,.002,.113},{0,.005,.113},{.009,.002,.113}},.0027,shade and "261f2b" or "c18c43")
end

local function moustache(m,side,grey)
    local tint=grey and "d6c4aa" or "34222a"
    local dark=grey and "817267" or "211923"
    if grey then
        m:tube({{side*.008,-.058,.111},{side*.021,-.059,.107},{side*.034,-.064,.101},{side*.047,-.074,.091},{side*.048,-.085,.083}},{.008,.012,.01,.008,.002},tint,"grain",8,.33)
        for i=0,2 do
            m:tube({{side*.006,-.055-i*.004,.119},{side*.022,-.056-i*.004,.117},{side*.036,-.062-i*.004,.108},{side*.046,-.072-i*.003,.099}},.0013,i==0 and "fff3db" or dark,"grain",5)
        end
        m:tube({{side*.009,.013,.108},{side*.025,.021,.106},{side*.043,.023,.098},{side*.058,.018,.087}},{.003,.009,.009,.003},dark,"grain",7)
        m:tube({{side*.012,.015,.111},{side*.028,.022,.113},{side*.046,.024,.105},{side*.06,.02,.088}},{.001,.003,.003,.001},tint,"grain",7)
        m:tube({{side*.076,.041,.056},{side*.08,-.003,.042},{side*.077,-.044,.032},{side*.068,-.062,.039}},{.014,.013,.011,.004},dark,"grain",7)
    else
        m:tube({{side*.005,-.058,.11},{side*.022,-.059,.108},{side*.035,-.061,.096},{side*.041,-.058,.088}},{.0025,.004,.003,.001},tint,"grain",6)
    end
end

local function pomade(m)
    m:part("silverHair",function(m)
        m:ball({0,.016,-.074},{.098,.09,.062},"8c8075","grain",20,.32)
        m:ball({-.002,.104,.058},{.103,.057,.067},"ae9a87","grain",16,.43)
        for i=0,5 do
            local x=i*.009
            m:tube({{-.081,.067+x*.22,.1-x*.48},{-.039,.057+x*.53,.112+x*.17},{.008,.053+x*.87,.122-x*.02},{.056,.065+x,.10-x*.08},{.09,.085+x*.42,.064}},{.009,.009,.011,.012,.007},i%2==1 and "c4b29d" or "ab9a86","grain",7,.52)
        end
        m:lathe({0,0,0},{{.027,.098,.084,0,-.016},{.062,.113,.107,0,-.015},{.098,.112,.128,-.005,-.016},{.128,.092,.113,-.008,-.016},{.153,.059,.078,-.013,-.015},{.166,0,0,-.01,-.01}},"998d80","grain",16,.36)
        for i=0,8 do
            local x=(i-4)*.022
            local crest=.021*math.cos((i-4)*.33)
            local stripe={"938879","b5aa93","bfb29f","c7bcac","a69a87"}
            m:tube({{x,.062+crest*.24,.090+crest*.55},{x-.007,.091+crest*.7,.092+crest*.52},{x-.018,.116+crest,.052},{x-.025,.123+crest*1.15,-.02},{x,.098+crest,-.083},{x*.9,.064,-.101}},{.009,.017,.016,.017,.014,.009},stripe[i%5+1],"grain",7,.45)
        end
        for _,k in ipairs{-1,1} do
            for j=0,5 do
                local level=.033-j*.009
                local t=.0013*j
                local streak={"88796f","96877a","af9f90","a19285","74665e","897c70"}
                m:tube({{k*(.09-t),level+.019,.027},{k*(.095-t),level+.014,-.018},{k*(.092-t),level-.002,-.061},{k*(.073-t),level-.021,-.098},{k*.033,level-.029,-.125+t},{0,level-.033,-.13+t}},{.004,.011,.012,.011,.011,.009},streak[j+1],"grain",7,.36)
            end
            for j=0,3 do
                local y=-.002-j*.011
                local x=.091-.003*j
                local t=.115-.0037*j
                m:tube({{k*x,y+.006,-.038},{k*x,y-.007,-.056},{k*.064,y-.016,-.089},{k*.045,y-.026,-t},{0,y-.026,-t-.007}},{.005,.016,.017,.016,.013},j%2==0 and "807469" or "928273","grain",7,.38)
            end
            m:tube({{k*.083,-.021,-.049},{k*.085,-.047,-.053},{k*.0905,-.065,-.069},{k*.069,-.068,-.104}},{.005,.012,.013,.005},"907f72","grain",8,.45)
            m:tube({{k*.091,.035,.052},{k*.091,.029,.032},{k*.096,.034,-.001},{k*.091,.028,-.047}},{.008,.015,.016,.01},"9b8d7d","grain",7,.36)
            m:tube({{k*.093,.051,.075},{k*.092,.021,.059},{k*.092,.019,.024},{k*.093,.015,-.029}},{.008,.013,.011,.01},"aa9a8c","grain",6,.36)
            m:tube({{k*.079,.013,.047},{k*.09,.062,.065},{k*.094,.082,.007},{k*.085,.08,-.061},{k*.074,.052,-.096}},{.009,.018,.025,.021,.008},"ae9c8d","grain",7)
            m:tube({{k*.087,.018,.052},{k*.092,.05,.057},{k*.103,.063,.014},{k*.103,.066,-.057},{k*.082,.044,-.096}},{.005,.012,.009,.01,.004},"d5bfab","grain",7)
        end
    end)
end

local function rose(m)
    m:part("carnation",function(m)
        m:tube({{0,-.046,0},{0,0,0}},.002,"1f633f")
        m:at({-.012,-.02,.003},rz(38),function(m)
            m:ball({0,0,0},{.009,.018,.005},"54804a","grain",6)
        end)
        for i=0,11 do
            local a=tau*i/12
            m:ball({.016*cos(a),.016*sin(a),.003+i*.0003},{.012,.011,.012},i%2==1 and "d52221" or "ba1919","grain",7)
        end
        m:ball({0,0,.014},{.015,.015,.01},"fc5030","grain",7)
        m:ball({0,0,.022},{.008,.008,.006},"9d251c","grain",7)
    end)
end

local skin={B="ca8052",G="875030",M="b3774f"}
function p.wrists(key,m,pose)
    if not skin[key] then return end
    for _,side in ipairs{"L","R"} do
        local joint=pose.P["wrist."..side]
        local arm=norm(joint-pose.P["lowerarm01."..side])
        local hand=norm(pose.P["finger3-1."..side]-joint)
        local radius={.028,.026,.024,.02,.012}
        if key=="M" and side=="L" then radius={.03,.029,.029,.03,.019} end
        if key=="M" and side=="R" then radius={.029,.028,.027,.023,.014} end
        if key=="B" and side=="L" then radius={.032,.032,.028,.021,.012} end
        local base=joint+arm*.004+hand*.028
        if key=="G" and side=="R" and not pose.rideFrame then
            local thumb=pose.P["finger1-1.R"]
            m:ball(mix(joint,thumb,.72),{.022,.022,.022},skin[key],"grain",12,.72,5,{.32,.45})
            radius={.029,.028,.028,.03,.017}
        end
        if key=="G" and (side=="L" or pose.rideFrame) then radius={.031,.03,.027,.021,.012} end
        m:tube({joint-arm*.029,joint-arm*.004,joint+arm*.009+hand*.012,base,joint+hand*.051},radius,skin[key],"grain",12,.72,5,{.32,.45})
    end
end

function p.hem(m,pose)
    local hip=pose.P.root
    local side=pose.P["upperleg01.L"]-pose.P["upperleg01.R"]
    local yaw=ry(deg(math.atan(-side[3],side[1])))
    local seated=1-ease(hip[2],.56,.96)
    local face=yaw*rx(-3.2)
    local width,depth=.204,.162
    m:at(hip+yaw*vec(0,.031+.096*seated,.058-.034*seated),face,function(m)
        m:lathe({0,0,0},{{-.006,width*.944,depth*.92},{-.004,width*.986,depth*.986},{0,width,depth},{.035,width*.998,depth*.99},{.039,width*.937,depth*.923},{.048,width*.838,depth*.798}},"959da1","cloth",32,.92,0,{.29,.021},nil,nil,0,.972)
    end)
end

function p.details(key,m,pose)
    if key=="G" then p.hem(m,pose) end
    if key=="G" or key=="M" then return end
    m:at(pose.H,pose.R.head,function(m)
        if key=="B" then
            pomade(m)
            for _,k in ipairs{-1,1} do moustache(m,k,true) end
        elseif key=="H" then
            for _,k in ipairs{-1,1} do moustache(m,k,false) end
        elseif key=="S" then
            glasses(m,false)
        elseif key=="D" then
            glasses(m,true)
            m:at({0,.067,0},rz(-6)*rx(5),p.hat)
        end
    end)
    if key=="B" then
        m:at(pose.S+pose.C*{.129,-.053,.125},pose.C,rose)
    end
end

return p
