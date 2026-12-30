local d = require("house.drawing")
local prop = {STICKER={.142,.098}}
local tau = 2*math.pi

--- Letters as a marker or a wide brush would draw them, in a box from 0 to 1.
local strokes = {
    G={{{.88,.24},{.72,.07},{.46,.02},{.20,.14},{.06,.46},{.14,.80},{.42,.97},{.72,.92},{.90,.72},{.90,.55},{.58,.55}}},
    U={{{.08,.02},{.07,.60},{.20,.90},{.48,.98},{.77,.89},{.90,.60},{.91,.02}}},
    S={{{.86,.17},{.62,.03},{.32,.04},{.11,.20},{.19,.40},{.50,.50},{.80,.61},{.89,.80},{.68,.96},{.34,.98},{.08,.83}}},
    H={{{.10,.01},{.09,.99}},{{.90,.02},{.91,.98}},{{.10,.50},{.90,.48}}},
    I={{{.50,.01},{.49,.99}}}
}

--- Round a drawn stroke between its corner points.
local function bend(points)
    if #points<3 then return points end
    local out = {}
    for i=1,#points-1 do
        local a,b,c,e = points[math.max(1,i-1)],points[i],points[i+1],points[math.min(#points,i+2)]
        for j=0,7 do
            local t = j/8
            local row = {}
            for k=1,2 do
                row[k] = .5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t^3)
            end
            out[#out+1] = row
        end
    end
    out[#out+1] = points[#points]
    return out
end

local function dab(p,x,y,r,ink)
    p:ellipse({x-r,y-r,x+r,y+r},ink)
end

--- Draw a word with a round nib. An exclamation mark keeps its dot apart.
function prop.letter(p,word,box,ink,width,space)
    local x0,y0,x1,y1 = table.unpack(box)
    local n = #word
    local narrow = {I=.34,["!"]=.30,[" "]=.42}
    local total = 0
    for i=1,n do total = total+(narrow[word:sub(i,i)] or 1) end
    local gap = space or .2
    local unit = (x1-x0)/(total+gap*(n-1))
    local x = x0
    for i=1,n do
        local c = word:sub(i,i)
        local w = unit*(narrow[c] or 1)
        if c=="!" then
            for j=0,60 do dab(p,x+w*.5,y0+(y1-y0)*.66*j/60,width*(.62-.004*j),ink) end
            dab(p,x+w*.5,y1-width*.5,width*.62,ink)
        elseif c~=" " then
            for _,stroke in ipairs(strokes[c]) do
                local path = bend(stroke)
                for j=1,#path-1 do
                    local a,b = path[j],path[j+1]
                    local dx,dy = w*(b[1]-a[1]),(y1-y0)*(b[2]-a[2])
                    local steps = math.max(2,math.ceil(math.sqrt(dx*dx+dy*dy)/(width*.09)))
                    for s=0,steps-1 do
                        local t = s/steps
                        local px,py = x+w*a[1]+dx*t,y0+(y1-y0)*a[2]+dy*t
                        dab(p,px,py,width*(.5+.022*sin(px*.021+py*.013)),ink)
                    end
                end
                dab(p,x+w*path[#path][1],y0+(y1-y0)*path[#path][2],width*.5,ink)
            end
        end
        x = x+w+unit*gap
    end
end

--- The name sticker, the phone's message and the banner over the street.
function prop.maps(maps)
    local s = d.page(640,440,"c3202a")
    s:rounded_rectangle({5,5,634,434},34,nil,"8f141d",8)
    s:text("HELLO",320,53,"fff8ec",82)
    s:text("MY NAME IS",320,111,"fff8ec",37)
    s:rectangle({22,142,617,398},"fdf9ee")
    prop.letter(s,"GUS",{104,176,536,366},"15131c",50,.24)
    maps.sticker = s:image()
    local b = d.page(320,220,"efe9d8")
    b:rectangle({6,6,313,213},nil,"d3c9b0",3)
    for i=0,5 do b:line({20+i*56,10,-30+i*56,210},"e2dac4",3) end
    maps.backing = b:grain(4)
    local p = d.page(680,1400,"241447")
    for i=0,13 do p:rectangle({0,i*100,679,i*100+100},i<7 and "2a1650" or "221243") end
    local confetti = {"ff5d8f","ffd257","5fe0c8","7aa7ff","ff9b4a"}
    local random = rng(626)
    for i=1,96 do
        local x,y = random:uniform(16,664),random:uniform(150,1380)
        if y<330 or y>1050 or x<50 or x>630 then
            local w,h = random:uniform(9,17),random:uniform(14,26)
            p:polygon({{x-w,y-h*.4},{x+w*.3,y-h},{x+w,y+h*.4},{x-w*.3,y+h}},confetti[i%5+1])
        end
    end
    p:status("fff4dc","11:52")
    p:rounded_rectangle({28,366,652,1040},56,"fff3d8")
    p:fit("GOONERS",{70,398,610,500},"241447")
    p:fit("ANONYMOUS",{70,506,610,596},"241447")
    p:line({110,626,570,626},"d9345f",8)
    p:fit("HAPPY",{92,652,588,790},"d9345f")
    p:fit("6 YEARS!",{58,806,622,1006},"d9345f")
    maps.happy = p:image()
    local t = d.page(484,144,"0f3b3a")
    for i=0,7 do t:rectangle({0,i*18,483,i*18+9},"134645") end
    for i=0,24 do t:line({26+i*18,112,26+i*18,i%4==0 and 92 or 102},"7fe3cf",3) end
    t:rectangle({322,84,329,124},"ff7a48")
    t:fit("88.1 FM",{70,14,414,80},"bff7e8")
    maps.tuner = t:image()
    local n = d.page(1600,500,"f6ecd2")
    for i=0,24 do n:line({0,i*21+4,1599,i*21+9},"efe3c4",3) end
    n:rectangle({10,10,1589,489},nil,"d8c69b",7)
    prop.letter(n,"HI GUS!",{110,92,1490,408},"c2212b",92,.20)
    maps.banner = n:noise(rng(6210),.045)
end

--- The lit strip of the car radio, over the coupe's own display.
function prop.tuner(m)
    m:at({0,.746,.4172},ry(180),function(m) m:hang("tuner",.121,.036,{0,0,0},false,70) end)
end

--- Where the car telephone lives, under the radio. The handset hangs with its back to the men.
prop.CRADLE = vec(0,.548,.440)

function prop.cradle(m)
    m:part("cradle",function(m)
        m:box({0,.548,.460},{.070,.196,.010},"1c1b24","grain")
        for _,y in ipairs{.636,.460} do
            m:box({0,y,.447},{.056,.012,.030},"2f3040","metal")
            for _,k in ipairs{-1,1} do m:box({k*.031,y,.436},{.007,.016,.046},"c9a15a","metal") end
        end
        m:ball({.026,.452,.4545},{.004,.004,.003},"ff5a3c","flat",7,.5,-1)
    end)
end

function prop.phone(m,lit)
    m:box({0,0,0},{.078,.162,.010},"171725","metal",4)
    m:box({0,0,-.004},{.080,.164,.006},"4b3d6b","metal",3)
    m:box({-.020,.054,-.009},{.028,.030,.005},"20202e","metal")
    for i=-1,1,2 do m:ball({-.020,.054+.007*i,-.012},{.0055,.0055,.002},"0a1020","grain",8) end
    m:hang("happy",.071,.148,{0,0,.00565},false,63)
end

--- A heavy car telephone. The ear is at the top and the mouth at the bottom, both facing +Z.
function prop.handset(m)
    m:part("handset",function(m)
        m:tube({{0,-.080,-.010},{0,-.052,-.019},{0,0,-.023},{0,.052,-.019},{0,.080,-.010}},{.017,.0185,.0175,.0185,.017},"2a2b38","grain",10,.6)
        for _,y in ipairs{-.079,.079} do
            m:tube({{0,y,-.020},{0,y,.004},{0,y*1.01,.011}},{.022,.026,.023},"232430","grain",14,.6)
            m:tube({{0,y*1.01,.0105},{0,y*1.01,.0125}},.018,"3a3b4a","grain",12)
        end
        m:box({0,0,-.0393},{.014,.044,.0026},"c4553f","grain")
    end)
end

function prop.cord(m,a,b,sag)
    local list = {}
    local n = 60
    for i=0,n do
        local t = i/n
        local at = mix(a,b,t)+vec(0,-sag*4*t*(1-t),0)
        list[#list+1] = at+vec(.0075*cos(t*13*tau),.0075*sin(t*13*tau),0)
    end
    m:tube(list,.0024,"2a2b38","grain",5,.5)
end

--- Eyepieces at Z = 0, front lenses towards +Z.
function prop.binoculars(m)
    m:part("binoculars",function(m)
        for _,k in ipairs{-1,1} do
            m:tube({{k*.033,0,0},{k*.033,0,.016},{k*.034,0,.018},{k*.035,0,.052}},{.0165,.0165,.0205,.0215},"24242f","grain",14,.55)
            m:tube({{k*.035,0,.050},{k*.040,-.002,.066},{k*.042,-.002,.128}},{.022,.027,.030},"2b2b38","rib",14,.55)
            m:tube({{k*.042,-.002,.126},{k*.042,-.002,.136}},.0315,"c18a3c","metal",14,.7)
            m:tube({{k*.042,-.002,.135},{k*.042,-.002,.1365}},.026,"3e5a86","grain",14,.8)
        end
        m:box({0,.006,.046},{.044,.012,.040},"30303d","grain")
        m:tube({{0,.012,.030},{0,.012,.064}},.0075,"c18a3c","metal",10,.6)
    end)
end

--- Draw the sticker flat, or over a surface whose Z the depth function gives.
function prop.sticker(m,depth)
    local w,h = prop.STICKER[1],prop.STICKER[2]
    local nx,ny = 10,6
    local function at(i,j,back)
        local x,y = (i/nx-.5)*w,(j/ny-.5)*h
        return vec(x,y,(depth and depth(x,y) or 0)-back)
    end
    for j=0,ny-1 do
        for i=0,nx-1 do
            local u,v,s,t = i/nx,(i+1)/nx,j/ny,(j+1)/ny
            m:quad({at(i,j,0),at(i+1,j,0),at(i+1,j+1,0),at(i,j+1,0)},"ffffff","sticker",nil,nil,65,{{u,s},{v,s},{v,t},{u,t}})
            m:quad({at(i+1,j,.0009),at(i,j,.0009),at(i,j+1,.0009),at(i+1,j+1,.0009)},"ffffff","backing",nil,nil,66,{{1-v,s},{1-u,s},{1-u,t},{1-v,t}})
        end
    end
end

--- The paper on the back of the sticker. The free part has come away from the left as we see it and
--- runs from the last stuck point to the fingers that pull it.
function prop.liner(m,free,hand)
    local w,h = prop.STICKER[1],prop.STICKER[2]
    local n = 12
    local edge = -w/2+free*w
    local points = {}
    if free<1 then points[1],points[2] = {vec(w/2,0,-.0012),0},{vec(edge,0,-.0012),0} end
    if free>0 and hand then
        local from = free<1 and vec(edge,0,-.0012) or hand+vec(.55*w,.10*h,.02)
        local lift = free<1 and vec(edge,0,-.055*free-.006) or hand+vec(.30*w,.02*h,-.030)
        for i=1,n do
            local t = i/n
            points[#points+1] = {from*((1-t)^2)+lift*(2*t*(1-t))+hand*(t*t),t}
        end
        if free>=1 then table.insert(points,1,{from,0}) end
    end
    local half = vec(0,h/2,0)
    for i=1,#points-1 do
        local a,b = points[i][1],points[i+1][1]
        local out = norm(cross(b-a,Y))*.0006
        m:quad({b-half,a-half,a+half,b+half},"f4efe2","cloth",nil,nil,66)
        m:quad({a-half+out,b-half+out,b+half+out,a+half+out},"ffffff","backing",nil,nil,66,{{0,0},{.1,0},{.1,1},{0,1}})
    end
end

function prop.banner(m,f)
    local w,h = 3.05,.95
    local n = 14
    local function z(u) return .05*sin(u*7+f*.055)+.028*sin(u*15-f*.08) end
    local function y(u) return -.16*(1-(2*u-1)^2) end
    for i=0,n-1 do
        local u,v = i/n,(i+1)/n
        local a,b = (u-.5)*w,(v-.5)*w
        m:quad({{b,-h/2+y(v),z(v)},{a,-h/2+y(u),z(u)},{a,h/2+y(u),z(u)*.35},{b,h/2+y(v),z(v)*.35}},"ffffff","banner",nil,nil,67,{{1-v,0},{1-u,0},{1-u,1},{1-v,1}})
    end
    for _,k in ipairs{-1,1} do
        for _,e in ipairs{-1,1} do
            m:tube({{k*w/2,e*h*.47,0},{k*(w/2+.9),e*h*.30+.12,0},{k*(w/2+3.3),.55,0}},.011,"b9a27a","cloth",5)
        end
    end
end

--- The headlight knob on the dash.
function prop.switch(m)
    m:part("switch",function(m)
        m:tube({{0,0,.014},{0,0,-.012}},.0055,"c9c2bb","metal",8,.7)
        m:at({0,0,.012},rx(-90),function(m) m:lathe({0,0,0},{{0,.018,.018},{.003,.018,.018},{.004,.012,.012}},"6d6470","metal",14,.6) end)
        m:ball({0,0,-.018},{.0098,.0098,.0095},"e7dccb","metal",14,.8)
    end)
end

function prop.suitcase(m)
    m:part("suitcase",function(m)
        m:box({0,0,0},{.50,.35,.17},"9a5430","twill",3)
        for _,k in ipairs{-1,1} do
            m:box({k*.145,0,0},{.035,.358,.178},"5a2c1c","grain",3)
            m:box({k*.145,.02,.091},{.045,.032,.006},"dca94c","metal")
            for _,y in ipairs{-1,1} do m:box({k*.236,y*.161,0},{.034,.034,.178},"dca94c","metal") end
        end
        m:box({0,-.004,.0865},{.13,.075,.004},"f3e3b7","grain")
        m:tube({{-.07,.176,0},{-.055,.208,0},{.055,.208,0},{.07,.176,0}},.011,"5a2c1c","grain",8)
    end)
end

function prop.sunhat(m)
    m:part("sunhat",function(m)
        m:lathe({0,0,0},{{0,.235,.225},{.006,.228,.218},{.012,.14,.135},{.030,.106,.102},{.085,.096,.092},{.108,.075,.07},{.114,0,0}},"f0cf7e","rib",26,.4)
        m:lathe({0,0,0},{{-.002,.0,.0},{-.002,.23,.22}},"d8b062","rib",26,.4)
        m:lathe({0,0,0},{{.020,.120,.116},{.028,.110,.106},{.050,.1045,.1005},{.052,.101,.097}},"d2383c","cloth",26,.4)
        m:ball({.105,.036,.03},{.012,.022,.026},"d2383c","cloth",8)
    end)
end

return prop
