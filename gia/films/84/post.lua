local d=require("house.drawing")
local post={}
local brass,ivory,pine,ink,jade,tomato="d7a053","ffe6ad","28474b","112437","4a7c74","c54325"
local function light(m,x,y,z)
    m:box({x,y,z},{.14,.43,.096},ink,"metal")
    m:box({x,y,z+.052},{.087,.366,.038},"ffcf89","grain",1,-1)
    for _,s in ipairs{-1,1} do m:box({x,y+s*.17,z+.084},{.14,.037,.086},brass,"metal") end
end
local function building(m,j)
    local hue=({"ae613f","d39862","c68460","9c6455","ca9c6d"})[1+j%5]
    m:box({0,3,-1.2},{3.53,8,2.31},hue,"plaster",3)
    m:box({0,.254,0},{3.54,.419,.13},"594a48","plaster")
    for y=0,3 do
        local h=.57+1.65*y
        m:box({0,h-.142,0},{3.55,.102,.192},"dab07b","plaster")
        for _,x in ipairs{-1.132,0,1.132} do
            m:box({x,h+.604,.012},{.818,1.291,.117},"724338","elm")
            m:box({x,h+.621,.081},{.69,1.12,.047},(x+y+j)%3<.7 and "dfac67" or "304256","metal")
            m:box({x,h+.616,.115},{.054,1.18,.035},"403138","elm")
            m:box({x,h+.84,.117},{.702,.052,.036},"403138","elm")
            m:box({x,h-.025,.109},{.913,.127,.282},"ebc481","plaster")
            if y==1 then
                m:box({x,h+.421,.337},{1.098,.064,.072},ink,"metal")
                for k=-3,3 do m:box({x+.155*k,h+.2,.332},{.026,.421,.025},ink,"metal") end
            end
        end
    end
    for j=-4,4 do
        local col=j%2==0 and "f3c884" or "923623"
        m:box({j*.37,2.096,.469},{.373,.06,1.03},col,"grain",1,0,nil,rx(18))
        m:box({j*.37,1.848,.95},{.373,.187,.038},col)
    end
end
function post.gate(m)
    m:box({0,-.136,-3},{20,.252,14},"615660","plaster",3.2)
    m:box({0,-.081,.33},{8,.16,2.109},"b39064","plaster")
    m:box({0,.009,-.51},{4,.028,.14},"c49351","metal")
    for j=-2,3 do
        m:at({j*3.54-1.3,0,-6.203+.24*(j%2)},function() building(m,j) end)
    end
    for _,s in ipairs{-1,1} do
        m:box({s*1.514,1.647,-.412},{1.448,3.416,.331},pine,"plaster")
        m:box({s*.83,1.656,-.421},{.141,3.374,.436},ink,"elm")
        m:box({s*.835,1.626,-.196},{.052,3.342,.031},brass,"metal")
        m:box({s*1.158,.541,-.197},{.69,1.09,.157},jade,"elm")
        light(m,s*1.027,1.701,-.228)
        m:box({s*1.28,1.095,-.126},{.98,.066,.172},brass,"metal")
    end
    m:box({0,2.538,-.431},{2.2,.38,.422},ink,"elm")
    m:hang("security",1.25,.23,{0,2.508,-.214},false,-1)
    m:box({-.667,.622,-.272},{.204,1.212,.204},pine,"metal")
    m:box({-.667,1.211,-.272},{.214,.066,.221},brass,"metal")
    m:hang("seal",.177,.088,{-.667,1.072,-.164},false,-1)
    for j=0,8 do
        m:box({-.668-.146*j,.888,-.223},{.152,.113,.046},j%2==0 and tomato or ivory,"elm")
    end
    m:box({2.72,1.64,1.34},{.232,3.54,4.13},pine,"plaster")
    m:at({2.592,0,1.67},ry(-90),function()
        m:box({0,1.253,0},{3.931,2.583,.058},jade,"plaster")
        for i=0,12 do m:box({0,i*.2,.031},{3.941,.008,.007},pine) end
        for i=-6,6 do m:box({i*.3,1.213,.03},{.009,2.441,.008},pine) end
        m:box({0,1.136,.057},{3.934,.123,.089},ink,"elm")
        m:box({0,1.187,.106},{3.934,.017,.018},brass,"metal")
        m:hang("security",1.482,.274,{.026,2.022,.04},false,-1)
        light(m,-1.096,1.766,.043)
        light(m,1.102,1.766,.043)
    end)
end
local function racks(m)
    m:box({0,1.432,0},{.714,1.834,.21},pine,"metal")
    for j=0,6 do
        local y=.732+.236*j
        m:box({0,y,.117},{.634,.21,.047},j%2==0 and ink or "253541","metal")
        for k=1,7 do
            m:box({-.268+k*.029,y+.017,.147},{.013,.128,.031},"141d2a","metal")
        end
        for k=0,2 do
            m:box({.046+.065*k,y+.032,.15},{.047,.054,.025},(k+j)%3==1 and "ffa137" or "597a73","grain",1,-1)
        end
        m:tube({{.25,y,.147},{.25,y,.19}},.038,"97a6a2","metal",10)
    end
end
function post.booth(m)
    m:box({0,0,-.43},{4,.02,3},"594239","plaster")
    m:box({0,1.402,-1.741},{5.12,3.14,.144},"193044","plaster")
    m:box({.05,1.645,-1.591},{1.387,1.358,.199},jade,"elm")
    for j=-7,7 do m:box({.065,1.705+.068*j,-1.421},{1.311,.052,.064},j%4==0 and "37626a" or "386171","elm",1,0,nil,rx(-20)) end
    for _,x in ipairs{-.602,.729} do
        m:box({x,1.76,-1.339},{.062,1.288,.072},ink,"metal")
        m:box({x,1.76,-1.294},{.012,1.288,.021},brass,"metal")
    end
    for _,x in ipairs{-.426,.542} do m:box({x,1.695,-1.358},{.016,1.017,.013},pine,"grain") end
    m:box({.032,1.119,-1.365},{2.93,.162,.184},"945034","elm")
    for _,x in ipairs{-.994,1.088} do m:at({x,0,-1.107},ry(x<0 and 17 or -17),racks) end
    m:box({-.918,.952,-.59},{.725,.081,.927},brass,"elm")
    m:hang("tel",.526,.128,{-.958,2.545,-.914},false,-1)
    m:box({0,2.316,-1.262},{1.393,.145,.131},ink,"metal")
    m:box({.052,2.293,-1.189},{1.17,.035,.02},"ffd781","grain",1,-1)
    m:box({.029,.996,-1.25},{1.218,.09,.43},"522d26","elm")
    for s=-1,1,2 do
        m:box({s*1.573,1.491,-.32},{.55,3,2.37},pine,"plaster")
    end
end
function post.signs(t)
    t.inflate=d.sign("AIRBAG",530,146,"f6cd7c","30272a","795532"):grain(6)
    t.security=d.sign("AGENT   ON   DUTY",1152,212,"213848","f5da9d","b49153"):grain(6)
end
return post
