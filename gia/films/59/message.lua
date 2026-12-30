--- What the keypad's camera records and how it looks on the little screen.
local d = require("house.drawing")
local prop = require("things")
local message = {}
local sides = {-1,1}

local mesh = {}
for _,name in ipairs{"box","ball","tube","quad","lathe"} do
    mesh[name] = function(_,...) return gia("mesh",name,...) end
end
function mesh:part(_,draw) draw(self) end

--- Photograph this morning's Marv in his reading glasses with his mouth open by a given amount.
local function photo(jaw,clear)
    local p = d.perform({y=.96,seat=0,bx=8,pitch=-4,yaw=-3,jaw=jaw,brow=.10,smile=.04,rx=-.26,ry=.92,lx=.26,ly=.92},0)
    local values = {}
    for key,value in pairs(p) do if key~="P" and key~="R" then values[key] = value end end
    gia("portrait","start","M",values)
    gia("mesh","push",p.H,p.R.head)
    prop.glasses(mesh)
    gia("mesh","pop")
    local aim = p.H+vec(.030,-.035,0)
    return gia("portrait","finish",aim+vec(0,.045,.80),aim,31,clear,352)
end

function message.maps(maps)
    for i,jaw in ipairs{0,.32,.72} do
        local p = d.page(480,352,"f2cf8c")
        p:paste(photo(jaw,{.949,.812,.549}),30,0)
        p:rectangle({330,0,480,300},"fff3c6")
        p:rectangle({330,0,480,120},"d9f0f7")
        for _,x in ipairs{330,398,470} do p:rectangle({x-5,0,x+5,304},"8a6a48") end
        for _,y in ipairs{70,150,226,300} do p:rectangle({326,y-4,480,y+4},"8a6a48") end
        p:rectangle({0,0,480,38},"1a130f")
        p:polygon({{14,9},{14,29},{31,19}},"ffd46a")
        p:text("8:05 AM",44,19,"fff3d0",27,nil,"lm")
        maps["tiny"..i] = p:grain(4,.02)
    end
    for name,v in pairs{play={"8:05 AM","ffd46a","TODAY"},rec={"1:04 AM","ff4030","REC"},off={"1:04 AM","2a2230","SAVED"}} do
        local p = d.page(720,96,"0b0d13")
        if name=="play" then p:polygon({{46,24},{46,74},{90,49}},v[2]) else p:ellipse({44,25,92,73},v[2]) end
        p:text(v[3],112,49,"fff3d0",50,nil,"lm")
        p:text(v[1],676,49,"fff3d0",50,nil,"rm")
        maps["bar_"..name] = p:grain(4,.015)
    end
end

--- Frame the picture as if we were looking at the keypad's own screen.
function message.bezel(m,lens,bar)
    local eye,aim,fov = lens[1],lens[2],lens[3]
    local look = norm(aim-eye)
    local right = norm(cross(look,vec(0,1,0)))
    local up = cross(right,look)
    local turn = mat{{right[1],up[1],-look[1]},{right[2],up[2],-look[2]},{right[3],up[3],-look[3]}}
    local far = .20
    local h = far*math.tan(fov*pi/360)
    local w = h*.5625
    m:at(eye+look*far,turn,function()
        local ink = "0b0d13"
        local side,top,foot = .040*w,.075*h*2,.022*h*2
        local l,r,t,b = -w+side,w-side,h-top,-h+foot
        local function sheet(x0,y0,x1,y1) m:quad({{x0,y0,0},{x1,y0,0},{x1,y1,0},{x0,y1,0}},ink,"grain",{1,1},nil,-1) end
        sheet(-w*1.1,-h*1.1,l,h*1.1)
        sheet(r,-h*1.1,w*1.1,h*1.1)
        sheet(l,-h*1.1,r,b)
        sheet(l,t,r,h*1.1)
        local round = .11*w
        for _,sx in ipairs(sides) do for _,sy in ipairs(sides) do
            local cx,cy = sx>0 and r or l,sy>0 and t or b
            for i=0,5 do
                local a,c = pi/2*i/6,pi/2*(i+1)/6
                local function edge(q) return {cx-sx*round*(1-sin(q)),cy-sy*round*(1-cos(q)),0} end
                local p1,p2 = edge(a),edge(c)
                if sx*sy>0 then p1,p2 = p2,p1 end
                m:quad({{cx,cy,0},p1,p2,{cx,cy,0}},ink,"grain",{1,1},nil,-1)
                m:quad({{cx,cy,0},p2,p1,{cx,cy,0}},ink,"grain",{1,1},nil,-1)
            end
        end end
        m:hang(bar,2*(w-side*1.6),2*(w-side*1.6)*96/720,{0,h-top*.52,.0004},false,-1)
    end)
end

return message
