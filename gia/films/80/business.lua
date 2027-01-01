local d=require("house.drawing")
local t=require("target")
local b={}
local ink,blue,brass="162836","184b92","e2ad58"
function b.form()
    local p=d.page(770,982,"fceabe")
    p:rectangle({25,19,745,950},nil,ink,4)
    p:rectangle({25,76,745,252},ink)
    p:fit("TIME SHEET",{54,93,716,232},"ffecc1")
    p:fit("AGENT MARV",{115,272,655,360},ink)
    for i=0,3 do p:line({56,387+56*i,714,387+56*i},"615548",3) end
    for i=0,7 do p:line({56+94*i,387,56+94*i,555},"564c40",3) end
    p:line({68,823,701,823},ink,4)
    p:fit("SIGNATURE",{214,841,553,920},ink)
    local function flourish(path)
        local x,y
        for _,a in ipairs(path) do
            if x then p:line({x,y,a[1],a[2]},blue,11) end
            x,y=a[1],a[2]
            p:ellipse({x-5,y-5,x+5,y+5},blue)
        end
    end
    flourish{{73,704},{109,648},{165,602},{179,608},{172,656},{117,796},{183,689},{249,615},{270,612},{263,658},{213,783},{277,687},{340,604},{364,605},{358,642},{298,767},{303,790},{333,777},{383,701},{410,697},{423,714},{401,759},{373,779},{358,763},{368,735},{398,700},{431,694},{400,768},{419,767},{463,710},{452,693},{442,705},{455,721},{501,683},{469,759},{525,697},{543,676},{552,684},{543,747},{580,708},{601,672},{584,676},{594,700},{614,701},{678,671}}
    flourish{{152,802},{665,742},{311,817}}
    return p:grain(7)
end
function b.board(f)
    local show=ease(f,480,516)-ease(f,580,623)
    local tilt=ease(f,383,421)-ease(f,454,475)
    local y=1.026+.296*show+.064*tilt+.009*sin(f*.073)
    local o=vec(.497-.24*show,y,.203+.014*show)
    return o,ry(-25+11*show)*rx(-27+20*show-6*tilt)*rz(7-11*show)
end
local function pad(m)
    m:box(O,{.268,.352,.019},"794027","elm")
    m:box({0,0,.012},{.247,.324,.009},"bc9859","grain")
    m:hang("form",.245,.319,{0,0,.017},false,-1)
    m:box({0,.158,.024},{.126,.033,.014},"344858","metal")
    m:box({0,.149,.034},{.127,.009,.012},brass,"metal")
    m:box({0,.18,.014},{.072,.029,.011},brass,"metal")
    for _,x in ipairs{-.043,.043} do m:ball({x,.161,.035},.005,brass,"metal") end
end
local function bottle(m)
    m:lathe(O,{{-.119,0},{-.119,.052,.041},{-.108,.063,.046},{.058,.063,.046},{.078,.053,.041},{.096,.023},{.096,0}},"f9edd7","grain",18,.66,0,nil,nil,nil,0,.43)
    m:tube({{0,.094,0},{0,.124,0}},.03,"226964","grain",16)
    m:tube({{0,.122,0},{0,.131,0}},.031,brass,"metal",16)
    m:tube({{0,.131,0},{0,.158,0}},.012,"1b544c","metal",11)
    m:box({-.023,.156,0},{.084,.019,.038},"288886","grain")
    m:box({-.058,.15,0},{.015,.018,.035},"265f58","grain")
    for _,y in ipairs{-.007,.059} do m:lathe(O,{{y,.064,.047},{y+.006,.064,.047}},"277268","grain",16,.57,0,nil,nil,nil,0,.43) end
    m:hang("lotion",.116,.054,{0,.029,.047},false,-1)
end
function b.jar(f)
    local up=ease(f,48,87)-ease(f,113,147)
    local hint=ease(f,654,691)-ease(f,828,864)
    local carry=ease(f,1279,1328)
    local h=.214*up+.166*hint+.196*carry
    local p=vec(-.178-.055*up-.031*hint-.051*carry,1.18+h,.378-.027*up-.034*hint-.021*carry)
    return p,ry(19+4*up+4*hint+2*carry)*rz(-5*up+6*hint-8*carry)
end
function b.stand(m)
    m:at({-.178,0,.378},function(m)
        m:lathe(O,{{0,.136},{.023,.135},{.05,.065},{.134,.025},{.974,.021},{1.005,.056},{1.031,.152},{1.045,.159}},brass,"metal",14,.58)
        m:tube({{0,1.04,0},{0,1.061,0}},.154,"723129","elm",22)
    end)
end
local grip=vec(-.163,.055,.03)
local muzzle=vec(.108,.1197,0)
function b.gun(f)
    local n=f-when("moment.bang")
    local up=ease(n,-41,-9)-ease(n,11,37)
    local recoil=ease(n,0,2)-ease(n,2,11)
    local point=vec(t.at.x-.03,t.at.y-.0647,.526)
    local r=ry(-90)*rz(-57*(1-up)+12*recoil)
    local wrist=mix(vec(-.707,.871,.263),point,up)+vec(-.047*recoil,0,.115*sin(pi*up)-.052*recoil)
    return wrist-r*grip,r
end
function b.aim(f)
    local o,r=b.gun(f)
    return o+r*muzzle,r*X
end
function b.pose(k,f)
    local p=d.crew(k,f)
    local arms={}
    if k=="G" then
        local o,r=b.board(f)
        local hold=d.touching("L",o+r*vec(.12,-.053,.021),{.83,-.98,-.32},r*vec(-1,.04,.56),r*vec(-.62,0,-1),"hold","fingers")
        local spot=o+r*vec(-.04,-.082,.023)
        local index=d.touching("R",spot,{-1,-.89,-.25},r*vec(.96,-.1,-.19),r*vec(0,-.9,-.54),"point","index")
        local tap=ease(f,498,527)-ease(f,546,573)
        arms.L=hold
        arms.R=d.blend(d.hang(p,-1),{tap,index,{-.04,.04,.143}})
    else
        local o,r=b.jar(f)
        local jar=d.touching("L",o+r*vec(.009,-.052,.052),{1,-.65,.57},r*vec(-.92,.145,.29),r*vec(-.19,.16,-1),"hold","fingers")
        local carry=ease(f,17,46)-ease(f,156,184)+ease(f,622,651)-ease(f,865,905)+ease(f,1242,1278)
        local x,y=b.gun(f)
        local trigger=d.spec(x+y*grip,{-.71,-1,-.3},y*X,-1*y*Z,"trigger")
        local brace=d.spec(x+y*vec(-.149,.013,-.063),{.9,-.61,-.31},y*vec(.98,.08,.29),y*vec(-.41,.38,.82),"hold")
        local reach=ease(f,984,1007)-ease(f,1085,1110)
        local support=ease(f,1008,1031)-ease(f,1063,1086)
        arms.R=d.blend(d.hang(p,-1),{reach,trigger})
        arms.L=d.blend(d.hang(p,1),{carry,jar,{.033,.03,.048}},{support,brace,{.04,.081,.068}})
    end
    return d.repose(p,arms)
end
local weapon=d.pistol("moment.bang",1.18)
function b.draw(m,f)
    local sh=d.shot(f)
    local p,r=b.jar(f)
    m:at(p,r,function(m) m:part("pump",bottle) end)
    for _,k in ipairs(sh.visible) do
        if k=="G" then
            local a,q=b.board(f)
            m:at(a,q,function(m) m:part("pad",pad) end)
        elseif f>=1007 and f<1086 then
            local a,q=b.gun(f)
            m:at(a,q,function(m) weapon(m,f) end)
        end
    end
end
return b
