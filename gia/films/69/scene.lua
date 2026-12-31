local s={version=1,title="Earn Your Stripes",["end"]="line.lotion.end+36",
    actors=ordered{
    "M",{stand={0,0,15},idle="calm",tempo=.92},
    "G",{stand={1.05,0,-29},idle="still",tempo=.85}},
    moments={thump="line.promise.end+9",salute="line.driver.end+19",toot="line.driver.end+2"},
    actions={
        {"inspects","M","blink",34,{width=3}},
        {"flat","G","blink",282,{width=4}},
        {"waiting","G","blink",1334,{width=4}},
        {"posts","M","place","line.tape.end-7",{stand={0,0,-19}}},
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
        marv={.651,1.41,1.17,.051,1.513,.081,38},
        reply={.537,1.599,.991,.072,1.606,.083,35},
        medal={.954,1.64,1.088,.029,1.576,.052,33},
        challenge={.409,1.631,.912,1.02,1.643,.037,34},
        evidence={.568,1.693,1.063,.977,1.593,.037,39},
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
take("test","line.skill.start-3","challenge","G")
take("lesson","line.hand.start-3","palm","M")
take("query","line.other.start-3","gus","G")
take("answer","line.leave.start-7","reply","M")
take("exhibit","line.tape.start-9","phone","G")
take("camera","line.tape.end-7","badge","M","archive")
take("pride",568,"proud","M")
take("arrival",607,"arrival",nil,"road")
take("change","line.driver.end","replay","M","archive")
take("through",740,"pass","M","archive")
take("defence","line.regular.start-3","marv","M")
take("slight","line.wave.start-3","evidence","G")
take("pothole","line.promise.start-4","reply","M")
take("bounce",961,"bump",nil,"road")
take("verdict",1079,"proud","M")
take("cost","line.convoy.start-3","challenge","G")
take("convoy",1187,"parade",nil,"drive")
take("question","line.job.start-10","pair","MG")
take("cede","line.promotion.start-6","medal","M")
take("honours","line.lotion.start-4","final","M")
function s.camera(f,shot)
    local z=require("fleet").z(f,0)
    local lift=ease(f,1187,1327)
    return {-5.43-1.83*lift,4.63+4.5*lift,z-9.21},{-2,1.44,z+1.38+2.98*lift},46
end
function s.base(k,f)
    if k=="M" then
        if (f>=568 and f<607) then return {yaw=13,pitch=10,gazeY=-13,gazeX=16,bx=6} end
        if f<when("line.tape.end-7") then
            local u=1-ease(f,when("line.relief.start+16"),when("line.relief.end-6"))
            local a=ease(f,when("line.hand.start"),when("line.hand.start+16"))-ease(f,when("line.other.start"),when("line.other.start+11"))
            local scan=ease(f,6,14)-ease(f,22,30)
            local eye=1-ease(f,54,62)
            local beat=pulse(f,266,10)
            local other=ease(f,447,458)-ease(f,468,482)
            return {pitch=17*u+3*scan-3*beat+6*other,yaw=24-4*u-23*a-7*other,gazeX=23-14*eye-23*a-6*other,gazeY=-15*eye-4*scan-20*other,bx=1+11*u+2.5*beat,roll=4*u-3*other,brow=.49*pulse(f,24,11)-.19*u+.27*beat}
        elseif f<when("line.regular.start-3") then
            local scan=ease(f,690,694)
            return {yaw=-2-4*ease(f,694,714),gazeX=-7*scan,pitch=-2*scan,bx=.3,brow=.28*scan}
        end
        local u=ease(f,when("line.job.end-5"),when("line.promotion.start+9"))
        local hole=ease(f,936,957)-ease(f,1080,1093)
        local regard=ease(f,770,779)-ease(f,798,817)
        local tip=pulse(f,834,21)
        local decide=pulse(f,1391,18)
        return {pitch=21*u+6*hole+8*regard-3*tip,yaw=25-4*u-29*hole-12*regard,gazeX=22-17*u-35*hole-12*regard,gazeY=-17*u-14*hole-13*regard-6*decide,bx=1+4*u+3*regard,roll=-1.5*u+2.7*tip,brow=.22*tip+.26*decide,smile=.092*ease(f,1503,1527)}
    end
    local u=ease(f,when("line.tape.start-8"),when("line.tape.start+7"))-ease(f,when("line.regular.start"),when("line.regular.start+12"))
    local down=ease(f,396,408)-ease(f,430,441)+ease(f,1310,1326)-ease(f,1345,1359)
    local doubt=pulse(f,320,14)+pulse(f,1149,18)
    local street=pulse(f,181,25)
    return {pitch=13*u+11*down+3*doubt,yaw=-21+19*u+7*down-8*street,gazeX=-21+19*u+3*down-5*street,gazeY=-12*u-16*down,bx=1+3*doubt,brow=.3*pulse(f,425,18)+.32*doubt,roll=2.2*doubt}
end
return s
