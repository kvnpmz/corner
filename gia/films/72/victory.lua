local a=require("acting")
local d=require("house.drawing")
local final=require("final")
local v={}
local amber,gold,lemon,shine="b9580c","ffae17","ffda49","fff1a5"
local pivot=vec(-.148,1.201,.535)
local heel=vec(-.076,.012,0)
local muzzle=vec(.108,.1197,0)
local pistol=d.pistol("moment.pop",.89)

-- A hinged cup on the front rail. The grip turns with its brass socket.
local function plinth(m)
    m:lathe(O,{{-.089,.083},{-.084,.084},{-.079,.078},{-.074,.078},{-.069,.062},
        {-.066,.055},{-.042,.033},{-.028,.025},{-.025,.028},{-.02,.023},{-.016,.015},{0,.015}},
        "de8830","metal",24)
    m:lathe(O,{{-.079,.079},{-.076,.08},{-.073,.079}},lemon,"metal",24)
    m:lathe(O,{{-.064,.055},{-.045,.039},{-.033,.031}},"84283a","cloth",24)
    for _,s in ipairs{-1,1} do
        m:at({.024*s,-.064,.064},rz(28*s),function()
            m:box(O,{.021,.061,.002},"ce2940","cloth")
            m:box({.007*s,0,.001},{.002,.06,.001},lemon,"metal")
        end)
    end
    m:ball({0,-.044,.066},{.031,.031,.006},gold,"metal",24)
    m:ball({0,-.044,.07},{.027,.027,.005},"9c2630","grain",24)
    m:hang("first",.035,.035,{0,-.044,.076},false)
    m:ball(O,.023,"df9133","metal",16)
end
function v.gun(f)
    local kick=keys(f-final.pop,{{-10,0},{0,0},{2,1},{6,-.07},{9,0}})
    local r=rz(55+15*kick)
    return pivot-r*(heel+vec(.015*kick,0,0)),r
end
local function salute(m,f)
    m:at(pivot,plinth)
    local o,r=v.gun(f)
    m:at(o,r,function()
        pistol(m,f)
        m:box({-.076,.009,0},{.058,.019,.04},"a95c16","metal")
        m:box({-.076,.019,0},{.057,.005,.041},lemon,"metal")
        m:ball({-.076,.009,.019},{.012,.012,.005},lemon,"metal",12)
        for _,x in ipairs{.078,.091} do
            m:box({x,.121,0},{.006,.031,.026},gold,"metal")
        end
    end)
end

-- The points rise from a curved band. The two dark lenses stay clear below it.
local function crown(m)
    local points={{-.057,.051},{-.023,.029},{0,.069},{.023,.029},{.057,.051}}
    local function edge(x,y)
        return vec(x,y,.022-.012*(x/.057)^2)
    end
    local outline={}
    for i,p in ipairs(points) do
        local top=edge(p[1],p[2])
        outline[i]=top
        if i>1 then
            local u=points[i-1][1]
            local b=edge(.76*u,.008)
            local c=edge(.76*p[1],.008)
            m:quad({b,c,top,outline[i-1]},i%2==0 and gold or lemon,"metal",nil,nil,62)
        end
        if i%2==1 then
            m:ball(top,.0058,lemon,"metal",12,.5,62)
            m:ball(top+vec(-.001,.002,.004),.0023,shine,"metal",8,.6,60)
        end
    end
    m:tube(outline,.0015,shine,"metal",6,.4,62)
    m:box({0,.006,0},{.086,.018,.024},amber,"metal")
    for _,b in ipairs{{.006,.011,amber},{.008,.009,gold},{.002,.003,lemon},{.016,.003,lemon}} do
        local path={}
        for i=-5,5 do path[#path+1]=edge(.009*i,b[1]) end
        m:tube(path,b[2],b[3],"metal",8,.4,62)
    end
    for i=-2,2 do
        local p=edge(.017*i,.009)+vec(0,0,.010)
        if i==0 then
            m:at(p,rz(45),function()
                m:box(O,{.018,.018,.004},shine,"metal")
                m:box({0,0,.003},{.014,.014,.005},"c20e2e","metal")
                m:box({0,.004,.006},{.005,.004,.001},"ff99a0","metal")
            end)
        else
            m:ball(p,{.003,.003,.002},shine,"metal",10,.6,60)
        end
    end
end
local o,r=v.gun(final.pop)
local launch=o+r*muzzle
function v.prize(f)
    local pos,rot=a.phone(f)
    local seat=pos+rot*vec(0,.0835,0)
    if f<final.land then
        local u=(f-final.pop)/(final.land-final.pop)
        local p=mix(launch,seat,u)+vec(0,.615*u*(1-u),0)
        return p,rot*rz(29*(1-u)-20*sin(pi*u)),.18+.82*ease(u,0,.25)
    end
    local hop=ease(f,final.land,final.land+2)-ease(f,final.land+2,final.land+5)
    return seat+vec(0,.009*hop,0),rot*rz(-4*hop),1
end

-- Light foil follows the same launch, fans out and stalls before it falls.
local function confetti(m,f)
    local t=f-final.pop
    for i=1,68 do
        local age=t-i%4*.65
        if age>0 then
            local k=2.4*i
            local drift=1-math.exp(-age*.104)
            local side=i%3==0 and .13 or .445
            local p=launch+vec((side+.173*sin(k))*drift,
                (.064+.061*cos(k*3))*drift*3+.010*age-.00082*age*age,
                (.129*cos(k)-.248)*drift)+vec(.013*sin(t*.45+k),0,0)*drift
            if p.y>1.114 then
                local foil=({lemon,gold,shine})[i%3+1]
                m:at(p,rz(43*i+age*11)*ry(i*130+age*17)*rx(age*9),function()
                    m:box(O,{.005+.001*(i%4),.013+.003*(i%3),.0007},foil,"metal",1,62)
                end)
            end
        end
    end
end
function v.show(m,f,id)
    if id=="salute" then salute(m,f) end
    if f<=final.pop then return end
    if id=="salute" or id=="award" then confetti(m,f) end
    local p,rot,size=v.prize(f)
    m:at(p,rot*size,crown)
end
return v
