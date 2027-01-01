local cast=require("signals")
local s={version=1,title="Special Delivery",["end"]=1608,base=cast.face,
 actors=ordered{"M",{stand={-.37,0,16},idle="calm",strength=.59},"G",{stand={.37,0,-18},idle="still",strength=.71},"E",{stand={0,0,0},idle="tense",strength=.74}},
 moments={bang=cast.bang,lever=955,brake=1056,pearl=1083},
 cameras={
    line={from={.034,4.27,9.33,0,1.791,-10,55},to={.011,4.02,7.872,0,1.79,-10,54},curve="linear"},
    two={0,1.64,2.91,0,1.27,.02,47.5},
    m={.32,1.618,1.21,-.348,1.562,.046,34.3},
    g={-.38,1.64,1.17,.34,1.558,.038,34},
    dry={.12,1.545,1.064,-.341,1.612,.039,32},
    cost={-.1,1.52,1.396,.34,1.515,.027,38.3},
    low={.031,1.446,1.59,-.36,1.47,.073,39},
    hand={-.22,1.638,1.674,.32,1.434,.1,40.5},
    high={-.352,1.788,1.33,.34,1.526,.087,34},
    wave={-.286,1.51,1.66,-.21,1.498,.12,40.6},
    launch={-.61,1.031,2.576,-.459,1.535,.068,36},
    cut={-.058,1.45,1.165,-.241,1.582,.155,41},
    sum={from={.451,1.615,1.456,-.357,1.522,.033,35},to={.265,1.62,1.193,-.345,1.564,.03,34},at=1458,over=66},
    cab={.206,1.50,1.474,-.036,1.474,.056,41.2},
    wet={from={-.064,1.644,.926,.001,1.682,.018,31.7},to={-.062,1.647,.853,.003,1.683,.024,31.4}},
    visor={-.058,1.62,1.142,0,1.66,.071,30.5},
    throttle={-.734,1.524,.824,-.148,1.242,.392,39},
    engine={from={-4.41,.76,8.52,.573,1.885,-.33,49},to={-4.04,.735,7.53,.521,1.835,-.29,49}},
    start={from={-3.56,.338,7.37,.185,1.894,0,45.8},to={-3.56,.338,6.816,.185,1.894,0,45.8},at=968,over=35},
    cap={.195,.252,.4,.052,.027,.059,41},
    detail={.303,.138,.298,.097,.015,.091,30},
    label={.139,.324,.292,.084,-.001,.092,38.7},
    tank={from={.055,1.31,7.15,0,2.48,1.17,53},to={.449,1.35,11.729,0,2.666,1.2,52.5},at=1545,over=49}
 },
 shots={},
 subtitles={closed={"You closed the freight line","for a goon break?"},cost={"Open the line.","We're losing","$1 million an hour."},help={"You did your best.","I called in a professional."},
 train={"You used a freight train","to squeeze out 1 drop","of goon lotion."}},
 actions={
    {"audit","G","blink",159,{width=3}},{"refuse","M","nod",250,{strength=.38}},{"frustration","G","blink",323,{width=3.5}},
    {"credit","M","nod",417,{strength=.51}},{"focus","E","blink",538,{width=3}},{"math","G","blink",786,{width=3.1}},
    {"decision","E","blink",882,{width=2.8}},{"ready","M","blink",928,{width=2.5}},
    {"hiss","G","blink",1162,{width=3}},{"nothing","M","nod",1261,{strength=.29}},
    {"logic","G","blink",1319,{width=3}},{"recall","M","blink",1475,{width=3.3}}
 }}
local function cut(id,at,who,camera,place,y,hold)
    local names=who=="MG" and {"M","G"} or who and {who} or array{}
    s.shots[#s.shots+1]={id=id,at=at,visible=names,camera=camera,set=place or "road",subtitles=y or 1020,hold=hold}
end
cut("red",0,nil,"line","valley")
cut("break",43,"G","g")
cut("clock",84,"M","m")
cut("partners",128,"MG","two")
cut("loss",170,"G","cost")
cut("terms",237,"M","low")
cut("sore",303,"G","hand",nil,1040)
cut("professional",392,"M","m")
cut("arrival",461,nil,"engine","grade")
cut("specialist",522,"E","cab","cabin")
cut("why",584,"G","cost")
cut("sweat",615,"E","wet","cabin")
cut("station",656,"M","m")
cut("distance",704,"M","wave")
cut("four",762,"G","g")
cut("risk",817,"M","dry")
cut("count",865,"E","visor","cabin")
cut("starter",892,"M","launch")
cut("power",944,"E","throttle","cabin")
cut("roll",965,nil,"start","grade")
cut("halt",1005,"M","cut")
cut("pinch",1023,nil,"cap","rail")
cut("single",1065,nil,"detail","rail")
cut("reckoning",1121,"G","high")
cut("travel",1200,nil,"label","rail",1030,"Hold on the evidence while Gus counts the drop.")
cut("empty",1253,"M","dry")
cut("order",1292,"G","g")
cut("where",1363,"MG","two")
cut("blame",1425,"M","sum")
cut("delivery",1536,nil,"tank","siding")
return s
