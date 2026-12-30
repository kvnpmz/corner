--- Everything somebody touches: the screen, the badge, the cuffs, the folder and Gail as she comes out of the bag.
local d = require("house.drawing")
local gail = require("gail")
local prop = {}
local sides = {-1,1}
prop.PLATE,prop.STEEL = 80,76
prop.SCREEN = {w=.405,h=.720}

function prop.maps(maps)
    -- The plate of the X-ray. Red holds nothing, green holds the lettering.
    local w,h = 768,1365
    local p = d.page(w,h,"000000")
    local ink,top = "00ff00",.05*h
    p:text("LOTION",w*.5,32,ink,60)
    p:rectangle({0,math.floor(h*.0475),w,h},"000000")
    p:text("HAND LUGGAGE",42,top+33,ink,32,nil,"lm")
    p:text("LANE 2",w-42,top+33,ink,32,nil,"rm")
    for _,c in ipairs{{22,top+13,1,1},{w-22,top+13,-1,1},{22,h-top-16,1,-1},{w-22,h-top-16,-1,-1}} do
        p:line({c[1]+c[3]*52,c[2],c[1],c[2],c[1],c[2]+c[4]*52},ink,4)
    end
    maps.plate = p:image()
    -- Smooth painted plastic, a little uneven like a brush left it.
    p = d.page(256,256,"f4f4f4")
    local random = rng(77)
    for i=1,70 do
        local x,y,l = random:uniform(-30,256),random:uniform(0,256),random:uniform(40,130)
        p:line({x,y,x+l,y+random:uniform(-3,3)},random:choice{"ececec","fafafa","efefef"},math.floor(random:uniform(3,9)))
    end
    maps.lacquer = p:grain(26,.015)
    -- The soft streaks of Gus's shirt, for the sleeves we see up close.
    p = d.page(256,256,"e4e0df")
    for i=1,150 do
        local x,y,l = random:uniform(-60,256),random:uniform(0,256),random:uniform(60,190)
        p:line({x,y,x+l,y+random:uniform(-2,2)},random:choice{"d3cecd","f1eeec","dad5d4"},math.floor(random:uniform(2,6)))
    end
    maps.sleeve = p:grain(27,.02)
    -- The badge in its wallet.
    p = d.page(360,240,"f3e6c4")
    p:rectangle({8,8,351,231},nil,"22333b",6)
    p:rectangle({24,26,126,150},"9fb4bd")
    p:ellipse({52,44,98,96},"c98e64")
    p:polygon({{34,150},{42,112},{75,100},{108,112},{116,150}},"f1efe6")
    p:text("SPECIAL",236,58,"22333b",44)
    p:text("AGENT",236,104,"b3262e",52)
    p:text("GUS",236,150,"22333b",44)
    p:rectangle({24,172,336,212},"22333b")
    p:text("GOON INTELLIGENCE AGENCY",180,193,"f3e6c4",20)
    maps.badge = p:grain(21,.03)
    -- A cream folder with a big red stamp across it.
    p = d.page(540,720,"ecd6a4")
    p:rectangle({15,15,525,705},nil,"d3b87e",5)
    p:rectangle({45,52,322,112},"f8efd8")
    p:text("FLIGHT 58",184,83,"3d352c",42)
    for i=0,5 do p:rectangle({45,525+i*25,45+(i%3==2 and 285 or 442),532+i*25},"cdb27a") end
    maps.folder = p:grain(22,.04)
    p = d.page(900,420,"ecd6a4")
    p:rounded_rectangle({14,14,886,406},26,nil,"c3202c",16)
    p:rounded_rectangle({40,40,860,380},16,nil,"c3202c",6)
    p:text("LAUNCH",450,136,"c3202c",190)
    p:text("CODES",450,292,"c3202c",190)
    maps.stamp = p:grain(23,.12)
    -- Keys, a boarding pass and the counter's little sign.
    p = d.page(512,192,"2a343a")
    for r=0,3 do for c=0,13 do
        local x,y = 12+c*35,14+r*42
        p:rounded_rectangle({x,y,x+30,y+36},6,(c*7+r*3)%11==0 and "d9a441" or "dfe3df")
    end end
    maps.keys = p:grain(24,.04)
    p = d.page(620,250,"f7f1e2")
    p:rectangle({0,0,620,64},"e2662e") p:text("BOARDING PASS",200,34,"fff6e2",44)
    p:text("SEAT 14A",150,130,"2c2a2a",60) p:text("GAIL",150,200,"2c2a2a",56)
    for i=0,27 do p:rectangle({380+i*8,90,380+i*8+((i*5)%3+2),220},"2c2a2a") end
    maps.pass = p:grain(25,.03)
end

--- The screen that turns on its foot. +Z is the side with the picture, the foot stands at the origin.
function prop.screen(m,turn)
    m:lathe({0,0,0},{{0,.120,.095},{.012,.120,.095},{.022,.060,.050},{.030,.026,.026}},"39444a","metal",20,.6)
    m:tube({{0,.02,0},{0,.26,0}},.020,"4b575e","metal",12,.6)
    m:at({0,0,0},ry(turn),function()
        local w,h = prop.SCREEN.w,prop.SCREEN.h
        m:at({0,.150+h/2,.030},ry(0),function()
            m:box({0,0,-.022},{w+.044,h+.044,.036},"ded5c0","lacquer",7)
            m:box({0,0,-.0030},{w+.026,h+.026,.006},"20282d","lacquer",7)
            m:quad({{-w/2,-h/2,.0012},{w/2,-h/2,.0012},{w/2,h/2,.0012},{-w/2,h/2,.0012}},"ffffff","plate",{1,1},nil,prop.PLATE)
            -- The back has a hump, some slots, a cable and a sticker.
            m:hoops({{{0,-.300,-.040},rx(90),.150,.004},{{0,-.300,-.040},rx(0),.150,.004}},"cfc5ae","lacquer",8,.6)
            m:box({0,-.040,-.054},{w*.66,h*.56,.030},"cfc5ae","lacquer",7)
            m:box({0,-.040,-.072},{w*.54,h*.46,.012},"c4b9a0","lacquer",7)
            for i=0,8 do m:box({0,.216+.0135*i,-.0415},{w*.62,.0058,.004},"6f695c","lacquer",7) end
            m:box({0,-.040,-.0790},{.110,.110,.003},"b3a88f","lacquer",7)
            for _,x in ipairs{-.042,.042} do for _,y in ipairs{-.082,.002} do m:ball({x,y,-.081},.0055,"77715f","metal",8,.7) end end
            m:quad({{.186,-.300,-.0408},{.100,-.300,-.0408},{.100,-.262,-.0408},{.186,-.262,-.0408}},"e2662e","lacquer")
            m:tube({{-.05,-.235,-.070},{-.052,-.310,-.094},{-.045,-.410,-.078},{-.03,-.485,-.02}},.0065,"20282d","lacquer",8,.6)
        end)
    end)
end

function prop.badge(m)
    -- An open wallet lying flat, its top edge toward -Z.
    m:box({0,.004,0},{.118,.008,.172},"2a1c17","grain",1)
    m:quad({{-.052,.0086,.080},{.052,.0086,.080},{.052,.0086,.010},{-.052,.0086,.010}},"ffffff","badge")
    m:lathe({0,.008,-.042},{{0,.034,.034},{.004,.034,.034},{.007,.026,.026},{.010,.012,.012},{.010,0,0}},"e8b040","metal",10,.4,prop.STEEL)
    for i=0,9 do
        local a = 2*pi*i/10
        m:ball({.034*sin(a),.010,-.042+.034*cos(a)},.0055,"e8b040","metal",6,.6,prop.STEEL)
    end
end

--- Gus's sleeve from his elbow to `stop` along the forearm, with its hem and the white cuff under it.
function prop.sleeve(m,el,w,stop)
    local function on(u) return mix(el,w,u) end
    m:tube({on(-.35),el,on(.45),on(stop-.14),on(stop-.05)},{.055,.053,.047,.0435,.0420},"bdb7b8","sleeve",20,.9,0,{2,3})
    m:tube({on(stop-.135),on(stop-.120),on(stop-.045),on(stop-.030)},{.0432,.0455,.0445,.0410},"a9a3a6","sleeve",20,.8,0,{2,.6})
    m:tube({on(stop-.07),on(stop)},{.0390,.0375},"f3efe9","cloth",20,.8,0,{5,1})
end

--- One cuff round a wrist. The wrist runs along Y through the origin. `open` lifts the jaw.
function prop.cuff(m,r,open)
    open = open or 0
    local function arc(from,to,n,tilt)
        local list = {}
        for i=0,n do
            local a = (from+(to-from)*i/n)*pi/180
            list[i+1] = {r*sin(a),0,r*cos(a)}
        end
        return list
    end
    for _,y in ipairs{-.0052,.0052} do
        m:at({0,y,0},ry(0),function() m:tube(arc(-95,95,12),.0044,"d7dde0","metal",8,.6,prop.STEEL) end)
    end
    m:at({-r,0,0},ry(-75*open),function() m:at({r,0,0},ry(0),function() m:tube(arc(85,275,12),.0050,"e6ebee","metal",8,.6,prop.STEEL) end) end)
    m:box({r*.985,0,0},{.016,.026,.024},"c3cbd0","metal",1,prop.STEEL)
    m:box({-r*.985,0,0},{.010,.018,.014},"c3cbd0","metal",1,prop.STEEL)
end

--- Links that hang between 2 points.
function prop.chain(m,a,b,slack,thick)
    local n,k0 = 9,thick or 1
    local prev
    for i=0,n do
        local u = i/n
        local p = mix(a,b,u)+vec(0,-(slack or .02)*4*u*(1-u),0)
        if prev then
            local t = norm(p-prev)
            local s = norm(cross(t,i%2==0 and vec(0,0,1) or vec(0,1,.2)))
            local c = mix(prev,p,.5)
            local l = length(p-prev)*.68
            local ring = {}
            for k=0,8 do
                local q = 2*pi*k/8
                ring[k+1] = c+t*(l*math.cos(q))+s*(.0062*k0*math.sin(q))
            end
            m:tube(ring,.0022*k0,thick and "8d979d" or "cfd6da","metal",6,.6,prop.STEEL)
        end
        prev = p
    end
end

--- The folder lies in XZ with its front up and the stamp across it.
function prop.folder(m)
    m:box({0,-.005,0},{.222,.004,.300},"d9c08a","grain",1)
    m:box({0,-.0015,-.002},{.212,.004,.290},"fbf6e8","grain",1)
    m:box({.070,-.004,-.154},{.070,.003,.016},"d9c08a","grain",1)
    m:quad({{-.112,.0014,.150},{.112,.0014,.150},{.112,.0014,-.150},{-.112,.0014,-.150}},"ffffff","folder")
    m:at({0,.0026,.006},ry(14),function()
        m:quad({{-.098,0,.046},{.098,0,.046},{.098,0,-.046},{-.098,0,-.046}},"ffffff","stamp")
    end)
end

return prop
