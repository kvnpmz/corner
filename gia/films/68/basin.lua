local lake={}

--- Cut three successive ridges against the light, with firs only on the near spit.
function lake.basin(m)
    local random=rng(618)
    m:lathe({0,0,0},{{-4,66},{16,66},{43,48},{58,0}},"ffffff","grain",48,.3,61,{45,16})
    for layer,r in ipairs{54,40,28} do
        local last,foot
        local tint=({"92829b","606788","334b67"})[layer]
        for i=-154,154 do
            local a=i*.0102
            local ridge=.05+.065*layer+math.abs(sin(a*4.6+layer*.98))*.35+.19*cos(a*8.9+layer)+.125*math.abs(sin(22*a))
            local h=.63+r*(.025+(.245-.064*layer)*ridge+random:uniform(-.009,.009))
            local top=vec(r*sin(a),h,-r*cos(a))
            local ground=vec(r*sin(a),-.8,-r*cos(a))
            if last then
                m:quad({foot,ground,top,last},tint,"grain",{.55,3.2},{0,0},61+layer)
                if layer==1 and top.y>6.17 then
                    local low=mix(top,ground,random:uniform(.08,.21))
                    m:quad({low,low+{.22,-.15,.01},top+{0,0,.018},last+{0,0,.018}},"f8c8ae","grain",nil,{0,0},62)
                end
            end
            last,foot=top,ground
            if layer==3 then
                for j=1,4 do
                    local x=random:uniform(-.13,.13)
                    local y=h-random:uniform(.03,.23)
                    local size=random:uniform(.19,.54)
                    m:lathe({(r-.5)*sin(a)+x,y,-(r-.5)*cos(a)},{{0,.18*size},{size*.5,size*.12},{size*.43,size*.154},{size,0}},"2f445d","cloth",4,.25,64)
                end
            end
        end
    end
end

--- Varnished lapstrake hull with a brass rubbing strip, rowlocks and an old painted number.
function lake.dinghy(m)
    for _,side in ipairs{-1,1} do
        local function edge(x)
            local k=(x/1.38)^2
            return vec(x,.585+.095*k*k,side*(.620-.148*k-.402*k*k))
        end
        local function strake(x,j)
            local a=edge(x)
            return vec(a.x,0,a.z)+vec(0,a.y+(j-4)*.115,-side*(4-j)^2*.012)
        end
        local trim,bead,rail={},{},{}
        for i=-15,15 do
            local x=i*1.38/15
            local b=edge(x)
            rail[#rail+1]=b
            bead[#bead+1]=b+{0,-.119,side*.004}
            trim[#trim+1]=b+{0,-.05,side*.006}
            if i>-15 then
                local a=x-1.38/15
                for j=1,4 do
                    m:quad({strake(a,j-1),strake(x,j-1),strake(x,j),strake(a,j)},({"5c2c2b","8f3121","bc3721","d04227"})[j],"elm",{.18,.42},{i*.18,j*.3},67)
                    if i%3==0 then m:ball(strake(x,j)+{0,-.022,side*.002},.007,"563227","metal",6) end
                end
            end
        end
        m:tube(rail,.031,"6d3021","elm",8)
        m:tube(trim,.009,"ffc77b","grain",6)
        m:tube(bead,.011,"471b1c","elm",6)
        for _,x in ipairs{-.89,.89} do
            local b=edge(x)
            m:box(b,{.103,.072,.079},"ad713b","metal")
            m:tube({b,b+{0,.087,0}},.014,"553734","metal")
            m:tube({b+{-.046,.135,0},b+{-.049,.091,0},b+{0,.068,0},b+{.049,.091,0},b+{.046,.135,0}},.012,"c88b45","metal")
        end
        m:box({side*1.38,.47,0},{.054,.42,.156},"993725","elm")
        m:box({side*1.38,.678,0},{.073,.051,.168},"6d3021","elm")
    end
    m:box({0,.432,-.146},{1.90,.049,.35},"895434","elm")
    m:box({0,.15,0},{2.01,.08,.76},"57362a","elm")
    m:quad({{-.214,.476,.635},{.214,.476,.635},{.214,.548,.635},{-.214,.548,.635}},"ffffff","hullid",{1,1},{0,0},65)
end

function lake.surface(m,h)
    m:quad({{-64,h,64},{64,h,64},{64,h,-64},{-64,h,-64}},"ffffff","grain",{172,510},{0,0},60)
end
return lake
