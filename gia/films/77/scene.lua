local demo=require("demo")
local c={
    hook={from={.645,1.569,2.111,-.588,1.293,.071,35},to={.47,1.61,1.818,-.577,1.426,.057,36},at=9,over=53},
    both={-.034,1.62,3.56,0,1.08,.12,53.5},
    g={.31,1.624,1.002,-.59,1.553,.01,36},
    m={-.375,1.634,1.012,.524,1.536,.047,35},
    turn={-.43,1.533,1.425,.554,1.446,.044,41},
    quote={-.211,1.585,1.127,.52,1.564,.064,34},
    defense={.178,1.572,1.26,-.59,1.49,.017,38},
    evidence={from={-1.304,.765,.135,-1.015,.462,-.73,71},to={.764,.765,.134,.646,.462,-.73,71},curve="ease"},
    machine={1.25,.845,2.423,1.284,.59,.55,49},
    shirts={from={-.468,1.614,1.159,.525,1.51,.046,36},to={-.138,1.387,1.107,.532,1.413,.073,45},at=748,over=33},
    gear={-.224,1.62,1.344,.534,1.519,.064,37},
    aim={-1.31,2.02,1.90,.204,.777,.871,41},
    rug={-.059,.398,1.162,.001,.243,.096,48},
    shock={.045,1.312,1.48,-.588,1.515,.017,35},
    plunger={.941,1.292,1.097,1.051,1.122,.445,39},
    chute={from={-1.539,1.376,2.691,-1.363,1.284,.528,65},to={-1.48,1.117,2.392,-1.209,1.009,.528,61},at=1258,over=30},
    reaction={-.218,1.65,1.37,-.598,1.564,.009,36},
    rhyme={from={-.315,1.53,1.38,.535,1.45,.049,39},to={-.271,1.596,1.104,.53,1.513,.058,38},at=1487,over=29}
}
local shots={}
local function cut(id,t,cast,cam,height,place,hold)
    local v=cast=="pair" and {"M","G"} or cast and {cast} or array{}
    shots[#shots+1]={id=id,at=t,visible=v,camera=cam,set=place or "garage",subtitles=height or 1020,hold=hold}
end
cut("caught",0,"G","hook",1035)
cut("why",82,"M","turn")
cut("hears",166,"G","g")
cut("proof",228,"M","m")
cut("out",280,"G","defense")
cut("identification",332,"M","turn")
cut("gooning",398,"G","g")
cut("duty",462,"M","quote")
cut("garage",504,"pair","both")
cut("mask",551,nil,"machine",1040)
cut("terms",596,"M","m")
cut("queue",656,nil,"evidence",288)
cut("only",728,"M","shirts",1040)
cut("count",794,"G","defense")
cut("motor",895,"M","gear")
cut("clutch",930,nil,"machine")
cut("report",946,"M","aim")
cut("quiet",1002,nil,"rug",nil,"flat","Wait on the still broom. She heard nothing.")
cut("coast",1044,nil,"machine")
cut("listening",1096,"G","shock")
cut("squeeze",1122,"M","plunger")
cut("answer",1160,nil,"rug",nil,"flat")
cut("overhead",1196,"pair","both")
cut("delivery",1220,"G","chute")
cut("heard",1297,"G","reaction")
cut("service",1342,"M","turn")
cut("estimate",1392,"G","defense")
cut("gratis",1459,"M","rhyme",1040)
local scene={
    version=1,title="Full Loads Only",["end"]="line.price.end+25",
    actors=ordered{"M",{stand={.56,0,-37},idle="calm",tempo=.95},"G",{stand={-.63,-.043,39},idle="still",tempo=.88}},
    cameras=c,shots=shots,prop=demo.prop,
    moments={bang=977,rev=912,ding=1080,ek=1145,thump=1170,second=1183,spill=1231},
    props={gun={at="lua",set="garage"},plunger={at="lua",set="garage"}},
    marks={ceiling={.05,2.67,2.34},lid={1.13,1.156,.444},cloth={-1.362,.78,.541},cart={-.46,1.24,.677}},
    subtitles={privacy={"If I don't,","my landlady upstairs","can hear me goon."},uniform={"Gus, how many shirts","have you seen me in?"},price={"She's got dirt on me.","I wash it for free."}},
    actions={
        {"inventory","G","look",0,{to="cart",already=true,cheat=15}},
        {"meet","G","look",34,{to="M",cheat=12}},
        {"answering","M","look",0,{to="G",cheat=12,already=true}},
        {"address","M","look",112,{to="ceiling",manner="turn",cheat=9,share=.90,free=1}},
        {"back","M","look",144,{to="G",cheat=12}},
        {"up","G","look",171,{to="ceiling",cheat=9,share=.91,free=1}},
        {"weight","G","feel",175,{mood="doubt",strength=.45}},
        {"below","G","look",209,{to="M",cheat=12}},
        {"matter","M","blink",266},
        {"easy","G","feel",277,{mood="neutral",strength=.6}},
        {"alibi","G","turn",311,{values={roll=-3,pitch=-1},rise=14,fall=17}},
        {"record","M","hand",357,{side="R",to="M.ear.R",grip="touch",rise=23,["until"]=386,fall=26}},
        {"number","M","nod",376,{strength=.35}},
        {"speechless","G","almost",397,{fall=11}},
        {"stops","G","feel",414,{mood="doubt",strength=.39}},
        {"plain","M","feel",467,{mood="proud",strength=.13}},
        {"checkit","M","look",531,{to="lid",cheat=22}},
        {"follow","G","look",541,{to="lid",cheat=8}},
        {"offer","M","look",587,{to="G",cheat=12}},
        {"policy","M","blink",615},
        {"backagain","G","look",702,{to="M",cheat=12}},
        {"ref","M","look",751,{to={.268,.932,.664},cheat=13}},
        {"sizes","G","look",771,{to="M.chest",cheat=13}},
        {"upagain","M","look",783,{to="G",cheat=12}},
        {"sums","G","blink",805},
        {"works","G","look",830,{to="lid",cheat=8}},
        {"doubts","G","feel",852,{mood="neutral"}},
        {"yes","M","look",919,{to="lid",cheat=16}},
        {"down","M","look",940,{to={.23,.695,1.09},cheat=7}},
        {"draw","M","hand",946,{side="R",to="gun",grip="pistol",rise=0,["until"]=1001,fall=0}},
        {"kick","M","lean",980,{values={bx=-3},rise=3,fall=11}},
        {"wait","G","look",992,{to="ceiling",cheat=12}},
        {"what","G","blink",1100},
        {"quietly","G","look",1109,{to="lid",cheat=12}},
        {"bottle","M","look",1102,{to="lid",cheat=22}},
        {"press","M","hand",1141,{side="L",to="plunger",grip="tap",offset={0,.003,0},rise=29,arc=.275,["until"]=1158,fall=24}},
        {"above","M","look",1174,{to="ceiling",manner="snap",cheat=8,share=.94,free=1}},
        {"alarm","G","look",1177,{to="ceiling",manner="snap",cheat=7,share=.94,free=1}},
        {"hatch","G","look",1210,{to={-1.365,2.09,.58},manner="whole",cheat=13}},
        {"falls","G","look",1243,{to="cloth",manner="whole",cheat=17}},
        {"top","G","look",1277,{to={-1.365,1.43,.58},manner="whole",cheat=12}},
        {"falls2","M","look",1227,{to="cloth",cheat=14}},
        {"gape","G","feel",1273,{mood="quizzical",strength=.51}},
        {"tiny","G","look",1308,{to="M",cheat=12,head=18,eyes=6}},
        {"fee","M","look",1359,{to="G",cheat=12}},
        {"tally","G","feel",1398,{mood="doubt",strength=.37}},
        {"waitforit","M","blink",1506},
        {"bill","M","nod",1539,{strength=.38}}
    }
}
return scene
