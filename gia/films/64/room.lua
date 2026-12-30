local b=require("blocking")
local paper=require("paper")
local curb=require("curb")
local room={}
local wood,gold="713837","e0ad68"
local function box(m,x,y,z,w,h,l,c,tex,spec,q)
    m:box({x,y,z},{w,h,l},c,tex or "plaster",q or 1.4,spec or 0)
end
local function radio(m,f)
    box(m,0,0,0,.088,.184,.058,"23232e","rib",64,7)
    box(m,0,.025,.03,.08,.106,.009,"464556","metal",64)
    for i=0,5 do box(m,0,.002+.009*i,.036,.056,.004,.005,"0e1420","rib",64) end
    m:tube({{-.028,.092,0},{-.028,.12,0},{-.028,.251,0}},{.014,.011,.006},"1b1b22","rib",9,.35,64)
    m:tube({{.024,.092,0},{.024,.115,0}},.014,"261c26","rib",10,.35,64)
    box(m,.021,.066,.036,.02,.014,.004,f>=758 and f<1076 and "ff3e25" or "762b1e","metal",-1)
    box(m,0,-.019,.035,.046,.017,.006,"ee7c32","grain",64)
    box(m,-.045,.034,0,.008,.04,.033,"d54b27","grain",64)
end
local function bed(m)
    box(m,-1.40,.26,-.044,2.35,.24,.905,wood,"elm")
    box(m,-1.40,.467,-.045,2.32,.234,.906,"f6ecc9","cloth")
    box(m,-1.79,.588,-.034,1.45,.102,.945,"417f81","cloth")
    box(m,-1.79,.454,.414,1.45,.343,.08,"356568","cloth")
    box(m,-1.115,.57,-.02,.12,.176,.98,"dc814d","cloth")
    for j=0,2 do box(m,-1.19-.045*j,.545,-.025,.025,.195,.969,"d9a66e","cloth") end
    m:at({-.828,.635,-.088},ry(-7)*rz(-7),function(m)
        m:ball({0,0,0},{.359,.113,.411},"ffedc6","cloth",16,.83)
        for _,s in ipairs{-1,1} do box(m,.225*s,.008,0,.039,.166,.598,"edceaa","cloth") end
    end)
    for _,x in ipairs{-.314,-1.25} do box(m,x,.143,.30,.115,.286,.10,wood,"elm") end
    box(m,.057,.375,.157,.478,.668,.449,"6b3430","elm")
    box(m,.057,.704,.157,.524,.046,.514,"d2935a","elm")
    for j=0,2 do
        box(m,.057,.16+.202*j,.385,.442,.184,.026,"9e5441","elm")
        m:ball({.057,.16+.202*j,.417},{.028,.018,.027},gold,"metal")
    end
    m:at(b.cream,ry(18),curb.lotion)
    m:lathe({.074,.727,-.038},{{0,.086},{.023,.082},{.062,.028},{.212,.013},{.223,.017}},gold,"metal",12,.55)
    m:lathe({.074,.917,-.038},{{0,.128},{.013,.127},{.174,.068},{.18,.069}},"ffc571","rib",18,.35,66)
    for _,v in ipairs{{.919,.129},{1.092,.071}} do
        m:lathe({.074,v[1],-.038},{{0,v[2]},{.01,v[2]}},"8e3721","grain",18)
    end
    local o=vec(-.690,0,.691)
    m:lathe(o,{{0,.145},{.013,.15},{.37,.211},{.384,.213},{.386,.192},{.030,.132},{.028,0}},"457072","metal",16,.5)
    m:lathe(o,{{.353,.213},{.384,.216},{.388,.194}},gold,"metal",16)
    for i=0,11 do
        m:at(o,ry(30*i),function(m)
            m:tube({{0,.02,.151},{0,.347,.21}},.006,"325053","metal",6)
        end)
    end
end
local function alley(m)
    box(m,.93,-.074,-10,7,.148,20,"8e8193","plaster",30)
    for _,s in ipairs{-1,1} do
        for j=0,5 do
            local x=1+2.52*s
            local z=-3.7-3.36*j
            local h=4.1+j%3*.71
            box(m,x+.41*s,h/2,z,1,h,3.33,j%2==0 and "ad7471" or "b99a86")
            box(m,x-.26*s,.08,z,.64,.16,3.33,"7b6f83")
            for n=0,2 do
                box(m,x-.149*s,1.88+n*1.38,z,.18,.095,3.38,"b8b8af")
                for i=-1,1 do
                    box(m,x-.12*s,1.28+n*1.38,z+i,.104,.87,.61,"381d39","elm")
                    box(m,x-.18*s,1.28+n*1.38,z+i,.044,.781,.515,(j+n*2+i*s)%4==1 and "ffc076" or "28283a","grain",65)
                    box(m,x-.212*s,1.32+n*1.38,z+i,.047,.041,.55,"442e34","elm")
                    box(m,x-.216*s,1.32+n*1.38,z+i,.052,.87,.045,"442e34","elm")
                end
            end
        end
    end
    box(m,1,.74,-18,5,4.6,1,"65434c")
    box(m,1,3.159,-18,5.1,.19,1.1,"352937")
    m:ball({1,3.69,-17.82},.218,"fff5bd","flat",10,.5,-1)
end
function room.build(m)
    box(m,0,-.089,1.6,6,.18,4.2,"956253","elm",30)
    box(m,-1.264,1.77,-.576,3.04,3.6,.165,"699591")
    box(m,2.24,1.77,-.576,1.08,3.6,.165,"699591")
    box(m,.984,.167,-.576,1.48,.34,.165,"699591")
    box(m,.984,3.27,-.576,1.48,1.12,.165,"699591")
    box(m,0,3.12,1.25,6,.17,3.5,"a6b6aa")
    box(m,2.54,1.49,1.13,.16,3.2,3.58,"7a8980")
    for i=-13,1 do
        local x=.175*i
        box(m,x,1.85,-.489,.011,2.3,.005,"78a099")
        box(m,x,.471,-.459,.172,.944,.077,wood,"elm")
    end
    box(m,-1.08,.958,-.415,2.66,.076,.111,"b96d42","elm")
    box(m,-1.08,1.007,-.415,2.66,.015,.091,gold,"metal")
    for _,x in ipairs{.268,1.712} do
        box(m,x,1.517,-.47,.118,2.442,.18,"926145","elm")
        box(m,x,1.517,-.37,.037,2.442,.032,"e4b478","elm")
    end
    box(m,1,.357,-.417,1.65,.095,.39,"bd8153","elm")
    box(m,1,2.652,-.426,1.65,.098,.3,wood,"elm")
    box(m,1,2.470,-.576,1.54,.059,.05,"c5814a","elm")
    box(m,1,2.553,-.576,.04,.18,.05,"c5814a","elm")
    for i=0,7 do
        local x=1.528+.06*i
        local v=(i%2)*.08
        m:tube({{x,.19,-.23+v},{x-.022,1.06,-.292+v},{x+.048,2.06,-.28+v},{x+.012,2.85,-.279+v}},{.088,.067,.086,.065},i%2==0 and "b75145" or "7f3841","cloth",9,.55)
    end
    bed(m)
    alley(m)
end
local function shower(m,f,gus)
    for j=1,(gus and 18 or 6) do
        local x=1.01+.94*sin(j*12.34)+.136*sin(f*.064+j*68)
        local z=-.89-(j*.482)%3.4
        local y=3.1-((f+j*13)%95)*.036
        paper.sheet(m,gus and "G" or "H",.308,vec(x,y,z),rz(sin(f*.052+j*3)*30)*ry(sin(.066*f+j)*98)*rx(cos(f*.153+j)*26))
    end
end
function room.moving(m,f)
    if f<1231 or f>=1330 then
        local o,r=b.wall(f)
        paper.sheet(m,f>=1330 and "G" or "H",b.W,o,r)
    end
    paper.pin(m,paper.nail,b.W)
    if f>=1231 and f<1330 then
        if f<1316 then paper.sheet(m,"G",.514,b.gift(f)) end
        paper.sheet(m,"H",.438,b.discard(f))
    end
    if f<1081 then
        local o,r=b.tx(f)
        m:at(o,r,function(m) radio(m,f) end)
    else
        m:at(b.radio,ry(-5),function(m) radio(m,f) end)
    end
    if f>=98 and f<310 or f>=1081 and f<1360 or f>=1492 and f<1538 then shower(m,f,f>500) end
    if f>=1086 and f<1231 then
        local a=ease(f,1086,1123)
        paper.sheet(m,"G",.624,vec(1.006-.11*(1-a),1.51+1.20*(1-a),-.529-.57*(1-a)),rz(4+34*(1-a))*ry(-38*(1-a)))
    end
end
return room
