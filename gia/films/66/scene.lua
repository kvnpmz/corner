local b=require("acting66")
local c={
    open={.135,1.65,1.199,-.365,1.519,.143,40},
    gus={.394,1.646,1.085,-.393,1.561,.036,33},
    marv={-.331,1.67,1.16,.385,1.567,.025,34},
    printed={-.142,1.69,1.347,.37,1.42,.029,43},
    calendar={-.077,.079,.493,-.066,.092,0,33},
    widepage={from={.014,.023,.978,0,.019,0,52},to={.014,.023,1.022,0,0,0,53},at=145,over=17},
    both={0,1.57,2.15,0,1.205,.037,59},
    toe={-.046,.254,1.07,.055,.186,.088,48},
    time={0,.001,.424,0,0,.01,35},
    close={-.70,1.54,1.675,-.176,1.395,.1,43},
    rap={-.72,1.48,.867,-.154,1.305,.247,33},
    offer={.206,1.56,1.435,-.157,1.392,.15,45},
    ledge={-.43,1.53,.865,-.815,1.198,.065,36},
    lift={.043,.323,.987,.234,.24,.12,48},
    low={.112,1.16,.933,-.372,1.038,.07,40},
    above={-.181,1.07,1.137,.394,1.551,.057,37},
    id={from={.208,.306,.92,.253,.232,.14,47},to={.275,.267,.706,.275,.223,.206,32},at=989,over=26},
    rise="lua",
    outside={-.297,1.217,1.006,-.039,.09,.09,56},
    handback={-.015,.33,1.222,.054,.233,.117,51},
    liftpage={.059,.102,.987,.032,.048,0,58},
    step={0,1.304,2.411,0,.67,.023,53},
    hands={0,.068,.573,0,.124,.015,41},
    writing={0,.104,.283,0,.104,0,26.3},
    chain={1.926,1.202,.752,2.152,1.15,-.03,40},
    transport={1.171,1.693,2.105,2.559,1.55,.048,52},
    coupe={1.85,1.134,.825,.6,1.07,-.063,40},
    prison={2.771,1.612,1.965,2.792,1.59,-.046,43},
    wheel={-.159,1.15,.057,.37,.917,.308,47}
}
local sets={flat="flat",ground="ground",insert="insert",calendar="calendar",lap="lap",car="car",van="van"}
local shots={}
local function take(name,f,people,cam,set,caption,why)
    local actors=people=="MG" and {"M","G"} or people and {people} or array{}
    shots[#shots+1]={id=name,at=f,visible=actors,camera=cam,set=sets[set or "flat"],subtitles=caption,hold=why}
end
take("card",0,"G","open","flat",1040)
take("ink",96,"M","printed")
take("month",119,nil,"calendar","calendar",1030)
take("whole",143,nil,"widepage","calendar")
take("again",173,"G","open")
take("free",191,"M","marv")
take("prop",209,nil,"toe","ground")
take("partners",228,"MG","both")
take("late",275,"G","gus")
take("punctual",303,"M","printed")
take("watch",325,nil,"time","insert")
take("withdraw",346,nil,"toe","ground")
take("excuse",362,"M","marv")
take("shut",378,"G","close")
take("dotwatch",388,nil,"time","insert")
take("wood",400,"G","close")
take("knocks",416,nil,"rap","flat")
take("waiting",437,"G","close")
take("returning",477,nil,"time","insert")
take("only",493,"M","marv")
take("plenty",524,"G","gus")
take("honks",572,"M","marv")
take("sit",607,"G","offer")
take("no",652,"M","marv")
take("one",674,"MG","both")
take("alarm",714,nil,"toe","ground")
take("down",755,nil,"ledge")
take("band",778,nil,"lift","ground",1035)
take("release",821,"G","low")
take("march",851,"M","above")
take("really",907,"G","low")
take("ankle",933,"M","above")
take("turn",976,nil,"id","ground",nil,"Hold until we recognize the agent on the monitor.")
take("gus",1049,"G","rise")
take("standing",1107,"M","marv")
take("look",1130,"G","gus")
take("freefeet",1144,nil,"outside","ground",nil,"Let both shoes answer the question.")
take("crime",1185,"G","gus")
take("behind",1260,"M","marv")
take("lock",1287,nil,"transport","van")
take("shot",1301,"G","coupe","car")
take("breaks",1310,nil,"chain","van")
take("lowered",1319,"G","coupe","car")
take("minute",1327,"M","prison","van")
take("horn",1392,"G","wheel","car")
take("lean",1414,"G","coupe","car")
take("swap",1434,nil,"handback","ground","high")
take("right",1469,"M","above")
take("cuff",1489,nil,"handback","ground","high")
take("rhyme",1515,"M","above")
take("unhook",1548,nil,"liftpage","calendar",1040)
take("tonight",1566,"MG","step")
take("trade",1600,nil,"hands","lap")
take("tomorrow",1696,nil,"writing","lap",nil,"One last stroke, then let the exact time register.")
local scene={
    version=1,title="Pencil Me In",["end"]=1764,shots=shots,cameras=c,
    moments={shut=387,opens=477,beep=731,bang=1309,honk=1399,click=1657},
    actors=ordered{"M",{stand={.407,0,-28},idle="calm"},"G",{stand={-.407,0,28},idle="still"}},
    base=b.base,
    subtitles={six={"But every night at 6,","right on the..."},where={"Where are you standing?"}},
    actions={
        {"lower","G","place",774,{sit={-.514,-.206,28},seat=.277}},
        {"up","G","place",1092,{stand={-.407,0,28},over=36}},
        {"prisoner","M","place",1310,{stand={2.795,-.193,0}}},
        {"home","M","place",1434,{stand={.407,0,-28}}},
        {"friends","M","place",1566,{sit={.303,-.34,-2},seat=.31}},
        {"straddle","G","place",1566,{sit={-.303,-.34,2},seat=.31}}
    }
}
function scene.camera(f,shot)
    local y,z,x=keys(f,{{1054,1.028,.0,-.405},{1067,.94,.148,-.31},{1072,.924,.207,-.28},{1081,1.265,.22,-.28},{1091,1.539,.035,-.365}})
    return vec(.34,y+.202,1.32+z*.31),vec(x,y,z),39
end
return scene
