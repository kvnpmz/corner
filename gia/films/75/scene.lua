local theatre=require("performance")
local cameras={
    order={.022,1.35,1.03,-.377,1.295,.025,41},
    pair={0,1.41,2.58,0,1.054,.07,56},
    left={.19,1.33,1.32,-.39,1.249,.04,37},
    straight={-.348,1.34,1.03,-.39,1.344,.04,37},
    blank={from={-.298,1.342,1.135,-.345,1.29,.05,37},to={-.337,1.347,.68,-.39,1.363,.05,35}},
    right={-.16,1.36,1.34,.39,1.201,.048,36},
    sure={.215,1.305,1.1,.387,1.246,.035,35},
    doc={.11,1.42,1.17,0,1.61,.01,44},
    docup={-.217,1.707,.956,0,1.683,.05,44},
    panic={from={.128,1.66,.93,0,1.639,.023,39},to={.084,1.66,.79,0,1.639,.023,39}},
    lift={0,1.37,3.31,0,1.22,.01,53},
    enter={from={-.028,1.443,1.885,-.237,1.546,.033,39},to={-.063,1.563,1.423,-.261,1.568,.05,38},at=548,over=39},
    catch={-.699,1.49,1.442,-.419,1.492,.143,42},
    two={0,1.596,2.287,0,1.409,0,49},
    full={from={0,1.655,3.02,0,1.26,0,52},to={0,2.69,2.52,0,1.405,-.115,50},at=1028,over=50},
    lock={from={0,.561,.413,0,.014,.024,55},to={0,.468,.337,0,.009,.014,55},at=120,over=31},
    deal={from={0,.641,.515,0,.03,.094,56},to={0,.714,.543,0,0,.18,54},at=1192,over=31},
    bar={0,.614,.442,0,.003,.035,55},
    tray={0,.714,.543,0,0,.18,54},
    prize={0,.286,.603,0,-.034,.39,45},
    detail={-.053,.32,.314,0,.093,0,50},
    patch={-.039,.031,.605,0,.026,.017,46},
    look={-.272,1.293,1.05,.39,1.222,.028,32},
    finish={from={-.28,1.35,1.22,.39,1.195,.033,35},to={-.24,1.365,1.098,.39,1.23,.03,35},at=1513,over=49}
}
local shots={}
local function take(id,at,view,cast,place,sub,hold)
    local v=array{}
    for k in cast:gmatch(".") do v[#v+1]=k end
    shots[#shots+1]={id=id,at=at,camera=view,set=place or "clinic",visible=v,subtitles=sub,hold=hold}
end
take("orders",0,"order","G")
take("wires",82,"pair","GM")
take("captive",120,"lock","","bridge",1040)
take("reader",153,"doc","D","doctor",822)
take("channels",208,"patch","","socket",1040)
take("control",242,"left","G")
take("seed",303,"right","M")
take("concentrate",356,"blank","G")
take("vacant",399,"lift","","cab",1040,"Leave the doors open long enough to verify Nobody in it before the first interruption.")
take("confirm",478,"docup","D","doctor")
take("arrival",504,"lift","","cab")
take("first",545,"enter","M","cab")
take("shut",608,"straight","G")
take("reach",653,"catch","M","cab")
take("someone",696,"docup","D","doctor")
take("twin",729,"two","MB","cab",1040)
take("polite",777,"sure","M")
take("distress",825,"doc","D","doctor",1040)
take("glance",853,"sure","M")
take("target",871,"prize","","bridge",1040)
take("isolation",893,"patch","","socket",1040)
take("commute",948,"look","M")
take("caught",997,"straight","G")
take("capacity",1016,"full","MBCFHJK","cab",1040)
take("origin",1087,"panic","D","doctor",1040)
take("guilty",1135,"order","G")
take("price",1155,"right","M")
take("terms",1191,"deal","","bridge",240)
take("concession",1228,"docup","D","doctor",240)
take("slide",1251,"tray","","bridge",240)
take("beg",1291,"panic","D","doctor",1040)
take("keyway",1320,"detail","","bridge")
take("release",1355,"bar","","bridge")
take("relief",1380,"patch","","socket")
take("question",1406,"left","G")
take("answer",1462,"finish","M")
take("bell",1572,"straight","G")
return {version=1,title="Going Up",["end"]=1610,
 actors=ordered{
    "M",{sit={.39,0,-14},seat=.52,idle="calm"},
    "G",{sit={-.39,0,14},seat=.52,idle="still"},
    "D",{stand={0,0,0},idle="calm"},
    "B",{stand={.276,-.088,0},idle="still"},
    "C",{stand={0,-.55,0},idle="still"},
    "F",{stand={-.568,-.55,0},idle="calm"},
    "H",{stand={.568,-.55,0},idle="still"},
    "J",{stand={-.275,-1.045,0},idle="still"},
    "K",{stand={.275,-1.045,0},idle="calm"}},
 cameras=cameras,shots=shots,base=theatre.base,
 moments={ding=512,stop=674,second=729,unplug=929,traffic=1018,toss=1255,unlock=1355,off=1394,again=1576},
 actions={
    {"take_lift","M","place",505,{stand={-.28,0,0}}},
    {"back","M","place",777,{sit={.39,0,-14},seat=.52}},
    {"again","M","place",1016,{stand={-.28,0,0}}},
    {"return","M","place",1087,{sit={.39,0,-14},seat=.52}}
 },
 subtitles={
    vault={"He's reading our minds","to steal the vault code."},
    empty={"Empty elevator.","Nobody in it."},
    board={"Oh God.","Marv just got on."},
    bargain={"Key to these cuffs, Doc.","I'll unplug Gus."},
    quit={"Take it.","Forget the vault.","Get them out of my head!"}
 }
}
