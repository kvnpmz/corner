local d=require("house.drawing")
local o={}
local cream,gold,ink="fff1c6","dfa756","171733"

function o.maps()
    local function placard(w,h,base,edge,rows)
        local p=d.page(w,h,edge)
        p:rectangle({6,6,w-6,h-6},base)
        for _,r in ipairs(rows) do if r[1]~="•" then p:fit(r[1],{r[2],r[3],r[4],r[5]},r[6]) end end
        return p:grain(4)
    end
    local t={
        sale=placard(1280,425,"232443",gold,{
          {"RETIRED AGENTS",25,17,1255,130,cream},{"CHARITY AUCTION",22,139,1258,290,"ffcf77"},
          {"ALL SIDES WELCOME",60,317,1220,394,cream}}),
        lot=placard(512,312,cream,"b06836",{{"LOT 12",20,14,492,149,"991632"},{"SPECIAL AGENT",19,164,493,211,ink},{"MARV",15,222,497,298,ink}}),
        bottle=placard(440,200,"fffce8","106c72",{{"LOTION",14,23,426,177,"074e5b"}}),
        armour=placard(824,200,"1c263d","637391",{{"BULLETPROOF",15,16,809,181,cream}}),
        stitch=placard(450,220,"262032","5d4658",{{"NO PLANS",28,16,422,101,cream},{"TODAY",27,115,423,199,cream}})
    }
    for _,n in ipairs{"85","212","213","sold"} do
        t["bid"..n]=placard(512,352,"122935",gold,{{"HIGH BID",20,15,492,88,"e9ae5f"},
        {n=="sold" and "$212" or "$"..n,22,104,490,n=="sold" and 228 or 320,cream},
        {n=="sold" and "AND A CAR" or "•",24,250,488,331,n=="sold" and "ffb6d4" or "122935"}})
    end
    for n=1,13 do
        local p=d.page(210,210,"fff0c9")
        p:fit(tostring(n),{26,24,184,186},n==2 and "a52039" or ink)
        t["number"..n]=p:grain(4)
    end
    return t
end

function o.oval(m,x,y,z,w,h,r,c,tilt)
    local pts={}
    for j=0,24 do
        local a=j*pi/12
        pts[j+1]={x+w*cos(a),y+h*sin(a),z+(tilt or 0)*cos(a)}
    end
    m:tube(pts,r,c,"metal",6,.7,8)
end

function o.glasses(m,big)
    local frame=big and "281b38" or "ff2239"
    local w,h=big and .048 or .028,big and .045 or .015
    local u=w+.007
    for _,s in ipairs{-1,1} do
        o.oval(m,s*u,0,0,w,h,big and .008 or .004,frame,-s*.007)
        m:tube({{s*(u+w),0,-.006},{s*.099,.008,-.089},{s*.089,-.014,-.14}},.004,frame,"elm",6,.6,8)
        if big then
            m:tube({{s*u-.036,.012,.005},{s*u-.029,.024,.005},{s*u-.017,.032,.004}},.0036,"c6f8ff","flat",6,.5,-1)
        end
    end
    m:tube({{-.011,0,.006},{0,.006,.011},{.011,0,.006}},big and .006 or .0035,frame,"metal",7,.55,8)
end

function o.paddle(m,n)
    m:part("paddle"..n,function()
        m:tube({{0,-.082,0},{0,.22,0}},.015,"ac5c2b","elm",9,.6,8)
        m:tube({{0,-.083,0},{0,-.067,0}},.018,gold,"metal",9,.7,8)
        m:tube({{0,.197,-.013},{0,.197,.012}},.112,n==2 and "ce203c" or "633027","elm",22,.2,8)
        for _,s in ipairs{-1,1} do
            m:at({0,.197,.013*s},ry(s==1 and 0 or 180),function()
                m:tube({0*vec(1),{0,0,.003}},.1,"fff0c9","grain",24,.1,-1)
                m:hang("number"..n,.139,.139,{0,0,.004},false,-1)
            end)
        end
    end)
end

function o.bottle(m)
    m:part("lotion",function()
        m:lathe({0,0,0},{{-.066,0},{-.065,.046},{-.057,.056},{.119,.056},{.136,.048},{.149,.03},{.15,0}},"fbfff5","grain",16,.74,8)
        for _,y in ipairs{-.048,.047,.111} do
            m:tube({{0,y,0},{0,y+.006,0}},.057,"076769","rib",16,.6,8)
        end
        m:lathe({0,.147,0},{{0,.032},{.018,.032},{.019,.03},{.021,.033},{.03,.032},{.031,0}},"09858a","rib",14,.8,8)
        m:box({0,.17,.032},{.03,.007,.006},"63c5b9","elm",1,8)
        m:hang("bottle",.102,.051,{0,.082,.057},false,8)
    end)
end

function o.lot(m,p)
    m:at(p.S,p.C,function()
        for _,s in ipairs{-1,1} do
            m:tube({{s*.08,.066,.012},{s*.15,.021,.116},{s*.16,-.08,.145},{s*.148,-.208,.154},{s*.077,-.256,.186}},.0035,gold,"rib",6,.6,8)
        end
        m:at({0,-.309,.181},rx(-5)*rz(-4+1.6*sin(p.frame*.104)),function()
            m:box({0,0,0},{.211,.131,.008},"bb8751","grain",1,8)
            m:hang("lot",.21,.13,{0,0,.005},false,8)
        end)
    end)
end

function o.dots(m,p,count,off)
    m:at(p.S,p.C,function()
        for i,x in ipairs{-.119,-.082,-.029,.003,.038,.078,.116,-.078,-.04,0,.04,.077} do
            local v=ease(count,i-1,i)
            if v>0 then
                local u=x+(1-v)*-.041+off*(x*2.8)
                local y=(i<=7 and -.13 or -.183)+off*.54+.001*sin(p.frame*.23+i)
                local z=.19-x*x*1.6
                m:ball({u,y,z},{.0085*v,.0085*v,.005},"ff0714","flat",10,.75,-1)
                m:ball({u,y,z+.0045},.0035*v,"ff9b7b","flat",8,.75,-1)
            end
        end
    end)
end

function o.keys(m,angle)
    m:at({0,0,0},rz(angle),function()
        o.oval(m,0,0,0,.04,.04,.006,"f5c56a")
        for _,s in ipairs{-1,1} do
            m:at({s*.019,-.035,.004*s},rz(25*s),function()
                local c=s==1 and "fad068" or "abb9c7"
                o.oval(m,0,-.013,0,.017,.017,.007,c)
                m:box({0,-.069,0},{.017,.078,.01},c,"metal",1,8)
                for i=1,3 do m:box({.011,-.062-.013*i,0},{.008+.003*(i%2),.007,.01},c,"metal",1,8) end
            end)
        end
        m:at({.037,.008,-.01},rz(27),function()
            m:box({.003,-.059,0},{.076,.119,.025},"1b1c2e","elm",1,8)
            m:box({.003,-.058,.014},{.057,.07,.005},"d62846","elm",1,8)
            m:box({.003,-.063,.018},{.043,.013,.004},"fff1c6","flat",1,8)
            m:box({.003,-.052,.018},{.022,.013,.004},"fff1c6","flat",1,8)
        end)
    end)
end

function o.vest(m)
    m:part("kevlar",function()
        for _,s in ipairs{-1,1} do
            m:tube({{.095*s,0,.075},{.118*s,0,.235},{.109*s,0,.25},{.08*s,0,.22},{.058*s,0,.109}},.035,"293850","rib",8,.4,8)
            m:tube({{s*.19,0,.009},{s*.212,0,.164},{s*.15,0,.229}},{.033,.026,.031},"1c2940","cloth",8,.5,8)
            m:box({.127*s,.031,.232},{.068,.014,.038},"58647c","elm",1,8)
        end
        m:box({0,0,-.098},{.451,.075,.283},"19263e","cloth",2,8)
        m:box({0,.008,.058},{.241,.068,.2},"243757","cloth",3,8)
        m:box({0,.045,-.055},{.309,.028,.276},"30405b","rib",2,8)
        for i=1,3 do m:box({0,.06,-.063-.035*i},{.39,.013,.028},"19233a","cloth",3,8) end
        m:at({0,.061,.008},rx(-90),function() m:hang("armour",.29,.071,{0,0,0},false,8) end)
    end)
end

return o
