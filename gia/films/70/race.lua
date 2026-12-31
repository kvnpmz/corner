local d=require("house.drawing")
local dog=require("daisy")
local r=require("sprint")
local race={}
local ivory,coal,red,gold="ffe6ac","19182a","ce3c26","f5b650"
local origin,forward=vec(-2,0,-.54),ry(62)

function race.maps(t)
    local line=d.page(840,204,"b73924")
    line:fit("START",{130,7,710,187},"ffedbc")
    for i=0,3 do
        for j=0,3 do
            local x=(i<2 and 0 or 636)+i*51
            line:rectangle({x,j*51,x+51,j*51+51},(i+j)%2==1 and coal or ivory)
        end
    end
    t.start=line:grain(9)
    local sky=d.page(512,768,"194464")
    local brush=rng(7057)
    local function dusk(v,b)
        return string.format("%02x%02x%02x",math.floor((34+196*v)*b),math.floor((59+104*v)*b),math.floor((96+20*v)*b))
    end
    for i=0,767,3 do
        local v=ease(i,0,675)
        sky:rectangle({0,i,511,i+3},dusk(v,1))
    end
    for i=1,805 do
        local x,y=brush:uniform(-170,510),brush:uniform(0,768)
        local v=ease(y+brush:uniform(-27,27),0,675)
        local c=dusk(v,brush:uniform(.951,1.045))
        sky:line({x,y,x+brush:uniform(40,182),y-brush:uniform(2,9)},c,math.floor(brush:uniform(2,11)))
    end
    t.evening=sky:grain(5)
end

function race.track(m,street)
    m:at(origin,forward,function(m)
        if not street then
            m:quad({{-4,0,3},{4,0,3},{4,0,-15},{-4,0,-15}},"ffffff","paves",{4,9})
        end
        for i=-1,1 do
            m:box({.211+i*.428,.001,-.7},{.017,.004,2.9},ivory,"plaster")
        end
        m:box({.211,.003,.296},{2,.003,.032},ivory,"plaster")
        m:box({.211,.003,.567},{2,.003,.014},ivory,"plaster")
        m:at({.211,.006,.435},rx(-90),function(m) m:hang("start",.856,.234,O) end)
    end)
end

function race.shade()
    local function shade(x,z,w,l)
        return d.shadow(origin+forward*vec(x,0,z),{w,l},.72,62)
    end
    return {shade(.425,.013,.184,.282),shade(.339,.238,.071,.087),shade(.511,.238,.071,.087)}
end

function race.runners(m,f)
    m:at(origin+forward*vec(.425,0,.094),forward,function(m)
        if f<r.pop then return dog.ready(m,f-r.line) end
        local t=f-r.gone
        for i=1,7 do
            local u=(t+i*.7)/15
            local radius=.078*(1-u)
            m:ball({.125*sin(i*2.17),.013+u*.151+.025*cos(4*i),.085+.11*sin(4*i)-u*.17},
                {radius*1.57,radius,.076*(1-u)},i%2==1 and "d99863" or "f3ca96","grain",7,.32)
        end
        if t<=3 then
            for j=1,4 do
                local a=vec(.053*(j-2.5),.048+.058*j,.04+t*.23)
                m:tube({a,a+Z*.22,a+Z*.93},{.001,.011,.002},j%2==1 and "ffba42" or "ffe698","grain",6,.52,-1)
            end
        end
    end)
end

function race.sky(m)
    m:hang("evening",.75,1.125,{0,1.08,-.44})
    m:tube({{.006,.41,0},{.006,.934,0}},.017,coal,"metal",10)
    m:box({.006,.897,0},{.202,.082,.051},coal,"elm")
    m:box({.006,.897,.024},{.197,.074,.008},gold,"metal")
    m:box({.006,.897,.029},{.189,.067,.008},coal,"grain")
    for row=0,1 do
        for col=-5,5 do
            m:box({.006+.017*col,.847-.017*row,.015},{.017,.017,.006},(row+col)%2==0 and ivory or coal)
        end
    end
    m:box({.006,.95,0},{.042,.052,.042},"3b3a4c","metal")
    m:tube({{.006,.967,-.023},{.006,.967,.024}},.019,gold,"metal")
    m:tube({{.006,.967,.022},{.006,.967,.027}},.011,coal,"metal")
end

--- A freestanding track starter points into an empty painted sky. Only the lamps, flash and recoil move.
local fire=d.pistol(r.pop,.83)
function race.angle(f)
    return keys(f-r.pop,{{-16,54},{-7,68},{-2,66},{0,66},{2,77},{7,67}})
end
function race.starter(m,f)
    local t=f-r.pop
    local R=rz(race.angle(f))
    local grip=vec(-.072,.013,0)
    m:at(vec(.006,.967,0)-R*grip,R,function(m)
        fire(m,f)
        m:box({.041,.116,0},{.121,.034,.037},red,"grain")
        m:box({.063,.117,0},{.012,.036,.038},gold,"metal")
        m:box({.096,.117,0},{.012,.036,.038},"f06420","grain")
    end)
    for j=-1,1 do
        local x=.006+.057*j
        m:tube({{x,.897,.03},{x,.897,.041}},.027,"4a3940","metal",10)
        local on=t>=0 or (j<0 or (j==0 and t>=-9))
        local c=t>=0 and "65ff9f" or (j<0 and "ff3422" or "ffb225")
        m:ball({x,.897,.041},{.021,.021,.009},on and c or "36414c","grain",12,.55,on and -1 or 0)
        m:ball({x-.005,.905,.049},.0043,on and "fff3c4" or "6c6a70","grain",7,.5,-1)
    end
end

--- Shoulder webbing, the lap return and a red release button lie on top of the ruff.
local function strap(m,path,w)
    for i=1,#path-1 do
        local a,b=path[i],path[i+1]
        local u=norm(cross(Z,b-(path[i-1] or a)))
        local v=norm(cross(Z,(path[i+2] or b)-a))
        for _,piece in ipairs{{-.5,-.44,"776677"},{-.44,.42,"171a30"},{.42,.47,"514958"},{.47,.5,"111124"}} do
            local l,h=w*piece[1],w*piece[2]
            m:quad({a+u*l,b+v*l,b+v*h,a+u*h},piece[3],"cloth")
        end
    end
end

function race.belt(m,f)
    local spring=keys(f-r.click,{{-1,.012},{0,0},{3,.006},{6,0}})
    m:at({-.37,0,0},function(m)
        local latch=vec(.146,.554+spring,.099)
        strap(m,{vec(-.272,1.069,-.358),vec(-.204,.88,-.032),vec(-.147,.791,.049),
            vec(-.076,.737,.089),vec(.028,.655,.089),latch},.067)
        strap(m,{vec(-.257,.445,-.184),vec(-.153,.491,.08),vec(-.082,.501,.133),vec(.063,.512,.131),latch},.057)
        m:at(latch,rz(-42),function(m)
            m:box({.063,0,-.14},{.056,.069,.314},coal,"cloth")
            m:box({-.019,0,0},{.081,.084,.024},"c2b8a5","metal")
            m:box({0,0,.009},{.076,.081,.026},coal,"grain")
            m:box({.007,0,.023},{.043,.054,.009},"f22e1a","grain")
            m:box({.008,.023,.028},{.036,.004,.002},"ff997c")
        end)
    end)
end
return race
