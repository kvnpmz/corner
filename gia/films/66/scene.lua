local b=require("acting66")
local c={
    open={.135,1.65,1.199,-.365,1.519,.143,40},
    gus={.394,1.646,1.085,-.393,1.561,.036,33},
    marv={-.331,1.67,1.16,.385,1.567,.025,34},
    printed={-.142,1.69,1.347,.37,1.42,.029,43},
    calendar={-.077,.079,.493,-.066,.092,0,33},
    widepage={from={.014,.023,.978,0,.019,0,52},to={.014,.023,1.022,0,0,0,53},at=174,over=17},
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
    id={from={.208,.306,.92,.253,.232,.14,47},to={.275,.267,.706,.275,.223,.206,32},at=829,over=26},
    rise="lua",
    outside={-.297,1.217,1.006,-.039,.09,.09,56},
    handback={-.015,.33,1.222,.054,.233,.117,51},
    liftpage={.059,.102,.987,.032,.048,0,58},
    seated={0,1.22,1.97,0,.751,.015,48},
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
take("ink",120,"M","printed")
take("month",142,nil,"calendar","calendar",1030,"Read the circled date and the repeated booking before pulling back to the year.")
take("whole",173,nil,"widepage","calendar",1040)
take("free",204,"M","marv")
take("prop",226,nil,"toe","ground")
take("partners",244,"MG","both")
take("punctual",258,"M","printed")
take("watch",280,nil,"time","insert")
take("withdraw",301,nil,"toe","ground")
take("excuse",317,"M","marv")
take("shut",333,"G","close")
take("dotwatch",343,nil,"time","insert")
take("wood",355,"G","close")
take("knocks",371,nil,"rap","flat")
take("waiting",392,"G","close")
take("returning",432,nil,"time","insert")
take("only",448,"M","marv")
take("plenty",479,"G","gus")
take("honks",527,"M","marv")
take("bar",562,"G","gus")
take("sit",601,"G","offer")
take("no",639,"M","marv")
take("one",659,"MG","both")
take("alarm",700,nil,"toe","ground","high")
take("rule",741,"M","above")
take("down",760,nil,"ledge")
take("band",783,nil,"lift","ground",1035)
take("turn",816,nil,"id","ground","high","Let the picture come round and stay with Gus's face on Marv's ankle.")
take("gus",889,"G","rise")
take("arrest",944,"G","gus")
take("serving",970,"M","marv")
take("wholeterm",1018,"G","gus")
take("ankle",1075,"M","marv")
take("freefeet",1088,nil,"outside","ground","high","Both of Gus's shoes are outside while the monitor stays home.")
take("why",1128,"M","marv")
take("lock",1184,nil,"transport","van")
take("shot",1205,"G","coupe","car")
take("breaks",1214,nil,"chain","van")
take("lowered",1223,"G","coupe","car")
take("minute",1231,"M","prison","van")
take("horn",1296,"G","wheel","car")
take("lean",1318,"G","coupe","car")
take("swap",1338,nil,"handback","ground","high")
take("offered",1368,"G","gus")
take("cuff",1396,nil,"handback","ground","high")
take("here",1433,"G","gus")
take("lager",1471,nil,"ledge")
take("right",1492,"M","marv")
take("together",1529,"MG","step")
take("cheers",1565,"MG","seated")
take("unhook",1615,nil,"liftpage","calendar",1040)
take("tonight",1630,"MG","step")
take("trade",1657,nil,"hands","lap")
take("tomorrow",1739,nil,"writing","lap",nil,"One last stroke, then let the exact time register.")
local scene={
    version=1,title="Pencil Me In",["end"]=1800,shots=shots,cameras=c,
    moments={shut=342,opens=432,beep=717,bang=1213,honk=1303,cheers=1595,click=1706},
    actors=ordered{"M",{stand={.407,0,-28},idle="calm"},"G",{stand={-.407,0,28},idle="still"}},
    base=b.base,
    subtitles={
        date={"10 years before we can go out for a beer?"},
        punctual={"Every night at 6,","right on the..."},
        stoop={"Forget the bar.","Sit out here."},
        rescuevan={"You got 10 years for breaking me out","of that prison van in Berlin."},
        offer={"Give it back.","I'll do my time."}
    },
    actions={
        {"lower","G","place",779,{sit={-.514,-.206,28},seat=.277}},
        {"up","G","place",932,{stand={-.407,0,28},over=36}},
        {"prisoner","M","place",1214,{stand={2.795,-.193,0}}},
        {"home","M","place",1338,{stand={.407,0,-28}}},
        {"friends","M","place",1529,{sit={.303,-.34,-2},seat=.31}},
        {"straddle","G","place",1529,{sit={-.303,-.34,2},seat=.31}}
    }
}
function scene.camera(f,shot)
    local y,z,x=keys(f,{{894,1.028,.0,-.405},{907,.94,.148,-.31},{912,.924,.207,-.28},{921,1.265,.22,-.28},{931,1.539,.035,-.365}})
    return vec(.34,y+.202,1.32+z*.31),vec(x,y,z),39
end
return scene
