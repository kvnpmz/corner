local cuts={}
local function take(id,f,visible,camera,set,cap)
    local who=visible=="pair" and {"M","G"} or visible and {visible} or array{}
    cuts[#cuts+1]={id=id,at=f,visible=who,camera=camera or id,set=set or "shop",subtitles=cap or 1018}
end
take("receipt",0,"G")
take("target",36,nil,"target","range")
take("fire",68,"G","fire","range")
take("smash",91,nil,"impact","range")
take("wrist",106,"G")
take("synced",128,"M","marv","shop",872)
take("cancel",160,"G","gus","shop",872)
take("customer",218,"C","desk")
take("federal",295,"pair","counter")
take("question",351,"C","clerk")
take("confess",381,"G","tight","shop",872)
take("again",434,"G","wrist")
take("told",463,"G","gus","shop",872)
take("verify",496,"M","across","shop",872)
take("answer",538,"G","side","shop",872)
take("verdict",567,"M","across","shop",872)
take("greeting",603,"C","desk")
take("history",654,"pair","counter")
take("duration",726,"C","clerk")
take("alibi",769,"G","gus","shop",872)
take("snoring",806,"M","across","shop",872)
take("why",837,"G","side","shop",840)
take("reason",899,"M","quiet","shop",853)
take("beaten",953,"G","turn","shop",872)
take("press",1041,"C","press")
take("newplans",1059,"C","desk")
take("silence",1109,"G","wrist")
take("relief",1144,"G","tight","shop",872)
take("bonus",1200,"C","desk")
take("choose",1271,"C","clerk")
take("private",1322,"pair","small")
take("order",1371,"G","order")
take("curb",1401,"pair","city","street")
take("first",1444,"M","first","street")
take("second",1478,"pair","same","street")
take("caught",1523,"G","side","street",838)
take("rhyme",1564,"M","last","street",831)
take("pairing",1664,"pair","same","street")
local scene={version=1,title="Family Plan",["end"]=1707,shots=cuts,
    actors=ordered{"M",{stand={.337,0,-14},idle="calm",tempo=.91},"G",{stand={-.337,0,14},idle="still",tempo=.96},"C",{stand={0,1.342,180},idle="calm"}},
    cameras={
        receipt={-.103,1.607,1.408,-.35,1.523,.069,39},
        target={-.355,1.501,2.116,-.338,1.441,2.64,38},
        fire={-.229,1.628,.209,-.296,1.435,.727,49},
        impact={-.388,1.473,2.178,-.331,1.453,2.64,49},
        wrist={-.555,1.594,.86,-.334,1.251,.355,35},
        marv={-.123,1.649,1.25,.34,1.554,.046,34},
        gus={.051,1.673,1.306,-.343,1.543,.032,36},
        desk={-.188,1.669,-.35,.047,1.476,1.242,43},
        clerk={-.228,1.671,.161,.005,1.554,1.318,37},
        small={0,1.891,1.254,0,1.487,.207,90},
        counter={0,1.641,2.54,0,1.341,.077,50},
        tight={-.069,1.667,1.19,-.354,1.595,.05,35},
        across={-.515,1.655,.989,.302,1.568,.067,35},
        side={.534,1.632,.989,-.312,1.563,.055,35},
        quiet={from={-.539,1.663,.99,.299,1.559,.042,35},to={-.496,1.654,.876,.299,1.559,.042,33},curve="ease"},
        turn={from={.561,1.651,1.074,-.31,1.559,.056,36},to={.196,1.654,1.192,-.344,1.55,.052,36},at=970,over=39},
        press={.093,1.467,.81,.33,1.075,.875,43},
        order={-.647,1.609,.063,-.472,1.33,.29,55},
        city={from={-1.47,1.85,4.41,.048,1.115,-.32,56},to={-.78,1.65,3.592,.012,1.173,-.246,49},curve="ease"},
        first={.004,1.451,1.144,.132,1.36,.331,35},
        same={-.028,1.483,1.18,0,1.342,.331,35},
        last={-.532,1.637,1.061,.299,1.553,.054,34}
    },
    subtitles={shotit={"I shot my phone","to shut off his goon alarm."},names={"Which line is yours,","Honey or Sugar?"},date={"Happy anniversary.","Your first call was 5 years ago today."},split={"Done.","Separate accounts."}},
    moments={bang=86,alarm=107,repeatbeep=435,key=1052,off=1060,radio=1401,show=1506,touch=1687},
    base=require("players").base,actions={}
}
local blinks={M={146,314,596,679,866,1010,1172,1328,1437,1608},G={99,206,365,453,532,705,820,966,1151,1295,1417,1560},C={259,383,616,736,1053,1214,1323}}
for _,k in ipairs{"M","G","C"} do
    for i,f in ipairs(blinks[k]) do
        scene.actions[#scene.actions+1]={"lid"..k..i,k,"blink",f,{width=6}}
    end
end
return scene
