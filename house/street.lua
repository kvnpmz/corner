--- Dress the street with shop windows, signs and passing traffic.
local draw = require("house.drawing")
local street = {}
local shop = {"LA POSTE","LA PRESSE","CAFÉ LUC","PÂTISSERIE","MERCERIE","VIN & CIE","HÔTEL","LE FOUR","OPTICIEN"}
local paint = {"1e464b","244039","163e54","924928","414a3b","643142","203749","71342d","326658"}
local walls = {"d99867","ebca91","dfb3a0","bb7051","d6c298","db9867","e3d1ae","c58766","dfa674"}
local sides = {-1,1}

local function tint(c,amount)
    local function channel(v) return math.floor(clip(v+amount,0,255)) end
    return string.format("%02x%02x%02x",channel(c[1]),channel(c[2]),channel(c[3]))
end

--- Paint the shops, cobbles, shutters and reflections in the upper windows.
function street.textures(maps, third)
    local random = rng(316)
    for i,title in ipairs(shop) do
        local p = draw.page(384,56,paint[i])
        p:rectangle({2,2,381,53},nil,"dec089",2)
        p:text(i==3 and third or title,192,25,"ffe6af",31,nil,"mm","Aileron")
        maps["shop"..(i-1)] = p:image()
    end
    local stones = draw.page(512,512,"584843")
    for j=0,23 do
        for i=-1,15 do
            local x,y = i*32+16*(j%2),j*512//24
            local tone = random:normal(0,12)
            local c = {151+tone,129+tone,111+tone}
            stones:rounded_rectangle({x,y,x+31,y+20},4,tint(c,0),tint(c,-32))
            stones:line({x+3,y+1,x+28,y+1},tint(c,16))
        end
    end
    maps.setts = stones:noise(random,.083,false)
    for j,s in ipairs{"244841","773b29","263b43","425367"} do
        local p = draw.page(64,192,s)
        local c = col(s)*255
        p:rectangle({4,5,59,186},nil,tint(c,18),3)
        for i=10,183,7 do
            p:rectangle({8,i,55,i+2},tint(c,-18))
            p:line({8,i+3,55,i+3},tint(c,16))
        end
        maps["slats"..(j-1)] = p:image()
    end
    for i=0,3 do
        local p = draw.page(128,208,"354149")
        p:polygon({{0,20},{95,59},{96,71},{128,80},{128,169},{0,134}},"625951")
        for _,j in ipairs{8,44,80,116} do p:rectangle({j,83+j//3,j+19,123+j//3},"403a39") end
        if i%2==1 then p:rectangle({0,0,127,i*30},"cfaa71") end
        for _,j in ipairs{-7,59,120} do p:rectangle({j,0,j+10,207},"261e1b","a8815a") end
        for _,j in ipairs{1,47,144,206} do p:rectangle({0,j,127,j+5},"392b24","b2956f") end
        maps["window"..i] = p:image()
    end
end

local function wall(m,x,y,z,w,h,c,tex,tag,tile)
    m:quad({{x-w/2,y-h/2,z},{x+w/2,y-h/2,z},{x+w/2,y+h/2,z},{x-w/2,y+h/2,z}},c,tex or "grain",tile or {1,1},nil,tag or -11)
end

local function box(m,x,y,z,w,h,d,c,tex,n)
    m:box({x,y,z},{w,h,d},c,tex or "plaster",1.18,n or -11)
end

street.wall,street.box = wall,box

--- Build a masonry shopfront with independently angled shutters on every floor.
function street.building(m,i,random,far)
    local w = 8.02
    local rows = random:integers(3,6)
    local h = rows*2.98+3.2
    local shade,stone = paint[i+1],"ddbd95"
    box(m,0,h*.5,-1.51,w,h,3,walls[i+1])
    for _,y in ipairs{.36,3.17,h-.4,h} do box(m,0,y,.02,w,.21,.34,stone) end
    box(m,0,h+.505,-1.2,w+.1,.24,3.25,"994329","rib")
    box(m,2.3,h+.63,-1.15,.62,1.77,.66,"9c6343")
    box(m,2.3,h+1.51,-1.15,.76,.19,.81,"e8b389")
    for _,x in ipairs{-3.79,3.79} do box(m,x,h/2,.034,.39,h,.15,stone) end
    for row=0,rows-1 do
        local y = 4.72+2.98*row
        for k,x in ipairs{-2.53,0,2.53} do
            local j = k-1
            box(m,x,y,.048,1.39,2.24,.11,stone)
            wall(m,x,y,.114,1.12,2,"ffffff","window"..((j+i+row)%4))
            box(m,x,y-1.11,.12,1.6,.115,.32,"b49676")
            local sh = "slats"..(i%4)
            for _,sign in ipairs(sides) do
                m:at({x+.57*sign,y,.15},ry(-sign*random:choice{4,8,14,27,115}),function()
                    wall(m,sign*.265,0,0,.524,2,"ffffff",sh)
                end)
            end
            if (row==0 or (i+row+j)%3==1) and not far then
                box(m,x,y-1.125,.29,1.84,.13,.83,"ae835c")
                box(m,x,y-.342,.682,1.81,.065,.067,"3a2a24","metal")
                box(m,x,y-.879,.682,1.78,.034,.052,"3c2c26","metal")
                for a=-5,5 do box(m,x+a*.17,y-.72,.68,.032,.72,.034,"342825","metal") end
                if (j+row+i)%2==1 then
                    box(m,x,y-.53,.726,.72,.196,.29,"883627")
                    for _,a in ipairs{-.24,0,.22} do
                        m:ball({x+a,y-.355,.72},{.26,.21,.216},"49562a","grain",5,.34,-11)
                        m:ball({x+a,y-.27,.837},{.138,.125,.109},"ce3b31","grain",5,.34,-11)
                    end
                end
            end
        end
    end
    for k,x in ipairs{-2.56,-1.28,0,1.28,2.56} do
        local j = k-1
        wall(m,x,1.45,.041,1.26,2.37,"ebe9ee","window"..(j%4))
        box(m,x-.625,1.4,.089,.115,2.64,.14,shade)
        if j~=2 then box(m,x,.316,.091,1.23,.62,.157,shade) end
    end
    box(m,0,2.881,.141,7.5,.69,.273,shade)
    wall(m,0,2.87,.288,4.71,.665,"ffffff","shop"..i)
    if i%2==0 and i~=2 then
        for j=0,21 do
            local x,c = (j-10.5)*.33,j%2==0 and shade or "ffda95"
            m:at({x,2.432,.817},rx(13),function() box(m,0,0,0,.331,.038,1.52,c,"cloth") end)
            box(m,x,2.189,1.55,.331,.217,.041,c,"cloth")
        end
    end
    if not far then
        for _,x in ipairs{-3.36,3.36} do
            box(m,x,1.8,.43,.06,.08,.71,"362421")
            box(m,x,2.08,.7,.265,.46,.257,"fbd083")
            for _,y in ipairs{1.86,2.33} do box(m,x,y,.7,.34,.096,.318,"302529") end
            for _,s in ipairs(sides) do box(m,x+.12*s,2.08,.83,.034,.43,.04,"42291d") end
        end
    end
end

--- Grow a potted bouquet from one seeded stream.
function street.bouquet(m,pos,random,hue,size,detail)
    m:at(pos,identity()*(size or .38),function()
        m:tube({{0,0,0},{0,.81,0},{0,.9,0}},{.29,.4,.416},"985237","plaster",8,.34,-11)
        m:tube({{0,.77,0},{0,.9,0}},.435,"dc7751","plaster",8,.37,-11)
        local leaves = {"294c27","648536","496129"}
        for j=0,(detail or 8)-1 do
            local a,h,d = 2.4*j,random:uniform(1.08,1.78),.31+.28*math.cos(1.3*j)
            local top = vec(d*math.sin(a),h,d*math.cos(a))
            m:tube({{0,.75,0},top*.85,top},{.065,.095,.038},"567133","grain",4,.15,-11,nil,nil,false)
            m:ball(top*.83,{.244,.21,.214},leaves[j%3+1],"grain",5,.37,-11)
            m:ball(top,{.185,.173,.18},col(hue or "e32a36")*random:uniform(.78,1.31),"cloth",6,.4,-11)
            m:ball(top+{0,.105,-.091},.078,"ffb735","grain",5,.4,-11)
        end
    end)
end

--- Park a van or a car with its nose pointing along local Z.
function street.car(m,pos,colour,van)
    m:at(pos,function()
        local l = van and 4.54 or 3.52
        box(m,0,.613,0,1.72,.67,l,colour,"metal")
        box(m,0,.422,l*.5,1.75,.16,.162,"363539","metal")
        box(m,0,.709,l*.5,.77,.191,.042,"2d2829")
        for _,s in ipairs(sides) do
            box(m,s*.638,.741,l*.5,.351,.179,.041,"ffe3b1")
            for _,a in ipairs(sides) do
                m:tube({{s*.68,.323,a*l*.308},{s*.892,.323,a*l*.308}},.317,"231f21","rib",10,.32,-11)
                m:tube({{s*.891,.323,a*l*.308},{s*.912,.323,a*l*.308}},.174,"aaa6a1","metal",8,.45,-11)
            end
            box(m,s*.89,1.067,.843,.209,.17,.161,colour)
        end
        if van then
            box(m,0,1.489,-.51,1.744,1.281,3.64,colour)
            box(m,0,1.361,1.354,1.607,.782,.82,"38424b","metal")
            box(m,0,1.842,1.19,1.685,.174,1.261,colour)
        else
            box(m,0,1.153,-.23,1.52,.534,2.27,"3e464e","metal")
            box(m,0,1.431,-.23,1.53,.102,2.24,colour)
            for _,s in ipairs(sides) do
                for _,z in ipairs{-1.315,-.38,.856} do box(m,s*.75,1.208,z,.095,.453,.09,colour) end
            end
        end
        box(m,0,.021,0,1.84,.015,l,"443432")
    end)
end

return street
