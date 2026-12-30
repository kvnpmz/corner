local curb=require("curb")
local b=require("blocking")
local scene={
    version=1,title="Most Wanted",["end"]=1799,base=b.base,
    actors=ordered{
        "M",{sit={-.419,.02,0},seat=.61,idle="calm"},
        "G",{stand={.83,.155,-19},idle="still"},
        "H",{stand={.04,0,0},idle="calm"}
    },
    gaits={dash={speed=3.15,step=.84,lift=.185,bob=.040,sway=.013,swing=.275,lean=12,crouch=.056}},
    moments={sweep="line.duty.end",bang="line.done.end+5",street=1578,first=296,back=328,second=1547,print=1063,discard=1317,pass=1686},
    subtitles={done={"First I'm gonna goon.","I'll chase you when I'm done."}},
    cameras={
        shrine={from={-1.35,1.66,1.74,-.630,1.619,-.226,50},to={-1.29,1.625,1.55,-.650,1.612,-.21,50}},
        view={0,1.75,4.07,-.015,1.30,0,56},
        g={.11,1.61,1.32,.825,1.545,.154,36},
        window={.12,1.55,1.95,.84,1.385,.12,39},
        m={-1.505,1.48,.865,-.377,1.331,.015,35},
        pillow={.165,1.59,1.104,.833,1.616,.15,29},
        page={-.79,1.768,1.29,-.644,1.576,-.44,58},
        blank={from={-.065,1.66,1.60,.84,1.515,.155,38},to={.05,1.57,1.29,.84,1.515,.155,38}},
        sulk={.008,1.61,1.26,.822,1.565,.146,33},
        small={-.101,1.53,1.20,.77,1.485,.153,40},
        decide={.386,1.295,1.12,-.42,1.353,.03,32},
        nightstand={.416,1.367,1.021,-.025,.85,.21,41},
        talk={.31,1.39,1.06,-.401,1.32,.071,40},
        draw={.282,1.36,1.75,.79,1.225,.18,51},
        back={.68,1.66,1.54,1.02,1.514,.093,32},
        plaid={from={-.017,.556,1.417,.854,.553,.20,32},to={-.025,.486,1.29,.788,.506,.20,32}},
        eyes={.591,1.696,.882,.843,1.68,.182,29},
        find={.245,1.553,1.202,.815,1.54,.153,37},
        found={from={.375,1.55,1.65,.816,1.40,.15,41},to={.402,1.58,1.391,.814,1.435,.154,39}},
        bill={1.03,1.514,1.25,1.006,1.323,-.42,50},
        gift={.055,1.50,1.85,-.373,1.505,.04,47},
        bin={-.94,1.254,1.86,-.681,.638,.549,52},
        pistol={from={.132,1.515,1.48,.817,1.567,-.074,42},to={.229,1.41,1.298,.820,1.643,-.077,48}},
        sky={.36,1.33,1.12,.765,1.767,-.20,54},
        quiet={.252,1.52,4.03,-.013,1.30,-.42,53},
        waiting={-.27,1.36,4.72,-.234,1.052,.184,34},
        pursuit="lua",
        stung={.28,1.591,3.84,.331,1.535,.23,36},
        wide={0,1.85,9.15,0,1.23,0,25.5}
    },
    shots=array{},actions={
        {"riseM","M","place",1161,{stand={-.414,.08,10}}},
        {"startM","M","place",1370,{stand={.923,-.114,-6}}},
        {"returnM","M","place",1492,{sit={-.419,.02,0},seat=.61}},
        {"straightG","G","place",1336,{stand={-.246,-.015,-40}}},
        {"startG","G","place",1492,{stand={1.018,-1.37,180}}},
        {"running","G","walk",1493,{to={1.02,-8.62},face=180,gait="dash",leaving=true}},
        {"lit","G","blink",958,{width=2.1}},
        {"think","M","blink",666},
        {"envy","G","feel",9,{mood="doubt",strength=.32}},
        {"greatG","G","feel",164,{mood="proud",strength=.35}},
        {"looks","G","feel",234,{mood="quizzical",strength=.41}},
        {"ask","G","feel",345,{mood="doubt",strength=.42}},
        {"wounded","G","feel",516,{mood="hurt",strength=.48}},
        {"awake","G","feel",726,{mood="neutral"}},
        {"doubt","G","feel",867,{mood="doubt",strength=.6}},
        {"caught","G","feel",967,{mood="alarm",strength=.35}},
        {"billG","G","feel",1097,{mood="quizzical",strength=.41}},
        {"pride","G","feel",1225,{mood="warm",strength=.75}},
        {"delight","G","feel",1269,{mood="grin",strength=.81}},
        {"honor","M","feel",104,{mood="amused",strength=.21}},
        {"pauseM","M","feel",660,{mood="neutral"}},
        {"giftM","M","feel",1162,{mood="warm",strength=.27}},
        {"forget","M","feel",1312,{mood="quizzical",strength=.56}},
        {"finishM","M","feel",1351,{mood="neutral"}}
    }
}
function scene.camera(f,shot)
    local x=-.59-.105*(f-1654)
    return vec(x-3.16,1.19,2.43),vec(x,1.055,1.51),62
end
local function cut(id,t,actor,cam,sub)
    local cast=actor=="-" and array{} or actor=="both" and {"M","G"} or {actor}
    scene.shots[#scene.shots+1]={id=id,at=t,visible=cast,camera=cam or id,set="room",subtitles=sub}
end
cut("jealous",0,"G","g",1040)
cut("shrine",24,"M",nil,1040)
cut("putdown",110,"M","m")
cut("proud",152,"G","g")
cut("partners",209,"both","view")
cut("manners",247,"M","page",1040)
cut("blank",345,"G")
cut("fact",422,"M","m")
cut("sulk",513,"G")
cut("reply",570,"M","m")
cut("small",600,"G")
cut("decide",654,"M")
cut("nightstand",674,"M")
cut("talk",698,"M")
cut("draw",731,"G",nil,1010)
cut("back",767,"G")
cut("plaid",797,"G",nil,1000)
cut("eyes",830,"G",nil,1040)
cut("find",868,"G")
cut("recall",918,"M","talk")
cut("found",943,"G")
cut("accuse",985,"M","talk",1040)
cut("bill",1041,"-",nil,1040)
cut("mistake",1098,"G","window")
cut("gift",1161,"M",nil,240)
cut("realize",1198,"G","g")
cut("about",1281,"G","window")
cut("who",1311,"M","gift",1040)
cut("bin",1325,"-")
cut("adjust",1336,"G","page",1040)
cut("pistol",1370,"M")
cut("sky",1477,"M")
cut("quiet",1492,"both")
curb.endings(scene.actions)
for _,s in ipairs{
    {"street",1578,{"G","H"},"waiting"},
    {"surrender",1617,{"G","H"},"wide"},
    {"pass",1669,{"M","H"},"wide"},
    {"pursuit",1699,{"G","M","H"},"pursuit"},
    {"alone",1736,{"H"},"stung"}
} do
    scene.shots[#scene.shots+1]={id=s[1],at=s[2],visible=s[3],camera=s[4],set="street"}
end
return scene
