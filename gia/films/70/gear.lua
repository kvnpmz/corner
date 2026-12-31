local d=require("house.drawing")
local g={}
local edge,paper,black,steel="995336","f2c47b","282735","928290"

function g.maps(t)
    t.label=d.sign("GUS",384,148,"ffdf9b","49242b","ab5d32",true):grain(4)
    t.cup=d.sign("GIA",256,126,"153043","fdb451","b68138"):grain(3)
    local p=d.page(512,512,"0f5362")
    for _,u in ipairs{0,128,256,384} do
        p:rectangle({u,0,u+28,511},"197384")
        p:rectangle({0,u,511,u+28},"338588")
        p:rectangle({u+48,0,u+51,511},"dfa544")
        p:rectangle({0,u+48,511,u+51},"fbc45d")
        for _,v in ipairs{0,128,256,384} do p:rectangle({u,v,u+28,v+28},"61a6a2") end
        for _,i in ipairs{72,84,96} do
            p:rectangle({u+i,0,u+i+4,511},"11384c")
            p:rectangle({0,u+i,511,u+i+4},"173144")
        end
    end
    t.tartan=p:grain(6)
end

--- His half of the car in one carton.
local function box(m)
    m:box({0,.008,0},{.457,.018,.292},edge,"grain")
    for _,s in ipairs{-1,1} do
        m:box({0,.092,s*.139},{.453,.182,.012},"b47441","grain")
        m:box({s*.219,.091,0},{.015,.18,.284},"c08143","grain")
        m:box({s*.219,.181,0},{.015,.005,.285},paper,"grain")
        m:box({0,.184,s*.139},{.456,.006,.014},paper,"grain")
        m:box({s*.173,.091,.146},{.032,.182,.003},"df9b4d","grain")
        m:box({s*.229,.127,0},{.005,.024,.089},"58312b","grain")
        m:box({s*.229,.14,0},{.005,.003,.089},paper,"grain")
    end
    m:at({-.013,.095,.151},rz(4),function(m) m:hang("label",.222,.09,O) end)
    m:at({.09,.075,-.052},rz(-10),function(m)
        m:lathe(O,{{0,.054,.054},{.186,.054,.054},{.196,.041,.041},{.216,.04,.04},{.225,0,0}},"bb4331","grain",12)
        m:tube({{0,.212,0},{0,.274,0}},.044,steel,"metal",12)
        m:tube({{0,.207,0},{0,.215,0}},.047,black)
        for i=0,2 do m:tube({{0,.025*i+.116,0},{0,.025*i+.122,0}},.055,paper) end
    end)
    m:at({-.085,.186,.05},ry(-11)*rx(-22),function(m)
        for _,s in ipairs{-1,1} do
            m:lathe({s*.049,0,0},{{-.1,.033,.033},{.027,.04,.04},{.051,.048,.048},{.079,.048,.048},{.082,0,0}},black,"grain",10)
            m:tube({{s*.049,.068,0},{s*.049,.075,0}},.049,steel)
            m:tube({{s*.049,.08,0},{s*.049,.084,0}},.041,"2c5771")
            m:tube({{s*.049,.084,.019},{s*.049,.085,.02}},.012,"7fb0ba")
        end
        m:box({0,.017,0},{.09,.048,.05},"373548","metal")
    end)
    for i=1,4 do
        m:at({-.094,.189,-.035-i*.016},rz(12-i),function(m)
            m:box(O,{.183,.16,.013},i%2==0 and "efbb5e" or "e6984b","grain")
            m:box({-.056,.084,0},{.06,.014,.013},paper)
            m:box({0,0,.007},{.162,.131,.004},"ffdfaa")
        end)
    end
    m:at({.074,.148,.061},ry(4),function(m)
        m:tube({{0,0,0},{0,.116,0}},.052,"133049","grain",12)
        m:tube({{0,.11,0},{0,.118,0}},.053,"e2b973","grain",12)
        m:tube({{0,.118,0},{0,.12,0}},.047,"3e241d","grain",12)
        m:tube({{.043,.092,0},{.077,.084,0},{.076,.046,0},{.042,.041,0}},.009,"20354e")
        m:hang("cup",.066,.033,{0,.076,.054})
    end)
end

--- Blanket with two turned edges, a second fold over the bolsters and wool fringe.
local function wool(m)
    local path={{-.302,.423},{-.26,.417},{-.145,.419},{-.01,.402},{.088,.39},{.156,.394},{.186,.37},{.215,.316},{.218,.242}}
    local function at(i,j)
        local w=path[i]
        local x=j*.030
        local hem=.012*cos(.81*j+.61*i)+.009*sin(i+1.45*j)
        return vec(x, w[2]+hem+.018*ease(math.abs(j),5,9),w[1]+.007*sin(.66*j))
    end
    for i=1,#path-1 do
        for j=-9,8 do
            local a,b,c,e=at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)
            local u,v=(j+9)/18,(i-1)/8
            m:quad({a,b,c,e},"ffffff","tartan",nil,nil,0,{{u,v},{u,v+.125},{u+1/18,v+.125},{u+1/18,v}})
        end
        for _,s in ipairs{-9,9} do
            local a,b=at(i,s),at(i+1,s)
            m:tube({a,b},.008,"edbe74","cloth",6)
            m:quad({a,b,b-Y*.062,a-Y*.062},"19606b","cloth")
        end
    end
    for j=-9,8 do
        local a,b=at(9,j),at(9,j+1)
        m:tube({a,b},.008,"f4c874","cloth",6)
        m:tube({a,a+vec(.003,-.023,.008),a+vec(-.003,-.034,.016)},{.006,.005,.002},"ffdf96","cloth",6)
    end
    m:at({0,.413,-.289},rx(-12),function(m)
        m:box({0,.089,0},{.49,.217,.076},"ffffff","tartan")
        m:hang("tartan",.486,.219,{0,.089,.04})
        m:tube({{-.25,.189,0},{-.125,.211,.001},{0,.184,0},{.19,.19,.003},{.25,.177,0}},.028,"185565","cloth")
        m:tube({{-.245,.17,.04},{-.103,.17,.041},{0,.163,.043},{.13,.171,.041},{.247,.169,.04}},.007,"fbce78","cloth")
    end)
end

function g.draw(m,f,after)
    if not after then m:at({-.375,.905,1.388},rx(10)*ry(-20),function(m) m:part("packed",box) end) end
    m:at({-.37,0,0},function(m) m:part("plaid",wool) end)
end
return g
