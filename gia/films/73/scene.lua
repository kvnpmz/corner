local fair=require("fair")
local cameras={
    midway={from={-2.97,1.691,2.9,-.002,1.384,2.9,47},to={-2.76,1.614,2.9,0,1.376,2.9,46}},
    marksman={-.63,1.495,1.62,.012,1.429,.462,46},
    sweep={-2.56,1.579,2.9,0,1.34,2.90,46},
    alone={from={-1.466,1.447,2.9,0,1.25,2.90,42},to={-1.245,1.387,2.9,0,1.26,2.90,42}},
    victor={-.10,1.53,1.68,0,1.395,.22,44},
    cross={.93,1.373,1.842,-.416,1.398,.06,30.5},
    marv={-.438,1.635,1.136,.423,1.557,.052,32},
    agent={.025,1.658,1.28,.414,1.546,.075,33},
    account={-.002,1.622,1.198,.415,1.586,.065,31},
    gus={.38,1.64,.984,-.397,1.558,-.049,33},
    thin={.384,1.61,.874,-.401,1.586,-.068,31},
    lena={.798,1.612,.421,-.311,1.558,1.137,34},
    tour={.965,1.533,.324,-.316,1.47,1.139,34.5},
    math={from={.818,1.614,.415,-.318,1.55,1.144,34},to={.646,1.64,.468,-.318,1.577,1.14,32.7},at=909,over=74},
    date={.64,1.656,.463,-.316,1.566,1.131,33.3},
    curb={from={3.51,2.62,7.19,-.09,.975,.765,49},to={3.31,2.51,6.98,-.08,.988,.821,48}},
    spin={-.048,1.521,1.688,-.033,1.259,.676,47},
    silver={from={-.216,1.455,1.421,.195,1.544,.549,44},to={-.169,1.495,1.327,.195,1.584,.549,42}},
    file={.223,.893,1.187,.012,-.047,.117,36},
    hole={from={0,-.036,.398,0,-.036,.007,43},to={0,-.032,.281,0,-.032,.023,36},at=499,over=22},
    bird={.02,.237,1.193,.02,.094,0,42},
    rescue={-.185,1.261,1.156,-.065,-.038,.16,33},
    blink={.003,1.421,1.331,-.159,1.297,.67,34},
    pair={1.06,1.644,.755,-.063,1.47,.017,45.5},
    together={-.759,1.408,1.846,.338,1.435,.094,34}
}
local shots={}
local function cut(id,at,actor,lens,where,sub,hold)
    local visible=actor=="both" and {"G","M"} or actor and {actor} or array{}
    shots[#shots+1]={id=id,at=at,visible=visible,camera=lens,set=where or "parlor",subtitles=sub or 1038,hold=hold}
end
cut("suspect",0,"G","cross")
cut("clock",98,"M","marv")
cut("deadline",158,"G","gus")
cut("lodgings",231,nil,"curb","front")
cut("spin",273,nil,"spin")
cut("solution",303,"R","tour")
cut("flaw",341,"M","agent","parlor",824)
cut("reflection",379,"M","silver","parlor",824)
cut("file",417,"R","tour")
cut("shut",459,nil,"file","drawer")
cut("watchful",499,nil,"hole","drawer",1020)
cut("object",537,"R","lena")
cut("history",569,"M","agent")
cut("unimpressed",613,"G","thin")
cut("request",649,"M","account")
cut("alternate",703,"R","lena")
cut("checklist",754,"M","agent")
cut("description",796,"R","date")
cut("reconsider",849,"G","gus")
cut("count",875,"R","math")
cut("first",999,nil,"bird","sea")
cut("second",1018,nil,"bird","lodge")
cut("third",1035,nil,"bird","suite")
cut("realize",1053,"G","thin")
cut("credit",1104,"M","marv")
cut("fairground",fair.start,nil,"midway","range")
cut("cork",fair.aim,"M","marksman","stall")
cut("duck",fair.flight,nil,"sweep","range")
cut("survivor",1250,nil,"alone","range")
cut("trophy",fair.prize,"M","victor","stall")
cut("terms",1145,"R","date")
cut("business",1248,"both","pair")
cut("accept",1297,"M","marv")
cut("releaseBird",1321,nil,"rescue","drawer")
cut("wonder",1375,"G","gus")
cut("custom",1433,"M","marv")
cut("team",1510,"M","together")
cut("wink",1570,nil,"blink","parlor",nil,"Wait for the wooden eyelid to come back up.")
for _,shot in ipairs(shots) do
    if shot.set=="parlor" or shot.set=="drawer" then
        if shot.at>=fair.start then shot.at=fair.after(shot.at) end
    end
end
local scene={moments={bang=fair.fire,firstHit=fair.left,secondHit=fair.right},version=1,title="The Wingman",["end"]="line.price.end+39",
 actors=ordered{
 "M",{stand={.52,0,-34},idle="calm"},
 "G",{stand={-.52,-.1,35},idle="still"},
 "R",{stand={-.38,1.21,144},idle="calm"}
 },cameras=cameras,shots=shots,
 subtitles={
    wood={"Marv,","you won't goon in front of a wooden duck?"},
    witness={"We need a safe house today","or our witness sleeps in the car."},
    prague={"I was a decoy in Prague.","I saw everything."},
    bald={"No.","He's bald."},
    supper={"Dinner tomorrow.","Leave your wingman at home."},
    wine={"Some guys buy flowers.","Some guys buy wine."},
    twice={"Marv, you've asked me to show you","6 houses twice."}
 },
 marks={bill={.075,1.352,.63},lock={0,1,.44},glass={.16,1.574,1.39},street={-.96,1.24,1.65}},
 actions={
 {"accuse","G","look",0,{to="M",already=true,cheat=7,share=.65}},
 {"stuck","M","look",0,{to="bill",already=true}},
 {"sell","R","look",0,{to="M",already=true}},
 {"traitor","G","look",26,{to="bill",manner="snap"}},
 {"ask","G","look",54,{to="M",cheat=8,share=.63}},
 {"what","G","feel",65,{mood="doubt",strength=.45,over=19}},
 {"blame","M","look",114,{to="G",cheat=13,share=.59}},
 {"clocked","M","blink",147},
 {"where","G","feel",155,{mood="neutral",over=18}},
 {"partner","G","nod",197,{strength=.44}},
 {"see","G","look",214,{to="street",cheat=13}},
 {"newlook","M","look",308,{to="R"}},
 {"merit","R","feel",321,{mood="warm",strength=.31}},
 {"find","M","look",352,{to="glass",manner="snap"}},
 {"bluff","R","feel",405,{mood="neutral"}},
 {"fetch","R","look",439,{to="bill"}},
 {"down","M","look",483,{to="lock"}},
 {"decoy","R","look",531,{to="M"}},
 {"suggest","R","feel",549,{mood="quizzical",strength=.38}},
 {"filed","M","look",545,{to="R"}},
 {"there","M","nod",593,{strength=.37}},
 {"again","G","look",573,{to="M",cheat=8,share=.63}},
 {"nothing","G","blink",632},
 {"want","M","lean",669,{values={bx=3.2},rise=16,hold=10,fall=15}},
 {"offer","R","feel",706,{mood="neutral"}},
 {"offerHead","R","nod",722,{strength=.55}},
 {"check","M","expression",767,{values={brow=.26,smile=0}}},
 {"wait","R","blink",815},
 {"level","R","feel",826,{mood="amused",strength=.31}},
 {"listen","G","look",831,{to="R",cheat=9}},
 {"unsure","G","look",858,{to="M",manner="snap",cheat=7,share=.65}},
 {"remember","R","look",887,{to="bill",manner="slow"}},
 {"pieces","R","feel",935,{mood="doubt",strength=.56}},
 {"common","R","look",948,{to="M",manner="snap"}},
 {"gotit","G","look",1017,{to="bill"}},
 {"you","G","look",1064,{to="M",cheat=8,share=.62,manner="snap"}},
 {"paid","G","feel",1071,{mood="doubt",strength=.63}},
 {"honor","M","look",1082,{to="G",cheat=14,share=.6}},
 {"salute","M","nod",1128,{strength=.38}},
 {"rangeLook","M","look","shot.fairground.start+12",{to={0,1.376,2.9}}},
 {"straight","M","look","shot.duck.start+47",{to={0,0}}},
 {"admire","M","look","shot.trophy.start+8",{to={-15,-33}}},
 {"understand","R","feel",1142,{mood="amused",strength=.82,over=24}},
 {"lady","M","look",1168,{to="R"}},
 {"condition","R","look",1206,{to="bill",manner="snap",cheat=9}},
 {"finish","R","look",1229,{to="M",manner="snap"}},
 {"sober","G","feel",1232,{mood="neutral"}},
 {"agency","G","look",1239,{to="M",share=.84}},
 {"enough","G","hand",1262,{pose="open",side="L",rise=21,["until"]=1294,fall=14}},
 {"both","M","look",1265,{to="G",cheat=14,share=.59}},
 {"signed","M","nod",1310,{strength=.34}},
 {"low","M","look",1314,{to="lock",manner="snap"}},
 {"takeback","M","look",1402,{to="G",cheat=14,share=.6}},
 {"money","G","look",1365,{to="bill",manner="snap"}},
 {"buy","G","look",1399,{to="M",cheat=9,share=.61}},
 {"puzzle","G","feel",1399,{mood="doubt",strength=.7}},
 {"receipt","M","blink",1417},
 {"bargain","M","look",1509,{to="bill"}},
 {"toGus","M","look",1540,{to="G",cheat=14,share=.60}},
 }}
for _,cue in ipairs(scene.actions) do
    if type(cue[4])=="number" and cue[4]>=1142 then
        cue[4]=fair.after(cue[4])
        local a=cue[5]
        if a and a["until"] then a["until"]=fair.after(a["until"]) end
    end
end
return scene
