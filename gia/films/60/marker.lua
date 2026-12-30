--- Capitals drawn with a fat marker by one unsteady hand, so both cardboard signs look like his.
local d = require("house.drawing")
local marker = {}

local function round(cx,cy,rx,ry,first,last)
    local line = {}
    for i=0,14 do
        local a = (first+(last-first)*i/14)*pi/180
        line[i+1] = {cx+rx*cos(a),cy+ry*sin(a)}
    end
    return line
end

--- Each letter is a width and its strokes. X and Y run from 0 to 1 and Y goes down.
local letters = {
    A={.70,{{0,1},{.35,0},{.70,1}},{{.13,.65},{.58,.63}}},
    B={.60,{{0,0},{0,1},{.36,1},{.56,.88},{.58,.70},{.40,.51},{0,.49}},{{0,0},{.32,0},{.50,.10},{.50,.36},{.38,.49}}},
    C={.62,round(.33,.5,.33,.5,-48,-312)},
    D={.64,{{0,0},{0,1},{.28,1},{.54,.82},{.64,.50},{.54,.17},{.28,0},{0,0}}},
    E={.56,{{.56,.01},{0,0},{0,1},{.57,.99}},{{0,.48},{.46,.47}}},
    F={.55,{{.56,.01},{0,0},{0,1}},{{0,.47},{.46,.46}}},
    G={.66,round(.33,.5,.33,.5,-46,-318),{{.36,.56},{.66,.55},{.64,.88}}},
    H={.60,{{0,0},{0,1}},{{.60,0},{.60,1}},{{0,.50},{.60,.48}}},
    I={.10,{{.05,0},{.05,1}}},
    M={.80,{{0,1},{.07,0},{.40,.66},{.73,0},{.80,1}}},
    N={.62,{{0,1},{0,0},{.62,1},{.62,0}}},
    O={.68,round(.34,.5,.34,.5,-100,264)},
    P={.56,{{0,1},{0,0},{.34,0},{.53,.11},{.56,.29},{.50,.47},{.32,.56},{0,.56}}},
    R={.60,{{0,1},{0,0},{.34,0},{.52,.11},{.54,.29},{.48,.46},{.30,.55},{0,.55}},{{.28,.55},{.61,1}}},
    S={.56,{{.55,.15},{.42,.02},{.20,0},{.04,.12},{.04,.31},{.18,.44},{.42,.54},{.56,.69},{.54,.88},{.38,1},{.15,.99},{0,.85}}},
    T={.64,{{0,.01},{.64,0}},{{.32,0},{.32,1}}},
    U={.60,{{0,0},{0,.68},{.10,.92},{.30,1},{.50,.92},{.60,.68},{.60,0}}},
    W={.88,{{0,0},{.20,1},{.44,.32},{.68,1},{.88,0}}},
    ["0"]={.56,round(.28,.5,.28,.5,-100,264)},
    ["5"]={.54,{{.52,0},{.07,.01},{.03,.43},{.25,.36},{.46,.45},{.54,.67},{.45,.91},{.22,1},{0,.88}}},
    ["8"]={.54,round(.27,.25,.23,.25,90,454),round(.27,.74,.27,.26,-90,274)},
    ["$"]={.56,{{.55,.17},{.42,.05},{.20,.04},{.04,.15},{.04,.32},{.18,.44},{.42,.54},{.56,.68},{.54,.86},{.38,.96},{.15,.95},{0,.82}},{{.28,-.12},{.28,1.12}}},
    ["."]={.12,{{.05,.95},{.07,.97}}},
    [","]={.12,{{.07,.94},{.02,1.10}}}
}

local GAP,SPACE = .20,.40

--- Width of a line of words when the letters are 1 high.
function marker.width(words)
    local w = 0
    for c in words:gmatch(".") do w = w+(c==" " and SPACE or letters[c][1]+GAP) end
    return w-GAP
end

--- Letter one line, centred on x, with its top at y. A little drift from letter to letter keeps it human.
function marker.write(p,words,x,y,high,ink,fat,seed,wide)
    local random = rng(seed)
    wide = wide or 1
    local at = x-marker.width(words)*high*wide/2
    for c in words:gmatch(".") do
        if c==" " then at = at+SPACE*high*wide
        else
            local shape = letters[c]
            local tilt,rise = random:uniform(-.045,.045),random:uniform(-.030,.030)*high
            for i=2,#shape do
                local line = {}
                for j,v in ipairs(shape[i]) do
                    local a = at+(v[1]-tilt*(v[2]-.5))*high*wide
                    local b = y+rise+(v[2]+tilt*.4*v[1])*high
                    line[#line+1],line[#line+2] = a,b
                    p:ellipse({a-fat/2,b-fat/2,a+fat/2,b+fat/2},ink)
                end
                p:line(line,ink,math.floor(fat+.5))
            end
            at = at+(shape[1]+GAP)*high*wide
        end
    end
end

--- Brown board with the grain of the corrugation, soft corners and a strip of tape at the top.
local function board(w,h,seed)
    local p = d.page(w,h,"cf9f66")
    local random = rng(seed)
    for x=0,w,9 do p:line({x,0,x+random:uniform(-2,2),h},x%18==0 and "c8975e" or "d4a66d",3) end
    for _=1,14 do
        local a,b,r = random:uniform(0,w),random:uniform(0,h),random:uniform(12,60)
        p:ellipse({a-r,b-r*.3,a+r,b+r*.3},"c99a61")
    end
    p:rectangle({0,0,w-1,h-1},nil,"a8763f",6)
    return p
end

local BLACK,RED = "1c1512","b3201c"

function marker.maps(maps)
    local p = board(1040,800,601)
    marker.write(p,"GOON CHAIR.",520,56,200,BLACK,33,11,.62)
    marker.write(p,"DROPS A GROWN MAN",520,318,108,BLACK,19,12,.60)
    marker.write(p,"IN 5 MINUTES.",520,464,108,BLACK,19,13,.74)
    marker.write(p,"$80.",520,612,146,RED,29,14)
    maps.price = p:grain(60,.035)
    p = board(1040,560,602)
    marker.write(p,"FREE",520,112,336,BLACK,58,15,.92)
    maps.free = p:grain(61,.035)
end

return marker
