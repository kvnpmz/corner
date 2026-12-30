--- The lookout. The valley is at +Z, the big tree stands at the origin and the coupe is parked on its +X side.
local d = require("house.drawing")
local L = {CAR=vec(2.10,0,1.2), RAIL=4.42, EDGE=5.0, BOARD=vec(.17,2.47,1.05), HOOK=vec(.130,2.035,1.05)}
local sides = {-1,1}
local tau = 2*pi

--- Find the bark of the trunk at a turn from the front and a height, in metres.
function L.trunk(a,y)
    local flare = math.exp(-2.9*math.max(y,0))
    local right,front = math.max(0,sin(a)),math.max(0,cos(a))
    local r = .965-.013*(y-1.4)+flare*(.40+.17*cos(6*a+.6))*(1-.80*right^2)*(1-.80*ease(front,.35,.85))
    r = r+.052*(math.abs(sin(11*a+.42*sin(1.3*y)+.2*sin(3.1*y)))-.55)
    return r+.018*sin(5*a+2.2*y)
end

--- Paint bark, both lines of the board and a gravel of small stones.
function L.maps(maps)
    local random = rng(6101)
    local p = d.page(512,512,"6b5a53")
    local bark = {"7d6b61","8a766a","594943","51423e","766259","947f70"}
    local function stroke(c,w,n,long)
        for i=1,n do
            local x,y = random:uniform(0,512),random:uniform(0,512)
            local h,lean = random:uniform(.4,1)*long,random:uniform(-7,7)
            for _,a in ipairs{-512,0,512} do
                for _,b in ipairs{-512,0} do
                    p:line({x+a,y+b,x+a+lean,y+b+h},type(c)=="table" and c[i%#c+1] or c,w)
                end
            end
        end
    end
    stroke(bark,15,190,190)
    stroke(bark,7,260,120)
    stroke("33282a",6,70,150)
    stroke("a38c78",3,120,70)
    maps.bark = p:grain(9,.05)

    p = d.page(1180,520,"2f4a3c")
    p:rectangle({14,14,1165,505},nil,"e9dcb4",7)
    p:fit("SPECIAL AGENTS",{64,47,1116,263},"f4e7bf")
    p:rectangle({67,366,314,376},"e9dcb4")
    p:rectangle({866,366,1113,376},"e9dcb4")
    p:fit("ONLY",{348,277,832,461},"f4e7bf")
    maps.board = p:grain(5,.05)

    p = d.page(512,512,"77757f")
    local stones = {"8d8a92","69676f","9b969a","5c5b65","827b7d","a7a09d"}
    for i=1,2200 do
        local x,y,r = random:uniform(6,506),random:uniform(6,506),random:uniform(1.6,5.4)
        p:ellipse({x-r,y-.7*r,x+r,y+.7*r},stones[i%6+1])
    end
    maps.gravel = p:grain(4,.05)
end

--- A conifer in stacked skirts, each turned a little from the one below.
local function fir(m,x,y,z,h,r,c,random,n)
    n = n or 5
    m:tube({{x,y-.3,z},{x,y+.4*h,z}},{.05*h*.5,.03*h*.5},"3b302f","elm",5)
    for i=0,n-1 do
        local u = i/n
        local low,top = y+h*(.12+.80*u),y+h*(.12+.80*u+1.55*.88/n)
        local w = r*(1-u)^.82*random:uniform(.9,1.1)+.03*h/n
        m:lathe({x,0,z},{{low+.03*h,0},{low,w},{low+.42*(top-low),.52*w},{math.min(top,y+h),0}},
            {c[1]*(.72+.42*u),c[2]*(.72+.42*u),c[3]*(.76+.36*u)},"cloth",7,.35,62,{3,2},nil,nil,random:uniform(0,tau))
    end
end

local greens = {{.155,.235,.225},{.13,.205,.215},{.175,.25,.22},{.12,.19,.21}}

local function tree(m)
    local rows,list = {},{}
    for _,y in ipairs{-.4,-.05,.06,.18,.34,.55,.8,1.1,1.45,1.8,2.2,2.65,3.1,3.6,4.2,5,6,7.5,9.5,12,15} do rows[#rows+1]=y end
    for i,y in ipairs(rows) do
        local ring = {}
        for j=0,87 do
            local a = j*tau/88
            local r = L.trunk(a,y)*(y>5 and 1-.018*(y-5) or 1)
            ring[j+1] = {r*sin(a),y,r*cos(a)}
        end
        list[i] = ring
    end
    m:rings(list,"c9b6aa","bark",.45,60,{5,4})
    local random = rng(6102)
    for _,i in ipairs{0,1,2,3,6,7,8} do
        local a = 2.15+i*.42+random:uniform(-.12,.12)
        local y = 3.95+.55*(i%4)
        local reach = random:uniform(2.6,3.6)
        local pts,rad = {},{}
        for j=0,4 do
            local u = j/4
            local r = .8+reach*u
            pts[j+1] = {r*sin(a),y+.35*u-1.05*u*u,r*cos(a)}
            rad[j+1] = .135*(1-.8*u)
        end
        m:tube(pts,rad,"5b4b45","bark",7,.4,60,{1,3})
    end
end

--- Needled boughs. Their tips hang into the top of the frame without moving.
function L.boughs()
    local random,out = rng(6103),{}
    for i=0,15 do
        local a = -2.9+i*.39+random:uniform(-.1,.1)
        local y = 3.86+.42*(i%3)+random:uniform(0,.2)
        out[#out+1] = {a,y,random:uniform(1.7,2.7),random:uniform(.8,1.15)}
    end
    return out
end

local function needles(m)
    local random = rng(6104)
    for _,b in ipairs(L.boughs()) do
        local a,y,reach,size = table.unpack(b)
        local out,along = vec(sin(a),0,cos(a)),vec(cos(a),0,-sin(a))
        m:tube({out*.8+vec(0,y,0),out*(.8+.5*reach)+vec(0,y+.12,0),out*(.8+reach)+vec(0,y-.32,0)},{.075,.05,.018},"54453f","bark",6,.4,60,{1,3})
        for j=1,6 do
            local u = j/6
            local at = out*(.85+reach*u)+vec(0,y+.35*u-.75*u*u,0)
            for _,s in ipairs(sides) do
                local wide = size*(.62-.30*u)*random:uniform(.8,1.15)
                local tip = at+along*(s*wide)+out*(.34*wide)+vec(0,-.30*wide-random:uniform(0,.1),0)
                local c = random:choice{{.17,.265,.235},{.145,.23,.225},{.20,.29,.24},{.125,.20,.21}}
                local mid = (at+tip)*.5
                local n = out*(.17*size)
                m:quad({at-n*.35,mid-n+vec(0,-.06,0),tip,mid+n+vec(0,-.02,0)},c,"cloth",{1,1},nil,62)
                m:quad({at-n*.3+vec(0,-.03,0),mid-n*.7+vec(0,-.18,0),tip+vec(0,-.12,0),mid+n*.7+vec(0,-.15,0)},c,"cloth",{1,1},nil,62)
            end
        end
    end
end

--- The board hangs from one bolt behind its middle, so a knock on the far side can rock it by a few degrees.
function L.board(m,rock)
    local b = L.BOARD
    m:at(b,ry(1.5)*rz(-.8+(rock or 0)),function()
        m:box({0,0,-.03},{1.306,.579,.05},"3a3a30","elm",1.6,0)
        m:quad({{-.644,-.284,0},{.644,-.284,0},{.644,.284,0},{-.644,.284,0}},"ffffff","board",{1,1},nil,63)
        for _,s in ipairs(sides) do
            for _,t in ipairs(sides) do m:ball({s*.609,t*.248,.004},.0125,"b9b2a4","metal",6,.6) end
        end
        m:box({0,.1,-.12},{.1,.43,.14},"3a302c","elm")
    end)
end

local function hook(m)
    local a = L.HOOK
    m:tube({{a.x,a.y+.030,a.z-.16},{a.x,a.y+.024,a.z-.035},{a.x,a.y-.006,a.z},{a.x,a.y+.012,a.z+.026}},.0085,"8f8c90","metal",6,.5)
end

local function rail(m)
    for i=-4,4 do
        local x = .35+i*1.95
        m:tube({{x,-.3,L.RAIL},{x+.01,1.10,L.RAIL}},{.082,.074},"8a7466","elm",9,.35,0,{1,2})
        m:ball({x+.01,1.10,L.RAIL},{.076,.02,.076},"a18a79","elm",9)
    end
    for i=-4,3 do
        for _,y in ipairs{.92,.50} do
            local x = .35+i*1.95
            local k = ((i*7+(y>.7 and 1 or 3))%5-2)*.012
            m:tube({{x-.06,y+k,L.RAIL-.075},{x+.98,y-.012,L.RAIL-.082},{x+2.01,y-k,L.RAIL-.075}},{.058,.054,.057},"917a6b","elm",9,.35,0,{2,1})
        end
    end
end

local function ground(m)
    m:quad({{-16,0,L.EDGE},{16,0,L.EDGE},{16,0,-18},{-16,0,-18}},"ffffff","gravel",{16,12},nil,30)
    local random = rng(6105)
    for i=1,64 do
        local x,z = random:uniform(-6,6),random:uniform(1.4,4.9)
        local r = random:uniform(.012,.036)
        m:ball({x,r*.35,z},{r,r*.6,r*.8},random:choice{"8d8a92","6f6d76","a09a98"},"grain",6,.5)
    end
    for i=1,54 do
        local a = random:uniform(-1.9,4.4)
        local r = L.trunk(a,.05)+random:uniform(.05,.5)
        local at = vec(r*sin(a),0,r*cos(a))
        if at.x<1.05 and at.z<1.35 then
            for j=1,4 do
                local lean = vec(random:uniform(-.05,.05),random:uniform(.05,.13),random:uniform(-.05,.05))
                m:quad({at+vec(-.007,0,0),at+vec(.007,0,0),at+lean,at+lean},random:choice{"56604f","64705a","465245"},"cloth",{1,1},nil,62)
            end
        end
    end
    for i=0,31 do
        local x0,x1 = -16+i,-15+i
        local a,b = random:uniform(-.2,.2),random:uniform(-.2,.2)
        m:quad({{x0,-2.6,L.EDGE+2.4+a},{x1,-2.6,L.EDGE+2.4+b},{x1,.0,L.EDGE},{x0,.0,L.EDGE}},"4d5254","grain",{2,3},nil,62)
        m:quad({{x0,-9,L.EDGE+6},{x1,-9,L.EDGE+6},{x1,-2.6,L.EDGE+2.4+b},{x0,-2.6,L.EDGE+2.4+a}},"343f44","grain",{2,3},nil,62)
    end
end

--- The dark wood behind the tree, thinning toward the open side.
local function woods(m)
    local random = rng(6106)
    for i=1,58 do
        local x,z = random:uniform(-15,15),random:uniform(-17,-3.2)
        if not (abs(x)<2.2 and z>-4.2) then
            local h = random:uniform(6,11)*(x<-6 and .72 or 1)
            fir(m,x,-.1,z,h,random:uniform(1.1,1.8),greens[random:integers(1,5)],random)
        end
    end
    for i=1,9 do
        fir(m,random:uniform(6.2,14),-.1,random:uniform(-3,3.6),random:uniform(6,9.5),random:uniform(1.1,1.7),greens[random:integers(1,5)],random)
    end
end

--- The floor of the valley, rising toward the horizon.
function L.floor(z)
    return -15+11.2*(math.max(0,z-14)/80)^.82
end

--- Centre of the road at a distance down the valley. The swings tighten as it goes.
local bends = {{14,2.6},{20,2.9},{27,-4.2},{36,5.6},{47,-6.4},{59,5.2},{71,-4.6},{82,2.8},{96,-1.2}}
local function plan(u)
    local n = #bends-1
    local i = math.min(n-1,math.floor(u*n))
    local t = u*n-i
    local function at(k) return bends[math.max(1,math.min(#bends,k))] end
    local a,b,c,e = at(i),at(i+1),at(i+2),at(i+3)
    local function spline(j)
        return .5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t^3)
    end
    return spline(2),spline(1)
end

local path
--- Walk the road by its length in metres. Return the point and the direction away from us.
function L.road(s)
    if not path then
        path = {}
        local last
        local total = 0
        for i=0,640 do
            local x,z = plan(i/640)
            local p = vec(x,L.floor(z)+.07,z)
            if last then total = total+length(p-last) end
            path[i+1] = {total,p}
            last = p
        end
        L.LENGTH = total
    end
    s = clip(s,0,L.LENGTH-.01)
    local lo,hi = 1,#path
    while lo+1<hi do
        local k = (lo+hi)//2
        if s<path[k][1] then hi=k else lo=k end
    end
    local a,b = path[lo],path[hi]
    local u = (s-a[1])/math.max(1e-6,b[1]-a[1])
    return mix(a[2],b[2],u),norm(b[2]-a[2])
end

local function valley(m)
    local random = rng(6107)
    L.road(0)
    local near = {}
    for i=0,160 do near[i+1] = L.road(i*L.LENGTH/160) end
    local function clear(x,z)
        local best = 1e9
        for _,p in ipairs(near) do best = math.min(best,(p.x-x)^2+(p.z-z)^2) end
        return math.sqrt(best)
    end
    local xs,zs = {},{}
    for i=-16,16 do xs[#xs+1] = .30*i*(9+math.abs(i)*.5) end
    for i=0,8 do zs[#zs+1] = 9+i*2.7 end
    for i=1,11 do zs[#zs+1] = 30.6+i*5.8 end
    local grid = {}
    for i,x in ipairs(xs) do
        grid[i] = {}
        for j,z in ipairs(zs) do
            local gap = clip((clear(x,z)-1.4)/6)
            grid[i][j] = vec(x,L.floor(z)-.05+gap*(random:uniform(-.2,1.1)+.0011*x*x),z)
        end
    end
    for i=1,#xs-1 do
        for j=1,#zs-1 do
            local shade = random:uniform(.91,1.08)
            m:quad({grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]},{.17*shade,.245*shade,.255*shade},"cloth",{3,3},nil,64)
        end
    end
    for i=0,219 do
        local a,da = L.road(i*L.LENGTH/220)
        local b,db = L.road((i+1)*L.LENGTH/220)
        local sa,sb = norm(cross(da,Y)),norm(cross(db,Y))
        m:quad({a+sa*.98,a-sa*.98,b-sb*.98,b+sb*.98},"646473","grain",{2,1},nil,65)
    end
    for i=1,420 do
        local x,z = random:uniform(-46,46),random:uniform(12,88)
        if clear(x,z)>1.9+.012*z then
            local h = random:uniform(1.3,2.7)
            local c = random:choice{{.13,.205,.215},{.115,.18,.205},{.15,.225,.215}}
            local y = L.floor(z)-.1
            m:lathe({x,y,z},{{0,h*.34},{h*.5,h*.19},{h*.42,h*.25},{h,0}},c,"cloth",6,.3,64,{2,1},nil,nil,random:uniform(0,6))
        end
    end
    for i=1,230 do
        local x,z = random:uniform(-13,13),random:uniform(12.5,40)
        if clear(x,z)>1.35 then
            local h = random:uniform(.45,1.5)
            local y = L.floor(z)-.12
            m:lathe({x,y,z},{{0,h*.36},{h*.46,h*.20},{h*.40,h*.27},{h,0}},random:choice{{.125,.20,.205},{.11,.175,.195},{.15,.225,.205}},"cloth",6,.3,64,{2,1},nil,nil,random:uniform(0,6))
        end
    end
    for i=1,64 do
        local x,z = random:uniform(-15,15),random:uniform(6.4,11.5)
        local h = random:uniform(4.6,7.2)
        fir(m,x,-3.1-1.05*(z-6.4)-h*.62+random:uniform(-.6,.4),z,h,h*.22,greens[random:integers(1,5)],random,4)
    end
end

--- Ridges behind ridges. Each has its own colour, so the air between them shows.
local function ridges(m)
    local random = rng(6108)
    local rows = {
        {52,34,140,4.0,3.4,{.155,.215,.27}},
        {66,20,150,6.4,4.2,{.215,.275,.36}},
        {80,0,160,9.4,5.0,{.30,.355,.47}},
        {93,0,170,12.5,5.6,{.40,.43,.565}}
    }
    for k,row in ipairs(rows) do
        local D,open,span,high,rough,c = table.unpack(row)
        local crest = {}
        local count = 74
        for i=0,count do
            local a = (i/count*2-1)*span
            local gap = open>0 and ease(math.abs(a+4),open*.45,open*1.35) or .72+.28*ease(math.abs(a-1.5),2,16)
            local bump = sin(a*.11+k*1.9)*.55+sin(a*.27+k*4.1)*.32+random:uniform(-.22,.22)
            crest[i+1] = {a,(-13+(high+13+rough*bump)*gap)}
        end
        for i=1,count do
            local a,b = crest[i],crest[i+1]
            local function at(e,u)
                local t = rad(e[1])
                local r = D-(1-u)*(D*.13)
                return vec(r*sin(t),mix(-16,e[2],u),r*cos(t))
            end
            for j=0,2 do
                local u,v = (j/3)^.8,((j+1)/3)^.8
                local s = random:uniform(.90,1.10)
                m:quad({at(a,u),at(b,u),at(b,v),at(a,v)},{c[1]*s,c[2]*s,c[3]*s},"plaster",{1,1},nil,66)
            end
        end
    end
end

local function sky(m)
    m:lathe({0,0,0},{{-40,96},{0,104},{44,88},{78,46},{96,0}},"ffffff","grain",40,.9,61)
end

--- The whole lookout except for the board, which moves at night.
function L.night(m)
    sky(m)
    ridges(m)
    valley(m)
    woods(m)
    ground(m)
    rail(m)
    tree(m)
    needles(m)
    hook(m)
end

function L.build(m)
    L.night(m)
    L.board(m)
end

--- What is behind Marv when he fires, seen from low down. A few far tops and nothing above him.
function L.above(m)
    sky(m)
    ridges(m)
    local random = rng(6109)
    for i=0,15 do
        fir(m,-15+2*i+random:uniform(-.7,.7),-.1,random:uniform(-19,-13),random:uniform(5.2,8.4),random:uniform(1.1,1.6),greens[random:integers(1,5)],random)
    end
end

return L
