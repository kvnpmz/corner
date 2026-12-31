local r=require("sprint")
local b=require("blocking")
local g,m,both,none={"G"},{"M"},{"G","M"},array{}
local scene={version=1,title="Shotgun",["end"]=1712+r.extra,
    moments={paws=1248,collar=1264,pop=r.pop,snap=r.click,late=r.late,buckle=1679+r.extra},
    actors=ordered{
      "M",{sit={.345,-.239,0},seat=.26,idle="calm",tempo=.84,rest={bx=-13}},
      "G",{stand={-1.41,-.57,62},idle="still",tempo=.77}
    },
    base=b.base,
    subtitles={split={"I quit.","Take the blonde on the stakeout."},hair={"Long blond hair.","On my seat."},back={"You found a hair.","Get in the back."}},
    cameras={
        leave={from={-.399,1.55,.15,-1.414,1.515,-.51,48},to={-.529,1.53,.094,-1.414,1.515,-.51,48}},
        pair={-.654,1.89,3.14,-.482,1.22,.13,61},
        driver={-.16,1.112,.392,.334,1.052,-.225,52},
        near={-.127,1.119,.325,.332,1.082,-.218,46},
        wait={-.08,1.149,.436,.355,1.043,-.236,52},
        packing={-.742,1.878,2.181,-.369,.948,1.394,43},
        exhibit={-.554,1.522,.061,-1.368,1.548,-.473,49},
        measure={-.578,1.603,.095,-1.401,1.607,-.542,44},
        swear={from={-.311,1.484,.093,-1.388,1.485,-.545,47},to={-.435,1.44,.062,-1.385,1.52,-.543,43}},
        gus={-.54,1.542,.097,-1.403,1.52,-.565,48},
        sharp={-.591,1.491,-.008,-1.376,1.585,-.547,46},
        out={-.74,1.446,-.078,-1.373,1.545,-.565,59},
        seat={from={-1.196,1.11,.173,-.349,.64,-.14,54},to={-1.117,1.02,.139,-.35,.532,-.109,52}},
        rearview={.345,1.13,.43,.345,1.077,.09,48},
        dare={-.54,1.485,.176,-1.388,1.558,-.574,44},
        arrive={.037,1.199,.58,-.444,.832,-.088,68},
        pet={-.39,1.027,.644,-.40,.921,-.029,64},
        stripe={-.895,1.045,-.159,-1.692,.138,-.586,66},
        starter={0,1.076,.49,0,1.076,0,60},
        spot={.002,1.029,.479,-.561,.687,0,80},
        beaten={-.718,1.36,.155,-1.733,1.528,-.369,45},
        contest={-.768,1.389,-.134,-1.373,1.59,-.51,58},
        tally={from={-.225,1.078,.391,.328,1.042,-.242,53},to={-.16,1.081,.312,.312,1.08,-.24,46}},
        middle={from={0,1.06,.362,0,.937,-.79,49},to={0,1.045,.205,0,.95,-.81,47},over=37}
    },
    shots={},
    actions={
        {"starting","G","place",r.line,{stand={-2,-.54,62}}},
        {"cramped","G","place",1661+r.extra,{sit={0,-.922,0},seat=.204}},
        {"icily","G","blink",83},{"noanswer","G","blink",400},{"coldblink","M","blink",852},
        {"decision","G","blink",1396},{"ruling","M","blink",1610+r.extra},{"squeeze","G","blink",1681+r.extra}
    }
}
local function take(id,at,actors,lens,place)
    table.insert(scene.shots,{id=id,at=at,visible=actors,subtitles=(id=="mirror" or id=="claim") and 1040 or nil,camera=lens or id,set=place or "lane"})
end
take("leave",0,g)
take("pair",47,both)
take("driver",84,m)
take("packing",117,none)
take("exhibit",145,g)
take("blond",242,m,"near")
take("measure",288,g)
take("meant",362,m,"driver")
take("swear",396,g)
take("hurry",472,m,"wait")
take("press",515,g,"sharp")
take("nights",568,m,"near")
take("nobody",623,g,"gus")
take("nap",700,m,"driver")
take("notice",745,g,"out")
take("seat",799,none)
take("cold",835,m,"wait")
take("bank",871,g,"swear")
take("advice",950,g,"sharp")
take("offer",1000,m,"driver")
take("mirror",1042,g,"gus")
take("rearview",1069,m,"rearview","mirror")
take("watch",1101,m,"wait")
take("dare",1153,g)
take("call",1201,m,"driver")
take("arrive",1235,none)
take("dog",1278,g,"contest")
take("badge",1342,none,"pet")
take("rank",1366,m,"near")
take("yield",1391,g,"out")
take("claim",1474,g,"dare")
take("marks",r.line,g,"stripe","track")
take("starter",r.ready,none,"starter","sky")
take("left",r.gone,g,"stripe","track")
take("stay",r.win,g,"spot")
take("beaten",r.reaction,g)
take("tally",1548+r.extra,m)
take("verdict",1613+r.extra,m,"near")
take("middle",1661+r.extra,g)
return scene
