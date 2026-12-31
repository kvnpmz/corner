local s={version=1,title="Earn Your Stripes",["end"]="line.lotion.end+36",
    actors=ordered{
    "M",{stand={0,0,15},idle="calm",tempo=.92},
    "G",{stand={1.05,0,-29},idle="still",tempo=.85}},
    moments={thump="line.promise.end+9",salute="line.driver.end+19",toot="line.driver.end+2"},
    actions={
        {"posts","M","place","line.tape.end",{stand={0,0,-19}}},
        {"watch","M","place",568,{stand={0,0,15}}},
        {"back","M","place",607,{stand={0,0,-19}}},
        {"returns","M","place","line.regular.start-3",{stand={0,0,15}}}
    },
    cameras={
        opening={.809,1.315,1.725,.258,1.331,.285,41},
        rank={from={.732,1.409,1.75,.228,1.376,.294,41},to={.866,1.526,1.534,.126,1.494,.182,36},at=65,over=42},
        proud={.526,1.731,1.039,.073,1.607,.081,33},
        final={1.127,1.403,1.623,.174,1.415,.238,39},
        arrival={-2.27,1.485,-1.53,-2.177,1.397,6.59,55},
        bump={-4.75,1.216,-10.34,-2.687,1.12,-4.8,51},
        parade="lua",
        pass={1.435,3.059,5.576,-.942,1.185,.032,58},
        marv={.954,1.64,1.088,.029,1.576,.052,33},
        gus={.222,1.639,1.133,1.034,1.606,.021,36},
        pair={.614,1.566,2.626,.523,1.226,.02,58},
        palm={.146,1.73,1.583,-.044,1.425,.13,43},
        replay={-1.12,1.998,1.704,-.109,1.402,.068,34},
        badge={-.881,2.272,2.083,-.145,1.449,.08,30},
        phone={.439,1.692,1.067,.929,1.532,.164,48}
    },
    shots={}
}
local function take(id,at,cam,who,set)
    s.shots[#s.shots+1]={id=id,at=at,camera=cam,visible=who=="MG" and {"M","G"} or who and {who} or array{},set=set or "street",subtitles=id=="bounce" and "high" or id=="insignia" and 929 or id=="objection" and 966 or 1034}
end
take("insignia",0,"opening","M")
take("objection","line.relief.start+5","rank","M")
take("detail","line.route.start-3","gus","G")
take("partners","line.route.end-21","pair","MG")
take("seniority","line.record.start+5","marv","M")
take("test","line.skill.start-3","gus","G")
take("lesson","line.hand.start-3","palm","M")
take("query","line.other.start-3","gus","G")
take("answer","line.leave.start-7","marv","M")
take("exhibit","line.tape.start-9","phone","G")
take("camera","line.tape.end","badge","M","archive")
take("pride",568,"proud","M")
take("arrival",607,"arrival",nil,"road")
take("change","line.driver.end","replay","M","archive")
take("through",740,"pass","M","archive")
take("defence","line.regular.start-3","marv","M")
take("slight","line.wave.start-3","gus","G")
take("pothole","line.promise.start-4","marv","M")
take("bounce",961,"bump",nil,"road")
take("verdict",1079,"proud","M")
take("cost","line.convoy.start-3","gus","G")
take("convoy",1187,"parade",nil,"road")
take("question","line.job.start-10","pair","MG")
take("cede","line.promotion.start-6","marv","M")
take("honours","line.lotion.start-4","final","M")
function s.camera(f,shot)
    local z=require("fleet").z(f,0)
    local lift=ease(f,1187,1327)
    return {-5.43-1.83*lift,4.63+4.5*lift,z-8.42},{-2,1.44,z+1.38+3.4*lift},47
end
function s.base(k,f)
    if k=="M" then
        if (f>=568 and f<607) then return {yaw=13,pitch=10,gazeY=-13,gazeX=16,bx=6} end
        if f<when("line.tape.end") then
            local u=1-ease(f,when("line.relief.start+16"),when("line.relief.end-6"))
            local a=ease(f,when("line.hand.start"),when("line.hand.start+16"))-ease(f,when("line.other.start"),when("line.other.start+11"))
            local scan=ease(f,6,14)-ease(f,22,30)
            local eye=1-ease(f,54,62)
            return {pitch=17*u+3*scan,yaw=24-4*u-23*a,gazeX=23-14*eye-23*a,gazeY=-15*eye-4*scan,bx=1+11*u,roll=4*u,brow=.49*pulse(f,24,11)-.19*u}
        elseif f<when("line.regular.start-3") then
            local scan=ease(f,690,694)
            return {yaw=-2-4*ease(f,694,714),gazeX=-7*scan,pitch=-2*scan,bx=.3,brow=.28*scan}
        end
        local u=ease(f,when("line.job.end-5"),when("line.promotion.start+9"))
        local hole=ease(f,936,957)-ease(f,1080,1093)
        return {pitch=21*u+6*hole,yaw=25-4*u-29*hole,gazeX=22-17*u-35*hole,gazeY=-17*u-14*hole,bx=1+4*u,roll=-1.5*u}
    end
    local u=ease(f,when("line.tape.start-8"),when("line.tape.start+7"))-ease(f,when("line.regular.start"),when("line.regular.start+12"))
    local down=ease(f,396,408)-ease(f,430,441)+ease(f,1310,1326)-ease(f,1345,1359)
    return {pitch=13*u+11*down,yaw=-21+19*u+7*down,gazeX=-21+19*u+3*down,gazeY=-12*u-16*down,bx=1,brow=.3*pulse(f,425,18)}
end
return s
