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
    moments={sweep="line.duty.end",bang="line.done.end+5",street=1578,first=433,second=1547,third=1770},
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
        wide={0,1.85,9.15,0,1.23,0,25.5}
    },
    shots=array{},actions={
        {"riseM","M","place",1231,{stand={-.414,.08,10}}},
        {"startM","M","place",1363,{stand={.923,-.114,-6}}},
        {"returnM","M","place",1492,{sit={-.419,.02,0},seat=.61}},
        {"straightG","G","place",1330,{stand={-.246,-.015,-40}}},
        {"startG","G","place",1492,{stand={1.018,-1.37,180}}},
        {"running","G","walk",1493,{to={1.02,-8.62},face=180,gait="dash",leaving=true}},
        {"lit","G","blink",1078,{width=2.1}},
        {"think","M","blink",728},
        {"greatG","G","feel",111,{mood="proud",strength=.35}},
        {"tired","G","feel",211,{mood="strain",strength=.28}},
        {"looks","G","feel",382,{mood="quizzical",strength=.41}},
        {"ask","G","feel",485,{mood="doubt",strength=.42}},
        {"wounded","G","feel",571,{mood="hurt",strength=.48}},
        {"awake","G","feel",805,{mood="neutral"}},
        {"doubt","G","feel",984,{mood="doubt",strength=.6}},
        {"caught","G","feel",1085,{mood="warm",strength=.42}},
        {"billG","G","feel",1183,{mood="quizzical",strength=.4}},
        {"pride","G","feel",1325,{mood="proud",strength=.35}},
        {"honor","M","feel",121,{mood="amused",strength=.21}},
        {"pauseM","M","feel",722,{mood="neutral"}},
        {"giftM","M","feel",1232,{mood="warm",strength=.27}},
        {"forget","M","feel",1304,{mood="quizzical",strength=.56}},
        {"finishM","M","feel",1351,{mood="neutral"}}
    }
}
local function cut(id,t,actor,cam,sub)
    local cast=actor=="-" and array{} or actor=="both" and {"M","G"} or {actor}
    scene.shots[#scene.shots+1]={id=id,at=t,visible=cast,camera=cam or id,set="room",subtitles=sub}
end
cut("shrine",0,"M",nil,1040)
cut("proud",99,"G","g")
cut("report",159,"M","m")
cut("hours",213,"G","window")
cut("partners",268,"both","view")
cut("loyal",311,"M","m")
cut("pillow",354,"G")
cut("manners",385,"M","page",1040)
cut("blank",485,"G")
cut("fact",530,"M","m")
cut("sulk",566,"G")
cut("reply",632,"M","m")
cut("small",662,"G")
cut("decide",716,"M")
cut("nightstand",736,"M")
cut("talk",760,"M")
cut("draw",807,"G",nil,1010)
cut("back",870,"G")
cut("plaid",903,"G",nil,1000)
cut("eyes",941,"G",nil,1040)
cut("find",984,"G")
cut("recall",1036,"M","talk")
cut("found",1063,"G")
cut("bill",1101,"-",nil,1040)
cut("mistake",1185,"G","window")
cut("gift",1231,"M",nil,240)
cut("about",1269,"G","g")
cut("who",1305,"M","gift",240)
cut("bin",1319,"-")
cut("adjust",1330,"G","page",1040)
cut("pistol",1363,"M")
cut("sky",1477,"M")
cut("quiet",1492,"both")
curb.endings(scene.actions)
for _,s in ipairs{{"street",1578,{"G","H"}},{"pass",1669,{"M","H"}},{"alone",1707,{"H"}}} do
    scene.shots[#scene.shots+1]={id=s[1],at=s[2],visible=s[3],camera="wide",set="street"}
end
return scene
