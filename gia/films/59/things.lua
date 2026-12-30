--- Everything the 2 men handle, plus the keypad, the clock and Gus's board.
local d = require("house.drawing")
local prop = {}
local sides = {-1,1}
local brass,honey,dark = "e2a640","ffdc86","8a5a22"
local casing,rim,ink = "2a3140","56627a","10131c"

------------------------------------------------------------------ lettering

local function digits(words,paper,color,size)
    local p = d.page(480,352,paper)
    for i=0,3 do
        local x = 60+120*i
        local on = i<#words
        p:rounded_rectangle({x-50,74,x+50,278},16,on and color or nil,color,on and 0 or 5)
        if on then p:text(words:sub(i+1,i+1),x,177,paper,size or 158) end
    end
    return p
end

local function padlock(p,x,y,s,color,paper,open)
    p:arc({x-52*s+(open and 74*s or 0),y-128*s,x+52*s+(open and 74*s or 0),y-10*s},180,360,color,math.floor(22*s))
    p:rounded_rectangle({x-82*s,y-66*s,x+82*s,y+76*s},14*s,color)
    p:ellipse({x-17*s,y-22*s,x+17*s,y+12*s},paper)
    p:rectangle({x-7*s,y,x+7*s,y+42*s},paper)
end

function prop.maps(maps)
    local p = d.sign("EVIDENCE VAULT",1100,196,"16202f","ffe9b8","c08f45")
    maps.vault = p:grain(3)
    p = d.page(620,170,"d8a63e")
    p:rectangle({8,8,611,161},nil,"3a2a16",6)
    p:fit("DROP EVIDENCE HERE",{26,26,594,144},"21170f")
    maps.drop = p:grain(4)
    p = d.sign("SUPPLIES",560,150,"efe3c4","2a2220","7b5a35")
    maps.supplies = p:grain(5)

    for _,v in ipairs{{"eleven","11:00"},{"one","1:00"},{"onefour","1:04"}} do
        p = d.page(640,250,"120d12")
        for i=0,3 do p:text("8",112+(i>1 and 62 or 0)+118*i,126,"2a1a16",196) end
        p:text(v[2],320,126,"ffb347",206)
        maps[v[1]] = p:grain(6,.015)
    end

    for i=0,11 do
        local word = ({"1","2","3","4","5","6","7","8","9","*","0","#"})[i+1]
        for _,lit in ipairs{false,true} do
            p = d.page(128,88,lit and "ffe27a" or "c9cbd3")
            p:text(word,64,46,lit and "3a1d08" or "1d2330",70)
            maps["key"..word..(lit and "on" or "")] = p:grain(7,.02)
        end
    end
    for i=1,4 do
        maps["good"..i] = digits(("1234"):sub(1,i),"10202b","ffcf5a"):grain(8,.015)
        maps["next"..i] = digits(("4321"):sub(1,i),"10202b","ffcf5a"):grain(8,.015)
    end
    p = digits("1234","0f7a45","e9ffe0")
    maps.right = p:grain(8,.015)
    p = d.page(480,352,"0f7a45")
    padlock(p,206,214,1.30,"e9ffe0","0f7a45",true)
    maps.open = p:grain(9,.02)
    p = d.page(480,352,"10202b")
    padlock(p,112,196,.92,"6fa6bf","10202b",false)
    p:fit("1 WRONG CODE",{212,54,464,122},"ffcf5a")
    p:fit("I CALL",{212,134,464,206},"f2f0e4")
    p:fit("MOM",{212,212,464,312},"ff6a4d")
    maps.shut = p:grain(9,.02)
    p = d.page(480,352,"0c1118")
    maps.blank = p:grain(9,.02)
    p = d.page(620,300,"16202f")
    p:rectangle({9,9,611,291},nil,"c08f45",8)
    p:fit("EVIDENCE",{38,30,582,150},"ffe9b8")
    p:fit("VAULT",{38,156,582,272},"ffe9b8")
    maps.vaultplate = p:grain(3)

    p = d.page(560,190,"fff2cf")
    p:rectangle({7,7,553,183},nil,"b0392c",7)
    p:fit("GUS'S CASE",{30,18,530,104},"23252e")
    p:fit("9 YEARS",{76,104,484,176},"b3271e")
    maps.case = p:grain(10)
    -- 4 suspects, drawn as simple as a police sketch. The wife has the pearls.
    local faces = {
        wife={"d98f7a","5b2230","f1c6a2","8a2f3a"}, butler={"7fa2b8","20232c","e7b98f","2b2f3d"},
        gardener={"9db37c","8a5a2c","c98f62","4f6a35"}, ship={"8fb3c4","20232c","e7b98f","2b2f3d"}
    }
    for name,c in pairs(faces) do
        p = d.page(200,250,"fbf6e8")
        p:rectangle({14,14,186,196},c[1])
        if name=="ship" then
            p:rectangle({14,128,186,196},"3e6d86")
            p:polygon({{36,124},{168,124},{150,160},{54,160}},"f4efe2")
            p:rectangle({74,92,132,124},"f4efe2")
            p:rectangle({92,58,110,92},"b3271e")
        else
            p:ellipse({52,150,148,260},c[4])
            p:rectangle({14,197,186,250},"fbf6e8")
            p:ellipse({58,38,142,150},c[2])
            p:ellipse({68,56,132,142},c[3])
            for _,s in ipairs(sides) do p:ellipse({100+s*17-5,92,100+s*17+5,101},"1c1517") end
            p:line({86,122,114,122},"7a2a2a",5)
            if name=="wife" then
                p:rectangle({54,86,70,160},c[2])
                p:rectangle({130,86,146,160},c[2])
                for i=-3,3 do p:ellipse({100+i*11-5,158-math.abs(i)*3,100+i*11+5,168-math.abs(i)*3},"fffdf4") end
            elseif name=="butler" then p:polygon({{84,168},{116,186},{116,168},{84,186}},"b3271e")
            else p:rectangle({46,36,154,62},"c9a24f") end
        end
        p:line({40,222,160,222},"9a9488",6)
        maps["suspect_"..name] = p:grain(11,.02)
    end
    p = d.page(420,138,"fff5d9")
    p:text("LOTION",210,71,"114854",99)
    maps.lotion = p:grain(3,.02)
    p = d.page(256,256,"ffffff")
    maps.plain = p:grain(2,.02)
end

------------------------------------------------------------------ small things

--- A big old key. The middle of the bow is the origin, the shaft runs along +X and the teeth hang down.
function prop.key(m)
    m:part("key",function()
        local loop = {}
        for i=0,16 do
            local a = 2*pi*i/16
            loop[i+1] = {.031*cos(a)-.004,.037*sin(a),0}
        end
        m:tube(loop,.0082,brass,"metal",8,.6,62)
        m:tube({{.027,0,0},{.142,0,0}},.0072,brass,"metal",9,.6,62)
        for _,x in ipairs{.034,.049} do m:tube({{x,0,0},{x+.007,0,0}},.0112,honey,"metal",10,.6,62) end
        m:tube({{.142,0,0},{.150,0,0}},.0088,honey,"metal",9,.6,62)
        for _,v in ipairs{{.106,.030},{.121,.018},{.136,.034}} do
            m:box({v[1],-v[2]/2-.004,0},{.011,v[2],.0075},v[1]==.121 and honey or brass,"metal",3,62)
        end
        m:box({.121,-.009,0},{.041,.010,.0072},brass,"metal",3,62)
    end)
end

--- The Part 43 bottle with the word large on both broad sides.
function prop.bottle(m)
    m:part("lotion",function()
        m:lathe({0,0,0},{{-.088,0,0},{-.088,.037,.027},{-.077,.043,.032},{.046,.043,.032},{.059,.038,.03},{.072,.022,.022},{.075,0,0}},
            "fff8e4","grain",16,.65,62,nil,nil,nil,nil,.48)
        m:lathe({0,.071,0},{{0,.022,.022},{.018,.022,.022},{.022,.019,.019},{.022,0,0}},"258481","metal",12,.5,62)
        m:lathe({0,.089,0},{{0,.0225,.0225},{.007,.022,.022},{.008,0,0}},"ffc775","grain",12,.4,62)
        for _,y in ipairs{-.020,.026} do
            m:lathe({0,0,0},{{y,.0440,.033},{y+.005,.0440,.033}},"287275","grain",16,.5,62,nil,nil,nil,nil,.48)
        end
        for _,s in ipairs(sides) do
            m:at({0,0,0},ry(s==1 and 0 or 180),function()
                m:quad({{-.0385,-.0135,.0331},{.0385,-.0135,.0331},{.0385,.0245,.0331},{-.0385,.0245,.0331}},"ffffff","lotion",{1,1},nil,62)
            end)
        end
    end)
end

--- Reading glasses in head coordinates. Big, dark and round, so they read on a phone.
function prop.glasses(m)
    m:part("reading",function()
        local frame,shine = "17131d","6d6480"
        for _,k in ipairs(sides) do
            local ring,glint = {},{}
            for i=0,18 do
                local a = 2*pi*i/18
                ring[i+1] = {k*.0365+.0315*cos(a),-.006+.0275*sin(a),.112-.011*math.abs(cos(a)*.5+k*.5)}
            end
            m:tube(ring,.0043,frame,"grain",7,.55,62)
            for i=0,4 do
                local a = 2.05+.26*i
                glint[i+1] = {k*.0365+.0325*cos(a),-.006+.0288*sin(a),.1165-.011*math.abs(cos(a)*.5+k*.5)}
            end
            m:tube(glint,.0012,shine,"grain",4,.5,62)
            m:tube({{k*.067,.002,.100},{k*.083,.004,.066},{k*.0905,.004,.010},{k*.092,-.004,-.022}},{.0044,.0036,.0032,.0030},frame,"grain",6,.5,62)
        end
        m:tube({{-.0075,.004,.1125},{0,.0085,.1165},{.0075,.004,.1125}},.0040,frame,"grain",7,.5,62)
    end)
end

--- A black police flashlight. The lens is at the origin and looks along +X.
function prop.torch(m,on)
    m:part(on and "torchon" or "torchoff",function()
        m:tube({{-.200,0,0},{-.052,0,0}},.0150,"23252f","rib",10,.55,62)
        m:tube({{-.206,0,0},{-.196,0,0}},.0165,"4b5062","metal",10,.55,62)
        m:tube({{-.054,0,0},{-.030,0,0},{-.004,0,0}},{.0165,.0250,.0275},"343847","metal",12,.6,62)
        m:tube({{-.004,0,0},{0,0,0}},.0285,"6b7188","metal",12,.6,62)
        m:tube({{0,0,0},{.0012,0,0}},.0235,on and "fffbe0" or "50586a","grain",12,.5,on and -1 or 62)
        m:box({-.082,.0165,0},{.022,.005,.010},"b4402f","grain",2,62)
    end)
end

--- The holster on Marv's right hip.
function prop.holster(m)
    m:part("holster",function()
        m:lathe({0,0,0},{{-.125,0,0},{-.120,.026,.032},{-.095,.034,.046},{.050,.047,.060},{.062,.050,.064},{.064,.040,.052},{.024,.036,.046},{.018,0,0}},
            "4c2721","grain",12,.53,62,nil,nil,nil,nil,.54)
        m:lathe({0,0,0},{{.004,.050,.063},{.040,.052,.065}},"7e432c","grain",12,.58,62,nil,nil,nil,nil,.59)
        m:ball({-.050,.022,.009},.009,"d5a461","metal",8,.6,62)
    end)
end

--- A pistol round after it has met the keypad.
function prop.coin(m)
    m:part("coin",function()
        m:lathe({0,0,0},{{0,0},{.0004,.019},{.0030,.0205},{.0050,.016},{.0056,0}},"d58a4a","metal",11,.35,62)
        for i=0,6 do
            local a = 2*pi*i/7+.3
            m:ball({.0182*cos(a),.0022,.0182*sin(a)},{.0044,.0020,.0044},i%2==0 and "e6a463" or "b9713a","metal",6,.5,62)
        end
        m:ball({.002,.0056,-.001},{.0085,.0026,.0085},"8f9097","metal",8,.5,62)
    end)
end

--- The mop bucket upside down. The top is where a tired man sits.
prop.BUCKET = .40
function prop.bucket(m)
    m:part("bucket",function()
        local h = prop.BUCKET
        m:lathe({0,0,0},{{0,.196},{.016,.204},{.030,.198},{h-.02,.156},{h,.150},{h,0}},"e0ab36","metal",20,.5,0)
        for _,y in ipairs{.085,h-.075} do
            local r = .198-(.198-.156)*(y-.03)/(h-.05)
            m:lathe({0,0,0},{{y,r+.001},{y+.007,r+.006},{y+.014,r}},"b9842a","metal",20,.5,0)
        end
        local handle = {}
        for i=0,12 do
            local a = pi*i/12
            handle[i+1] = {.206*cos(a),.045+.004*sin(a),.206*sin(a)}
        end
        m:tube(handle,.0055,"8d929e","metal",6,.5,0)
    end)
end

--- A string mop, head at the origin and handle along +Y.
function prop.mop(m)
    m:part("mop",function()
        m:tube({{0,.10,0},{0,1.36,0}},.0125,"b98246","elm",8,.5,0)
        m:box({0,.095,0},{.15,.034,.045},"5d6b78","metal",2,0)
        for i=-6,6 do
            for _,z in ipairs{-.014,.014} do
                m:tube({{i*.0105,.085,z},{i*.0165,.03,z*1.6},{i*.021,-.085-.012*((i*i)%3),z*2.2}},{.0085,.0095,.0060},i%2==0 and "e6dfcd" or "cfc6b0","cloth",5,.5,0)
            end
        end
    end)
end

------------------------------------------------------------------ the coat

--- Gus's trench coat, folded once and hung over his left forearm. It always hangs straight down.
function prop.coat(m,elbow,wrist,sway)
    local along = norm(vec(wrist[1]-elbow[1],0,wrist[3]-elbow[3]))
    local out = vec(along[3],0,-along[1])
    local swing = sway or 0
    local path = {
        {.128,-.500},{.138,-.360},{.136,-.200},{.124,-.060},{.094,.052},{.036,.098},{-.034,.098},{-.086,.054},{-.106,-.040},{-.104,-.150},
        {-.084,-.150},{-.084,-.040},{-.066,.034},{-.024,.074},{.026,.074},{.074,.034},{.102,-.064},{.114,-.200},{.114,-.360},{.106,-.500}
    }
    local n = 10
    local loops,shade = {},{}
    for i=0,n do
        local u = i/n
        local ridge = .013*sin(2*pi*2.1*u+.5)+.007*sin(2*pi*4.3*u)
        local loop = {}
        for j,q in ipairs(path) do
            local low = clip(-q[2]/.5,0,1)
            local side = q[1]>0 and 1 or -1
            local spread = (u-.5)*(.30+.10*low)
            local c = mix(elbow,wrist,.56)+along*spread
            local drop = q[2]
            if j==1 or j==20 then drop = drop-.018*sin(3.1*u*pi+.4) end
            loop[j] = c+out*(q[1]+side*ridge*(.25+1.2*low)+swing*low*low)+vec(0,drop,0)
        end
        loops[i+1] = loop
        shade[i+1] = col("c49a5f")*(.94+.10*sin(2*pi*2.1*u+.5))
    end
    m:rings(loops,shade,"plaster",.72,62,{2.2,1.6})
    for e,l in pairs{[1]=loops[1],[2]=loops[n+1]} do
        for j=1,9 do
            local a,b,c,g = l[j],l[j+1],l[20-j],l[21-j]
            if e==1 then a,b,c,g = g,c,b,a end
            m:quad({a,b,c,g},"6e2f2a","cloth",{1,1},nil,62)
        end
    end
    local c = mix(elbow,wrist,.56)
    local function spot(x,y,z) return c+along*z+out*(x+swing*clip(-y/.5,0,1)^2)+vec(0,y,0) end
    m:tube({spot(.150,-.070,.050),spot(.182,-.150,.058),spot(.186,-.300,.066),spot(.176,-.440,.072)},{.030,.050,.049,.046},"b98d53","plaster",9,.6,62)
    m:tube({spot(.177,-.425,.071),spot(.175,-.462,.073)},{.051,.051},"9a713f","plaster",9,.5,62)
    m:tube({spot(.1745,-.461,.073),spot(.1743,-.464,.073)},{.041,.040},"3a2016","grain",9,.5,62)
    for i=0,2 do m:ball(spot(.146,-.130-.120*i,-.110),.0115,"3f2817","grain",8,.5,62) end
end

------------------------------------------------------------------ fixtures

--- A lit clock in a steel case.
function prop.clock(m,face)
    m:box({0,0,.055},{1.06,.44,.13},"1c2130","metal",1.2,0)
    m:box({0,0,.118},{1.00,.385,.016},"3a4254","metal",1.2,0)
    m:hang(face,.94,.330,{0,0,.128},false,-1)
    for _,s in ipairs(sides) do
        m:tube({{s*.36,.22,.05},{s*.36,.42,.05}},.014,"596178","metal",7,.5,0)
        m:ball({s*.505,.195,.122},.012,"9aa3b4","metal",6,.5,0)
        m:ball({s*.505,-.195,.122},.012,"9aa3b4","metal",6,.5,0)
    end
end

--- The keypad and what it shows. The origin is the middle of the case on the wall.
prop.PAD = {w=.40,h=.66,d=.085}
prop.SCREEN = {x=0,y=.135,w=.330,h=.242}
prop.LENS = vec(0,.292,.100)
local names = {"1","2","3","4","5","6","7","8","9","*","0","#"}

--- Where the middle of a button is, in the keypad's own space.
function prop.button(word)
    for i,v in ipairs(names) do
        if v==tostring(word) then
            local c,r = (i-1)%3,(i-1)//3
            return vec((c-1)*.112,-.048-.070*r,prop.PAD.d+.011)
        end
    end
end

--- Screen is a picture name. Lit names the button that is down. Red and green are the 2 small lights.
function prop.keypad(m,s)
    local w,h,dd = prop.PAD.w,prop.PAD.h,prop.PAD.d
    m:part("padcase",function()
        m:box({0,0,dd/2-.02},{w+.045,h+.045,dd-.01},rim,"metal",2,62)
        m:box({0,0,dd/2},{w,h,dd},casing,"metal",2,62)
        for _,x in ipairs(sides) do for _,y in ipairs(sides) do
            m:tube({{x*(w/2+.006),y*(h/2+.006),dd-.028},{x*(w/2+.006),y*(h/2+.006),dd-.020}},.0095,"a3adbd","metal",8,.5,62)
        end end
        m:box({0,prop.SCREEN.y,dd+.004},{prop.SCREEN.w+.030,prop.SCREEN.h+.030,.012},"0c0f17","metal",2,62)
        m:tube({{0,prop.LENS[2],dd-.004},{0,prop.LENS[2],dd+.012}},.021,"8d97aa","metal",14,.6,62)
        m:tube({{0,prop.LENS[2],dd+.012},{0,prop.LENS[2],dd+.0132}},.0165,"0a0c13","metal",14,.5,62)
        m:ball({-.005,prop.LENS[2]+.005,dd+.0135},{.0045,.0045,.0012},"9fc3da","grain",7,.5,-1)
    end)
    m:hang(s.screen or "shut",prop.SCREEN.w,prop.SCREEN.h,{0,prop.SCREEN.y,dd+.0112},false,-1)
    for _,v in ipairs(names) do
        local q = prop.button(v)
        local on = s.lit==v
        local push = on and .006 or 0
        m:box({q[1],q[2],dd+.004-push},{.098,.058,.014},on and "e0a733" or "8b91a0","metal",3,on and -1 or 62)
        m:hang("key"..v..(on and "on" or ""),.088,.050,{q[1],q[2],dd+.0118-push},false,on and -1 or 62)
    end
    m:ball({-.066,prop.LENS[2],dd+.004},.0105,s.red and "ff3022" or "4a1a1c","grain",10,.5,s.red and -1 or 62)
    m:ball({.066,prop.LENS[2],dd+.004},.0105,s.green and "3dff8a" or "17402c","grain",10,.5,s.green and -1 or 62)
end

--- The brass slot under the keypad.
prop.MOUTH = vec(0,-.052,.030)
function prop.slot(m)
    m:part("slot",function()
        m:box({0,.030,.010},{.440,.130,.020},"6b4a1c","metal",2,62)
        m:hang("drop",.420,.114,{0,.030,.0206},false,62)
        m:box({0,-.075,.012},{.440,.085,.024},brass,"metal",2,62)
        m:box({0,-.075,.0246},{.330,.040,.002},"0b0a0d","grain",2,62)
        m:box({0,-.050,.032},{.350,.012,.018},honey,"metal",2,62)
        for _,s in ipairs(sides) do m:ball({s*.198,-.075,.026},.0085,honey,"metal",7,.5,62) end
    end)
end

--- Gus's board, one unsolved case and a lot of string.
prop.BOARD = {w=.60,h=.92}
prop.WIFE = vec(-.105,-.045,.036)
function prop.board(m)
    m:part("board",function()
        local w,h = prop.BOARD.w,prop.BOARD.h
        m:box({0,0,.014},{w+.05,h+.05,.028},"5a3a22","elm",2,62)
        m:box({0,0,.024},{w,h,.018},"c08d56","plaster",3,62)
        m:hang("case",.520,.176,{0,.330,.0345},false,62)
        local pins = {}
        for _,v in ipairs{{"wife",-.105,-.045,-4},{"butler",.150,.075,5},{"gardener",.155,-.265,-6},{"ship",-.130,-.320,7}} do
            m:at({v[2],v[3],.0350},rz(v[4]),function()
                m:box({0,0,-.001},{.186,.232,.002},"d8cfb8","grain",2,62)
                m:hang("suspect_"..v[1],.182,.228,{0,0,.0004},false,62)
            end)
            pins[#pins+1] = {v[2],v[3]+.100,.047}
        end
        for _,q in ipairs(pins) do m:ball(q,.0095,"d23a2b","grain",8,.5,62) end
        for _,v in ipairs{{1,2},{2,3},{3,4},{4,1},{2,4}} do
            local a,b = vec(pins[v[1]]),vec(pins[v[2]])
            m:tube({a,(a+b)/2+vec(0,-.012,.002),b},.0022,"c22f26","grain",5,.5,62)
        end
    end)
end

return prop
