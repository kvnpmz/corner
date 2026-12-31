local a=require("acting")
local final=require("final")
local delay=final.extra
local shots={}
local function cut(id,at,people,cam,y,place)
    local visible=array{}
    for k in people:gmatch(".") do visible[#visible+1]=k end
    shots[#shots+1]={at=at,id=id,visible=visible,set=place or "hall",camera=cam,subtitles=y or 1030}
end
cut("bet",0,"G","start")
cut("stake",22,"G","tray",1030)
cut("coupe",56,"","car",1030,"street")
cut("confidence",85,"G","gus")
cut("charity",115,"M","marv")
cut("terms",181,"G","gus")
cut("field",231,"TGM","front")
cut("proof",287,"G","gus")
cut("bottle",320,"","jar",1030,"bath")
cut("empty",384,"M","marv")
cut("correction",412,"G","close")
cut("glass",440,"","jar",1030,"bath")
cut("rule",469,"M","marv")
cut("champion",509,"T","champ")
cut("ask",545,"G","gus")
cut("left",585,"M","marv")
cut("called",616,"G","pivot")
cut("attention",653,"T","champ")
cut("bid",687,"G","bid")
cut("no",758,"T","champ")
cut("double",795,"G","bid")
cut("again",839,"T","champ")
cut("wants",866,"M","read")
cut("ride",909,"G","bid")
cut("yes",979,"T","champ")
cut("nice",1012,"M","read")
cut("damn",1047,"G","gus")
cut("distracted",1108,"M","read")
cut("bookmark",1151,"M","reply")
cut("phone",1181,"M","phone")
cut("join",1221,"TGM","front")
cut("wrestle",1240,"TM","pin")
cut("salute",final.salute,"","trophy",nil,"rostrum")
cut("award",final.award,"","winner")
cut("won",1304+delay,"G","gus")
cut("reclaim",1358+delay,"M","pickup",1030)
cut("never",1395+delay,"G","close")
cut("clock",1465+delay,"M","marv")
cut("next",1531+delay,"M","read")
return {version=1,title="The Other Arm",["end"]=1623+delay,
    actors=ordered{"M",{stand={.407,-.15,-68},idle="calm"},"G",{stand={-.055,-.639,4},idle="still"},"T",{stand={-.47,.077,83},idle="still"}},
    base=a.base,shots=shots,
    moments={ring=37,crack=449,rest=1211,lock=1244,bell=1257,hit=1278,
        pop=final.pop,crown=final.land,lift=1360+delay,skip=1600+delay},
    cameras={
        front={0,1.78,2.19,0,1.357,0,60},
        start={.18,1.58,.736,-.064,1.518,-.525,39},
        tray={-.169,1.649,-.132,-.219,1.193,-.298,43},
        car={from={1.25,.887,7.42,-.27,.66,.27,55},to={1.25,.77,7.14,-.27,.69,.27,55},at=56,over=28},
        gus={.132,1.685,.64,-.054,1.588,-.526,37},
        close={.147,1.694,.566,-.03,1.637,-.536,32},
        pivot={-.044,1.596,.594,-.05,1.56,-.529,39},
        bid={-.131,1.633,.714,-.056,1.544,-.533,39},
        jar={.018,.12,.572,0,-.009,0,44},
        marv={-.814,1.64,-.205,.33,1.536,-.105,37},
        read={-.865,1.632,.335,.307,1.456,.02,48},
        reply={-.62,1.676,.054,.32,1.577,-.087,36},
        champ={.806,1.654,.102,-.384,1.53,.087,39},
        phone={-.034,1.578,.948,.223,1.337,.276,42},
        pickup={from={-.034,1.578,.948,.223,1.268,.276,49},
            to={-.034,1.578,.948,.223,1.337,.276,47},at=1362+delay,over=27},
        trophy={-.202,1.384,1.139,-.160,1.326,.553,44},
        winner={from={-.192,1.43,.904,.18,1.354,.317,45},
            to={-.035,1.28,.801,.257,1.244,.318,36},at=final.award,over=15},
        pin={.028,1.896,-1.117,0,1.372,-.078,50}
    },
    subtitles={
        bet={"Marv,","I bet our pink coupe","on your goon arm."},
        charity={"Gus, this is a charity","arm wrestling match."},
        lose={"I know.","You lose,","the champ gets our car."},
        bottle={"I saw you crush","a bottle of lotion","with your right hand."},
        rule={"Defending champ","gets to pick which arm we use."},
        offer={"Champ,","can I buy back the car","for 500 bucks?"},
        walk={"Could you at least","drop us off at the agency?"},
        scroll={"Marv,","would you put your damn phone down?"},
        pin={"You just pinned the champ","with your left hand."},
        done={"My right clocks out when","the video's done."},
        next={"My left holds the phone","while I find the next one."}
    }
}
