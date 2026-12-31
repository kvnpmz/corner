local crew=require("crew")
local flare=require("flare")
local shots={}
local function lens(id,time,cast,view,sub)
    local people=cast=="MG" and {"G","M"} or cast and {cast} or array{}
    shots[#shots+1]={id=id,at=time,camera=view,visible=people,subtitles=sub or 1036,set="lake"}
end
local cameras={
 drift={0,1.969,3.314,0,.932,.39,52},
 scoop={-.11,1.355,1.489,-.337,1.062,.097,46},
 pair={0,1.54,2.955,0,.885,.043,54},
 pink={-.352,.788,1.63,-.174,.466,.843,37},
 marv={-.373,1.365,1.158,.358,1.202,.025,31},
 gus={.364,1.335,1.11,-.357,1.191,.036,32},
 pail={.096,1.46,1.452,-.301,1.077,.131,42},
 reach={-.456,1.492,1.239,.353,1.168,.097,35},
 nudge={-.081,1.479,1.62,-.08,.661,.686,49},
 lift={.083,1.11,1.358,.058,.792,.511,46},
 cap={-.05,1.245,1.028,.037,.932,.43,37},
 work={-.245,1.454,1.347,.234,1.01,.408,43},
 lashing={.159,1.591,1.113,.215,.891,.472,40},
 brow={.142,1.481,1.125,-.356,1.204,.035,31},
 business={-.211,1.244,1.066,.361,1.215,.05,32},
 quote={.145,1.212,1.211,-.359,1.161,.09,35},
 reveal={from={.41,2.311,2.011,.132,.862,.654,54},to={.04,3.47,1.384,.022,.729,.691,55},curve="ease",at=1013,over=52},
 leak={-1.527,.848,1.103,-.94,.591,.437,43},
 sink={from={-1.121,2.549,2.757,-.124,.851,.23,50},to={-.347,1.731,2.645,-.023,1.077,.288,51}},
 grab={.238,1.832,.954,-.286,1.106,.317,37},
 rescue={.083,1.34,1.421,-.361,1.18,.126,40},
 hero={-.26,1.369,1.305,.357,1.19,.092,34},
 thanks={.322,1.33,1.104,-.349,1.23,.046,30},
 ender={-.26,1.33,1.19,-.418,1.125,.132,43},
 signal={.83,1.236,1.86,.57,1.312,.075,41},
 sky=flare.sky
}
lens("scoop",0,"G","scoop")
lens("dinghy",39,"MG","pair")
lens("drifter",74,"G","pink")
lens("last",102,"M","marv")
lens("miles",145,"G","gus")
lens("both",191,"MG","pair")
lens("orders",221,"G","pail")
lens("reply",302,"M","reach")
lens("catch",344,"MG","nudge","high")
lens("lift",376,"M","lift","high")
lens("check",403,"M","marv")
lens("closed",430,"M","cap")
lens("buoyant",454,"M","work")
lens("tie",489,"M","lashing","high")
lens("handles",547,"G","brow")
lens("doubt",606,"MG","pair")
lens("missing",642,"G","gus")
lens("builder",690,"M","business")
lens("budget",735,"G","quote")
lens("rate",836,"M","marv")
lens("purchase",904,"G","brow")
lens("bargain",954,"M","business")
lens("count",1007,"MG","reveal",1039)
lens("delivery",1090,"G","gus")
lens("tide",1140,"G","leak")
lens("daybreak",1176,"M","marv")
lens("under",1214,"MG","sink")
lens("takeit",1261,"M","hero")
lens("catchhold",1297,"G","grab","high")
lens("alive",1346,"G","rescue")
lens("friends",1386,"MG","drift")
lens("forhim",1446,"G","thanks")
lens("free",1509,"M","hero")
lens("again",1572,"G","ender")
lens("signal",1620,"M","signal")
lens("request",flare.cut,nil,"sky")
return {
 version=1,title="Some Assembly Required",["end"]="line.rhyme.end+205",moments={bang=flare.fire},shots=shots,cameras=cameras,base=crew.base,
 actors=ordered{"M",{sit={.425,-.146,-22},idle="calm"},"G",{sit={-.425,-.146,22},idle="still"}},
 subtitles={sinking={"We're sinking, Marv.","Let the goon lotion go."},bail={"We're 3 miles from shore.","Grab a bucket and help me bail."},rhyme={"I goon for me.","You float for free."}},
 actions={{"beat","G","blink",595},{"wait","M","blink",672},{"settles","G","blink",1574}}
}
