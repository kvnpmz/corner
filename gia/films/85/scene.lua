local deluxe=require("deluxe")
local scene={
    version=1,title="The Deluxe",["end"]="line.mine.end+24",
    actors=ordered{
        "M",{stand={-.49,.08,28},idle="calm",tempo=.94,strength=.78},
        "G",{stand={.49,.04,-28},idle="still",tempo=.91,strength=.85},
        "T",{sit={0,.38,0},idle="still",strength=.53}
    },
    moments={bell="line.there.start-10",puff="line.wash.end+1",spit="line.choke.end+25",bang="line.car.end+32"},
    cameras={
        time={from={.23,1.70,1.41,-.41,1.567,.189,37},to={.19,1.73,1.38,-.41,1.607,.19,35}},
        order={-.46,1.765,1.395,.396,1.575,.193,34},
        street={from={1.78,1.39,6.684,.42,1.24,-.6,51},to={1.38,1.34,6.39,.42,1.21,-.64,50}},
        guest={from={.04,1.89,1.71,0,1.32,.48,32},to={.015,1.62,1.65,0,1.257,.472,32}},
        black={.52,1.76,1.41,-.395,1.607,.187,32},
        white={-.42,1.79,1.33,.4,1.613,.171,30},
        beside={-.384,1.486,1.413,.175,1.479,.405,35},
        left={.524,1.403,1.542,-.17,1.464,.432,35},
        dry={-.086,1.711,1.606,.073,1.377,.446,35},
        hold={from={-.305,1.492,1.45,.171,1.482,.405,35},to={-.392,1.492,1.397,.167,1.492,.41,35}},
        question={.283,1.767,1.288,-.383,1.633,.197,27},
        glass={from={0,1.295,1.762,0,1.258,.47,36},to={0,1.265,1.568,0,1.247,.47,33}},
        tell={-.321,1.731,1.237,.374,1.621,.166,31},
        offer={.716,1.331,1.643,-.334,1.491,.783,35},
        receive={from={-.136,1.476,1.465,0,1.254,.551,39},to={-.076,1.425,1.368,0,1.215,.565,37}},
        drop={-.171,1.356,1.235,.018,1.167,.67,32},
        lean={-.918,1.53,1.743,-.004,1.131,.441,41},
        done={-.298,1.602,1.835,.375,1.481,.247,36},
        ready={.275,1.673,1.017,-.674,1.62,.018,41},
        fire={-.923,1.676,.479,-.072,1.947,-.091,59},
        shade={.041,1.74,2.318,.064,1.74,-.60,47},
        relax={from={.57,1.73,1.729,0,1.113,.304,38},to={.37,1.994,1.466,0,1.084,.197,34},at="line.mine.start+14",over=49}
    },
    shots={
        {id="breaktime",subtitles=252,at=0,visible={"M"},camera="time",set="shop"},
        {id="sample",at="line.hair.start-3",visible={"G"},camera="order",set="shop"},
        {id="curb",at="line.walks.end-3",visible=array{},camera="street",set="street"},
        {id="dome",at="line.there.end+1",visible={"T"},camera="guest",set="shop"},
        {id="partners",subtitles=245,at="line.cover.start-5",visible={"M","T"},camera="left",set="shop"},
        {id="service",at="line.deluxe.start-5",visible={"G"},camera="white",set="shop"},
        {id="stay",at="line.stall.start-5",visible={"M"},camera="black",set="shop"},
        {id="washed",subtitles=245,at="line.wash.start-5",visible={"G","T"},camera="beside",set="shop"},
        {id="dryer",subtitles=250,at="line.wash.end",visible={"G","T"},camera="dry",set="shop"},
        {id="towels",at="line.out.start-4",visible={"G"},camera="white",set="shop"},
        {id="loan",at="line.bag.start-3",visible={"M"},camera="black",set="shop"},
        {id="standard",at="line.clean.start-5",visible={"G"},camera="tell",set="shop"},
        {id="planb",at="line.yours.start-6",visible={"M"},camera="question",set="shop"},
        {id="inspection",subtitles=240,at="line.back.start-22",visible={"G","T"},camera="hold",set="shop"},
        {id="riddle",at="line.what.start-4",visible={"M"},camera="black",set="shop"},
        {id="reflection",at="line.glass.start-8",visible={"T"},camera="glass",set="mirror",subtitles=1030},
        {id="evidence",at="line.spit.start-6",visible={"G"},camera="tell",set="shop"},
        {id="courtesy",subtitles=240,at="line.cup.start-5",visible={"M"},camera="offer",set="shop"},
        {id="safety",at="line.choke.start+9",visible={"M","T"},camera="receive",set="shop",subtitles="high"},
        {id="catch",at="line.choke.end+14",visible={"M","T"},camera="drop",set="shop"},
        {id="tip",at="moment.spit+13",visible={"T"},camera="lean",set="shop"},
        {id="taxi",at="line.car.start-13",visible={"G"},camera="done",set="shop"},
        {id="decision",at="line.car.end-4",visible={"M"},camera="ready",set="window"},
        {id="latch",at="moment.bang-11",visible={"M"},camera="fire",set="window"},
        {id="shut",at="moment.bang+6",visible=array{},camera="shade",set="window"},
        {id="perk",at="line.mine.start-7",visible={"M"},camera="relax",set="shop"}
    },
    subtitles={walks={"No DNA,","he walks."},wash={"I washed his head.","I blew it dry."},spit={"His spit's on it.","That's our DNA."},car={"He's gone, Marv.","Go goon in the car."},mine={"Hot towel.","Full recline.","You take the gum.","This chair's mine."}},
    actions={
        {"oncall","M","place","shot.courtesy.start",{stand={-.50,.743,43}}},
        {"shooter","M","place","shot.decision.start",{stand={-.84,.12,116}}},
        {"seated","M","place","shot.perk.start",{sit={0,.38,0}}},
        {"notice","M","feel","line.there.start-8",{mood="neutral"}},
        {"bill","M","feel","line.cover.start-3",{mood="doubt",strength=.36}},
        {"switch","M","feel","line.stall.start-4",{mood="neutral"}},
        {"reply","G","feel","line.clean.start-7",{mood="cold",strength=.27}},
        {"polite","G","feel","line.back.start-12",{mood="warm",strength=.29}},
        {"understood","G","feel","line.spit.start-10",{mood="neutral"}},
        {"tick","G","blink","line.walks.start+40"},
        {"cost","M","blink","line.cover.end+3"},
        {"pause","M","blink","line.yours.start+11"},
        {"slowly","G","blink","line.clean.end+4"},
        {"choice","G","blink","line.car.start+43"},
        {"lids","M","blink","line.mine.start+56"},
        {"decide","M","glance","line.mine.start+81",{values={gazeX=9,gazeY=-1},rise=5,hold=14,fall=6}}
    }
}
function scene.base(k,f)
    if k=="T" then
        local u=pulse(f,"line.back.start-2",18)
        local tilt=ease(f,"moment.spit-17","moment.spit-3")-ease(f,"moment.spit+5","moment.spit+14")
        local yaw=keys(f,{{0,-2},{540,0},{562,-5},{710,-5},{759,-12},{800,20},{851,0},{1007,0},{1129,-17},{1208,0}})
        return {bx=11*u+deluxe.angle(f),yaw=yaw,pitch=deluxe.angle(f)*.86+10*tilt-4*pulse(f,"moment.puff+6",8),roll=2*sin(.054*f)}
    end
    if k=="M" then
        if f>=when("shot.perk.start") then
            return {bx=deluxe.angle(f),yaw=9-8*ease(f,"line.mine.start+82","line.mine.end"),pitch=deluxe.angle(f)+1,gazeX=6,gazeY=4}
        end
        if f>=when("shot.decision.start") then return {pitch=-22,yaw=1,gazeY=5} end
        local a=ease(f,5,27)
        local b=ease(f,150,203)-ease(f,254,282)
        local c=ease(f,268,282)-ease(f,302,325)+ease(f,420,441)-ease(f,558,580)
        local h=ease(f,"line.what.start+7","line.glass.start+7")-ease(f,"line.spit.start","line.cup.start")
        local t=ease(f,"line.cup.start-18","line.cup.start+12")
        return {yaw=-13+39*a-48*b-14*c-44*h+3*t,pitch=24*(1-a)+21*c+13*h+34*t,gazeX=-6+18*ease(f,3,10)-18*b-9*c-21*h-12*t,gazeY=-6*(1-a)-5*c-5*t}
    end
    local a=ease(f,131,171)-ease(f,273,313)
    local c=ease(f,390,450)-ease(f,539,573)+ease(f,"line.back.start-25","line.back.start+2")-ease(f,"line.back.end-30","line.back.end")
    local u=ease(f,"line.back.end-17","line.back.end+5")-ease(f,"line.spit.start+24","line.spit.start+46")
    local bag=pulse(f,"line.clean.start-5",17)
    local sample=ease(f,1200,1272)-ease(f,"line.car.start+18","line.car.start+53")
    return {yaw=-27+62*a+14*c+43*u+29*sample,pitch=18*c+11*u+22*bag+17*sample,gazeX=-11+19*a+7*c+14*u+8*sample,gazeY=-7*c-6*u-9*bag-5*sample}
end
return scene
