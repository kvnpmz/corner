local apt = {DOOR=-2.35, KNOT=vec(-.115,0,.525)}
apt.KNOB = vec(.362,1.04,apt.DOOR+.078)

local oak = {"bd794d","d6996c","cb8750","ba744a","cf865a"}
function apt.boards(m)
    m:box({0,-.047,0},{6,.07,5.5},"351f29","elm")
    for i=-12,11 do
        local c = oak[i%5+1]
        m:box({0,-.018,.105+.21*i},{5.8,.036,.205},c,"elm",1.3,60,{.17*i,.327*i})
    end
    m:at(apt.KNOT,ry(-8),function()
        for index,row in ipairs{{.135,.052,"713b27"},{.127,.048,"e39862"},{.102,.045,"693024"},{.093,.04,"b36842"},{.078,.034,"532821"},{.049,.019,"834132"},{.036,.015,"311826"}} do
            local j = index-1
            local w,h,c = table.unpack(row)
            m:ball({-.008+j*.003,.00045*(j+1),0},{w,.0004,h},c,"elm",16,.2,60)
        end
        for _,y in ipairs{-.021,.028} do
            m:tube({{-.29,.0008,y},{-.21,.0008,y},{-.11,.0008,y*1.63}},.0016,"8c4a37","elm",5)
        end
    end)
    m:box({0,-.009,-.816},{1.43,.019,1.632},"973741","cloth",3,60)
    for _,row in ipairs{{0,"ca8041"},{1,"f6c470"},{3,"df9659"}} do
        local i,c = table.unpack(row)
        m:box({0,.0017,-.018-.014*i},{1.41,.0008,.008},c,"cloth",2,60)
        for s=-1,1,2 do
            m:box({s*(.696-.014*i),.0017,-.82},{.008,.0008,1.61},c,"cloth",3,60)
        end
    end
    for i=-10,10 do
        m:box({.057*i,.0018,-.088},{.026,.0009,.026},"c17d51","cloth",3,60,nil,ry(45))
    end
end

function apt.panel(m, width)
    m:box({0,1.6,-.048},{width,3.2,.09},"c48d70","plaster",1.4,61)
    m:box({0,.51,.011},{width,1.02,.038},"344158","elm",2,61)
    for _,x in ipairs(arange(-width/2+.07,width/2,.295)) do
        m:box({x,.5,.04},{.035,1,.019},"554554","elm",2,61)
    end
    for _,row in ipairs{{.056,.107,"372335"},{.119,.015,"c88047"},{1.01,.058,"693b37"},{1.05,.014,"e0a360"}} do
        local y,h,c = table.unpack(row)
        m:box({0,y,.044},{width,h,.06},c,"elm",2,61)
    end
end

function apt.timber(m, w)
    w = w or .98
    m:box({0,1.127,-.026},{w,2.193,.052},"9e593c","elm",1.4,61)
    for _,row in ipairs{{.51,.71},{1.58,1.}} do
        local y,h = table.unpack(row)
        for _,row in ipairs{{.004,.18,0,.01,"613127"},{.009,.207,.029,.01,"c9814a"},{.016,.234,.056,.006,"693732"},{.018,.259,.079,.007,"94503b"}} do
            local z,dx,dy,t,c = table.unpack(row)
            m:box({0,y,z},{w-dx,h-dy,t},c,"elm",1.25,61)
        end
    end
    for x=-1,1,2 do
        m:box({x*(w*.5+.044),1.128,.014},{.081,2.256,.103},"4a2930","elm",2,61)
        m:box({x*(w*.5+.052),1.128,.065},{.018,2.256,.012},"b36f49","elm",2,61)
    end
    m:box({0,2.265,.014},{w+.169,.09,.102},"613532","elm",2,61)
end

function apt.brass(m)
    m:box({0,-.036,-.066},{.073,.178,.025},"cc8140","metal",2,62)
    m:tube({{0,0,-.065},{0,0,-.023}},{.029,.014},"9d582e","metal",12,.8,62)
    m:ball({0,0,.004},{.042,.042,.036},"f4b350","metal",16,.86,62)
    for _,j in ipairs{-.11,.038} do
        m:ball({0,j,-.051},.004,"6b3725","metal")
    end
    m:ball({0,-.068,-.052},.009,"201628")
    m:box({0,-.076,-.051},{.009,.027,.005},"241522")
end

function apt.hall(m, side)
    m:at({0,0,apt.DOOR},function()
        m:box({0,1.2,-.087},{2.5,2.45,.035},"251928")
        for x=-1,1,2 do
            m:at({.851*x,0,0},function() apt.panel(m,.58) end)
        end
        m:box({0,2.69,-.05},{2.5,.85,.12},"c88961","plaster",1.7,61)
        apt.timber(m)
        m:box({0,.016,-.008},{.98,.029,.005},"fff8b1","grain",1,63)
    end)
    m:at(apt.KNOB,apt.brass)
    for _,s in ipairs(side ~= false and {-1,1} or {-1}) do
        m:at({s*.822,0,-1.55},ry(-90*s),function()
            apt.panel(m,1.81)
            for _,x in ipairs{-.48,.57} do
                m:box({x,1.75,.024},{.141,.246,.065},"542c23","elm")
                m:tube({{x,1.68,.054},{x,1.63,.17},{x,1.8,.17}},.019,"ae743e","metal")
                m:tube({{x,1.76,.17},{x,1.96,.17}},{.119,.068},"c79061","cloth",10,.24,61)
                m:tube({{x,1.762,.17},{x,1.774,.17}},.121,"602521","elm",10)
            end
        end)
    end
    m:box({0,2.9,-1.5},{2.3,.13,2.2},"734535","plaster")
end

function apt.corridor(m)
    apt.boards(m)
    apt.hall(m)
end

function apt.close(m)
    apt.boards(m)
    apt.hall(m,false)
end

--- Leave room to see the curb above the windowsill.
function apt.windows(m)
    m:at({0,0,2.025},ry(180),function()
        for _,row in ipairs{{.438,5.7,.883},{2.75,5.7,.92}} do
            local h,width,height = table.unpack(row)
            m:box({0,h,0},{width,height,.123},"629488","plaster",1.65,61)
        end
        for s=-1,1,2 do
            m:box({s*1.944,1.6,0},{1.9,3.2,.135},"4e787a","plaster",1.5,61)
            m:box({s*.964,1.57,.055},{.102,1.38,.169},"8a523a","elm",2)
            m:box({s*.893,1.59,.059},{.048,1.366,.07},"d6ae80","elm",2)
            m:box({s*.687,2.12,.221},{.013,.514,.015},"633633","cloth")
        end
        m:box({0,.908,.201},{2.12,.088,.533},"cf9060","elm",1.62)
        m:box({0,.856,.424},{2.06,.024,.081},"582731","elm")
        m:box({-.70,1.583,.015},{.037,1.426,.043},"b37750","elm",2)
        for j=0,6 do
            m:box({0,2.325-.075*j,.153},{1.922,.046,.121},"be8e5b","elm",2,0,nil,rx(-27))
        end
        for s=-1,1,2 do
            for j=0,8 do
                local x = s*(.99+.062*j)
                m:tube({{x,0,.26},{x,1.43,.183},{x,2.48,.218}},{.083,.06,.077},j%2 ~= 0 and "842f44" or "ad493c","cloth",7)
            end
        end
    end)
    m:box({0,-.51,6.99},{40,.082,23},"665362","plaster",2)
    m:box({0,-.42,2.94},{19,.13,1.7},"95756f","plaster",1.4)
    m:at({0,-.46,11.72},ry(180),apt.facade)
    for s=-1,1,2 do
        m:at({s*7.5,-.46,9},ry(-90*s),apt.facade)
    end
    m:box({0,1.35,12},{35,6,.1},"835868","plaster",1.8)
end

local facadeColour = {"bb8070","b37d55","96869a"}
function apt.facade(m)
    for house=-2,2 do
        m:at({house*4.91,0,0},function()
            m:box({0,3.55,-.154},{4.895,7.1,.305},facadeColour[house%3+1],"plaster",1.2)
            for _,y in ipairs{.38,2.55,4.82,6.96} do
                m:box({0,y,.08},{4.91,.146,.217},"d9a378","plaster",2.3)
            end
            for i=0,2 do
                for j=0,2 do
                    local x,y = (i-1)*1.565,1.452+2.2*j
                    local on = (house*5+i+3*j)%5<3
                    m:box({x,y,.02},{1.076,1.756,.14},"f1bc8a","plaster")
                    m:box({x,y,.102},{.951,1.619,.028},on and "ffba71" or "1d2942","grain",2,on and -1 or 8)
                    for s=-1,1,2 do
                        m:box({x+.127*s,y,.125},{.033,1.611,.024},"6c3830","elm")
                        m:box({x+.579*s,y,.104},{.21,1.64,.07},"345758","elm",3)
                    end
                    m:box({x,y+.16,.13},{.977,.061,.068},"79433b","elm")
                    m:box({x,y-.74,.203},{1.21,.133,.381},"c27f58","plaster")
                    if j ~= 0 or i==2 then
                        for u=0,5 do
                            m:ball({x+(u-2.5)*.161,y-.624+.041*sin(u*5),.248},{.147,.124,.105},"36513e","grain",8)
                            m:ball({x+(u-2.5)*.161,y-.57,.344},.047,"d93542","grain",7)
                        end
                    end
                end
            end
        end)
    end
end

function apt.prints(m)
    for _,row in ipairs{{-1.15,1.754},{.75,1.67},{1.44,1.88}} do
        local x,y = table.unpack(row)
        m:box({x,y,.004},{.591,.507,.043},"4e2a29","elm",2)
        m:box({x,y,.031},{.548,.468,.018},"e8b36b","elm",2)
        m:box({x,y,.047},{.513,.422,.018},"fbdeb3","grain",2)
        m:box({x,y,.063},{.445,.355,.015},"245164","plaster")
        m:ball({x+.063,y+.047,.075},{.094,.094,.003},"e7a655","grain",14)
        for i=0,6 do
            local h = .083+.07*cos(2*i)
            m:box({x+(i-3)*.063,y-.177+h*.5,.077},{.063,h,.008},"392840","elm",3)
        end
    end
end

function apt.walls(m)
    for s=-1,1,2 do
        m:at({s*2.22,0,0},ry(-90*s),function()
            apt.panel(m,5.32)
            apt.prints(m)
        end)
    end
    m:box({0,2.945,0},{5,.1,5.72},"895755","plaster")
end

function apt.background(m)
    apt.boards(m)
    apt.walls(m)
    apt.hall(m)
    for s=-1,1,2 do
        m:at({s*1.55,0,-.671},function()
            apt.panel(m,1.46)
            apt.prints(m)
        end)
    end
end

function apt.bay(m)
    apt.boards(m)
    apt.walls(m)
    apt.windows(m)
end

function apt.entry(m)
    apt.boards(m)
    apt.walls(m)
    m:at({0,0,-2.04},function()
        apt.panel(m,4.5)
        apt.prints(m)
    end)
    for s=-1,1,2 do
        m:at({s*1.45,0,-1.034},function() apt.panel(m,1.72) end)
        m:box({s*.579,1.168,-1.008},{.066,2.35,.132},"ce985b","elm")
    end
end

function apt.swing(m, f)
    m:at({.557,0,-1.034},ry(23+21*ease(f,-3,16)+43*ease(f,16,28)),function()
        m:at({-.553,0,0},function()
            m:box({0,1.158,0},{1.103,2.29,.053},"70372b","elm",1.42)
            m:box({0,.131,-.031},{1.079,.205,.009},"da9949","metal",2,65)
            for _,x in ipairs(linspace(-.49,.49,6)) do
                for _,y in ipairs{.049,.212} do
                    m:ball({x,y,-.037},{.006,.006,.002},"ffce6d","metal",8,.77,62)
                end
            end
            for _,h in ipairs{.54,1.641} do
                m:box({0,h,.031},{.939,.82,.048},"bc7549","elm")
                m:box({0,h,.057},{.85,.75,.018},"8c4734","elm")
            end
            m:at({-.451,0.986,.093},apt.brass)
        end)
    end)
end

function apt.carton(m)
    m:box({0,.062,0},{.266,.124,.161},"1ba1b9","grain",3)
    for _,h in ipairs{.019,.119} do
        m:box({0,h,0},{.27,.007,.165},"f5c561","grain",4,64)
    end
    for j=-2,2 do
        for i=0,4 do
            m:at({j*.052,.064,.082},rz(72*i),function() m:ball({0,.012,0},{.006,.011,.001},"fff3db","grain",6,.75,64) end)
        end
        m:ball({j*.052,.064,.084},{.005,.005,.002},"eaa12b","grain",6)
    end
    m:ball({0,.124,0},{.085,.005,.033},"0e3845","grain",14)
    for i=-1,1 do
        m:at({.031*i,.128,0},rz(-26*i),function()
            for j=0,7 do
                local function v(k, t)
                    return {(k-4)*(.007+.006*t),(.155+.013*cos(4*k)+.021*sin(3*i))*t,.018*sin(2*k)+.012*i}
                end
                m:quad({v(j,0),v(j+1,0),v(j+1,1),v(j,1)},j%2 ~= 0 and "fffdf6" or "efddcb","grain",{.24,.42},nil,64)
            end
        end)
    end
end

function apt.furniture(m, n, cloth, edge)
    for i=0,n-1 do
        local x = (i-(n-1)*.5)*.653
        m:box({x,.276,0},{.661,.34,.765},edge,"cloth",3)
        m:box({x,.46,.073},{.649,.141,.697},cloth,"cloth",2)
        m:at({x,.78,-.285},rx(-13),function()
            m:box({0,0,0},{.664,.801,.183},edge,"cloth",3)
            m:box({0,.006,.078},{.645,.754,.143},cloth,"cloth",2.7)
            m:ball({0,.017,.119},{.347,.386,.076},cloth,"cloth",14)
            m:tube({{-.312,.376,.102},{.312,.376,.102}},.009,"ce925c","cloth",7)
            for _,u in ipairs{-.154,.154} do
                m:ball({u,.083,.188},{.017,.017,.013},edge,"elm",9)
            end
        end)
    end
    for s=-1,1,2 do
        local x = s*(.326*n+.082)
        m:box({x,.373,0},{.176,.496,.77},cloth,"cloth",3)
        m:tube({{x,.644,-.36},{x,.644,.328}},.114,edge,"cloth",12)
        m:box({x,.115,.245},{.118,.23,.131},"482627","elm")
    end
    m:box({0,.246,.407},{.65*n,.358,.078},cloth,"cloth",3)
    if n==1 then
        m:at({-.363,.757,.127},apt.carton)
        m:tube({{.51,.456,.125},{.533,.456,.125},{.533,.363,.016}},.013,"a36a45","metal")
    end
end

function apt.sofa(m)
    apt.boards(m)
    m:at({0,0,-.931},function()
        apt.panel(m,5.8)
        apt.prints(m)
    end)
    m:at({.37,0,-.232},ry(-15),function() apt.furniture(m,1,"b65740","7b3342") end)
    m:at({-1.231,0,-.25},ry(6),function() apt.furniture(m,2,"508278","265353") end)
    m:at({.761,0,1.169},ry(-148),function()
        m:box({0,.33,0},{1.08,.659,.454},"734027","elm")
        m:box({0,1.074,0},{1.142,.765,.131},"211d2e","metal")
        m:box({0,1.077,.068},{1.07,.67,.006},"172235","metal")
        m:ball({.458,.718,.071},.008,"db462e","grain",10,.75,-1)
    end)
end

function apt.ironing(m)
    apt.background(m)
    m:at({1.421,0,.115},ry(-56),function() apt.furniture(m,2,"508278","265353") end)
    m:at({.642,0,.048},ry(-9),function()
        m:box({0,.752,0},{.742,.03,.322},"cedae0","metal")
        m:box({0,.77,0},{.753,.024,.326},"50b1b0","cloth",4)
        m:ball({-.365,.77,0},{.182,.013,.165},"56bcb4","cloth",14)
        for j=-3,3 do
            for i=-1,1 do
                m:ball({.105*j,.783,.102*i},{.014,.001,.014},"f5c27a","grain",7)
            end
        end
        for s=-1,1,2 do
            m:tube({{.31*s,0,0},{-.305*s,.751,0}},.016,"ddbd84","metal")
            m:tube({{.31*s,.018,-.175},{.31*s,.018,.175}},.022,"3e384a","metal")
        end
        m:box({.244,.792,0},{.127,.021,.216},"bfb2a0","metal")
        m:box({.244,.83,0},{.108,.07,.175},"e4d4c2","metal")
        m:tube({{.24,.835,-.084},{.24,.916,-.073},{.24,.923,.048},{.24,.837,.079}},.023,"8a3440","metal")
    end)
end

function apt.street(m)
    m:box({0,-.054,0},{14,.106,31},"635269","plaster",2)
    m:at({0,0,-5.55},apt.facade)
    for s=-1,1,2 do
        m:at({s*5.18,0,4},ry(-90*s),apt.facade)
        m:box({s*4.08,.035,4},{2.09,.105,25},"b67e70","plaster",1.5)
        for j=-3,8 do
            m:box({s*3.11,.045,1.6*j},{.24,.137,1.577},"c29887","plaster")
        end
    end
    for _,z in ipairs{-2,4,9} do
        m:tube({{-3.4,0,z},{-3.4,3.163,z}},{.087,.05},"383249","metal")
        m:ball({-3.4,3.19,z},{.206,.28,.206},"ffeeb7","grain",10,.7,-1)
    end
end

function apt.sill(m)
    apt.background(m)
    m:box({0,.908,1.825},{2.12,.088,.533},"cf9060","elm",1.62)
end

return apt
