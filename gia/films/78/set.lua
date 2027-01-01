local freight=require("freight")
local cab=require("cab")
local s=require("signals")
local d=require("house.drawing")
local p=require("press")
local land=require("land")
local sun={cool={.565,.62,.725},warm={.835,.548,.286},sun={-.728,.47,.49},sky={.435,.596,.704},street=0,car={1,1,1},far={3.1,40},haze={.973,.69,.52,.755}}
local close={cool={.60,.616,.704},warm={.718,.488,.285},sun={-.669,.568,.485},sky={.65,.707,.81},street=0,car={1,1,1},far={2.6,18},haze={.969,.689,.52,.707}}
local set={pose=s.pose,details=cab.details,paint="dawn.glsl",
    sets={grade=land.grade,valley=land.valley,cabin=cab.build,siding=function(m) land.siding(m) freight.tanker(m) end,rail=p.rail,road=land.road},
    car={road={pos={-.254,0,-2.08},rot=ry(-71),controls={}}},
    light={road=close,grade=sun,valley=sun,siding=sun,cabin=close,rail=close}}
function set.maps()
    return {order=d.sign("EXPRESS     •     MARV",940,124,"762038","ffedb7"):grain(4),plate=d.sign("78",340,193,"98272c","ffeca6"):grain(3),brand=p.logo(),patch=d.sign("78",164,110,"172634","fff3bf"):grain(2)}
end
local moving={grade=freight.run,rail=p.draw,cabin=cab.throttle,road=s.draw}
function set.moving(m,f)
    local motion=moving[d.shot(f).set]
    if motion then motion(m,f) end
end
function set.values(f)
    local o,r=s.pistol(f)
    local place=d.shot(f).set
    return {cablight=place=="cabin" and 1 or 0,glint=.87+.13*sin(f*.15),pressure=place=="rail" and 1 or 0,tip=o+r*s.muzzle,burst=keys(f,{{925,0},{926,.86},{927,1},{929,.43},{932,0}}),shine=.55+.45*ease(f,957,969),zoom=0}
end
return set
