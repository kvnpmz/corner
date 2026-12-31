local list=require("list")
local scene={version=1,title="Proof of Life",["end"]="line.trade.end+58",
 actors=ordered{"M",{sit={-.44,0,21},idle="calm",strength=.78},"G",{sit={.44,.04,-25},idle="still"}},
 subtitles={refused={"The hotel won't give me","another hour to goon."},desk={"Front desk?","Special Agent Marv","on federal business."},
  maid={"If that maid walks in,","she's gonna need therapy."},fine={"I'm fine.","I can leave whenever I want."},
  keys={"He can't leave.","I've got his car keys."},trade={"You walk out alive.","I goon","till 5."}},
 moments={ring=347,setdown=232,flash=1086,jingle=1056,unlatch=1554},
 cameras={
    room={0,1.51,3.25,0,1.145,0,40},
    marv={.15,1.28,1.32,-.397,1.17,.095,38},
    gus={-.35,1.26,1.18,.395,1.18,.095,31},
    clerk={-.065,1.32,1.25,-.38,1.19,.14,31},
    caution={-.51,1.35,1.17,-.351,1.204,.143,32},
    explain={.254,1.21,1.19,-.343,1.165,.114,34},
    order={-.17,1.28,1.42,.37,1.154,.137,32},
    help={from={-.32,1.27,1.49,.386,1.133,.13,35},to={-.294,1.275,1.16,.386,1.189,.13,33}},
    bidding={from={.128,1.26,1.356,-.364,1.178,.12,33},to={.116,1.26,1.17,-.364,1.214,.12,32}},
    value={-.30,1.32,1.12,.374,1.2,.129,28},
    pair={0,1.38,3,0,1.155,0,43},
    tiny={from={.186,1.237,1.217,-.359,1.187,.135,34},to={.155,1.244,1.061,-.362,1.208,.135,31.5},at=1475,over=58},
    tray={from={.156,1.47,.292,.088,.76,.52,36},to={.033,1.47,.31,.01,.76,.495,36}},
    passage={0,1.24,3.25,0,1.038,.26,42},
    lookup={-.18,1.32,1.30,.38,1.155,.122,34},
    outside={from={1.83,8.35,8.62,0,1.08,-.8,51},to={.97,7.6,7.44,0,1.04,-.55,50}},
    out={from={0,1.61,1.685,0,1.41,-.38,41},to={0,1.67,2.26,0,1.549,.92,41},curve="linear"}
 },
 props={phone={at="M.ear.L",by="ear",turn={0,-3,-45},solid={box={.032,.19,.028},at={0,-.095,0}},spots={ear={0,.091,-.048}},set="suite"}},
 shots=array{},actions={
    {"takephone","M","hand",0,{side="L",to="phone",grip="handset",rise=0,wrist={.078,.006,.045},fwd={-1,0,0},elbow={.78,-1,.22},shape="hold"}},
    {"appeal","M","look",0,{to={32,1},already=true}},
    {"watch","G","look",0,{to={-29,0},already=true}},
    {"label","M","hand",0,{side="R",pose="show",wrist={.004,.002,.251},rise=0}},
    {"pitch","M","hand",45,{side="R",pose="show",wrist={.005,.037,.236},rise=15}},
    {"disbelief","G","feel",58,{mood="doubt",strength=.44,over=11}},
    {"glance","G","look",65,{to={-19,-13},manner="eyes"}},
    {"skeptic","G","look",84,{to={-33,0},manner="sidelong"}},
    {"patience","M","feel",108,{mood="proud",strength=.16}},
    {"raise","G","feel",137,{mood="quizzical",strength=.38,over=11}},
    {"deadline","M","look",167,{to={7,-11}}},
    {"clock","G","look",191,{to={28,-33},manner="turn"}},
    {"ready","G","feel",199,{mood="neutral",strength=.48}},
    {"setbottle","M","hand",232,{side="R",pose="show",wrist={-.036,-.293,.3},rise=23}},
    {"free","M","hand",261,{side="R",to="lap",rise=23}},
    {"read","M","look",227,{to={12,-28}}},
    {"teach","G","look",275,{to={-4,-19}}},
    {"headup","G","look",332,{to={-34,1}}},
    {"deskvoice","M","look",351,{to={-10,-2}}},
    {"listen","M","blink",394},
    {"repeat","G","look",458,{to={-14,-23}}},
    {"scan","M","look",467,{to={20,-20}}},
    {"date","M","look",518,{to={-9,-1}}},
    {"beat","M","nod",548,{strength=.41}},
    {"secret","G","look",629,{to={-32,2}}},
    {"small","G","feel",626,{mood="glare",strength=.2}},
    {"doorway","M","look",664,{to={-29,2},manner="sidelong"}},
    {"flat","M","feel",679,{mood="neutral",strength=.45}},
    {"no","M","look",789,{to={-8,-6}}},
    {"otherman","M","look",815,{to={25,1},manner="turn"}},
    {"request","M","look",843,{to={-9,-9},manner="sidelong"}},
    {"explain","M","look",866,{to={33,1}}},
    {"worry","G","feel",890,{mood="doubt",strength=.37}},
    {"hear","G","blink",902},
    {"leanin","G","lean",955,{rise=26,hold=44,fall=25,values={bx=7,by=-2}}},
    {"talkinto","G","look",935,{to={-32,-6},manner="slow"}},
    {"freehand","G","hand",968,{side="R",pose="open",wrist={-.004,-.023,.34},rise=19}},
    {"withdraw","G","hand",1044,{side="R",to="lap",rise=27}},
    {"dont","M","look",1006,{to={1,-4}}},
    {"evidence","M","hand",1050,{side="R",pose="show",wrist={.07,.05,.248},rise=24,shape="pinch"}},
    {"his","G","look",1052,{to={-28,-13}}},
    {"lights","G","look",1087,{to={35,-21},head=14}},
    {"siren","G","feel",1098,{mood="worry",strength=.41}},
    {"fold","M","hand",1115,{side="R",to="lap",rise=28}},
    {"same","G","look",1170,{to={-34,2},head=18}},
    {"message","M","look",1236,{to={32,1}}},
    {"only","G","feel",1242,{mood="glare",strength=.33}},
    {"both","G","nod",1310,{strength=.5}},
    {"turnaway","M","look",1329,{to={-19,1}}},
    {"hope","G","feel",1371,{mood="warm",strength=.32,over=26}},
    {"count","G","look",1395,{to={-8,-19}}},
    {"respect","G","look",1417,{to={-34,2}}},
    {"priceblink","M","blink",1492,{width=5}},
    {"hisprice","M","look",1447,{to={29,1}}},
    {"certain","M","feel",1479,{mood="proud",strength=.23}},
    {"standoutside","G","place",1552,{stand={0,-.54,0}}},
    {"outlook","G","look",1552,{to={2,0},already=true}},
    {"frozen","G","feel",1545,{mood="neutral",over=5}},
    {"palms","G","hand",1555,{side="both",pose="stop",wrist={.014,.136,.164},elbow={.34,-1,-.28},rise=2}},
    {"leave","G","walk",1608,{to={0,.89},over=53,keep=true,gait="stroll"}},
    {"oneglance","G","look",1593,{to={-13,-2},manner="sidelong"}}
 }}
local function cut(id,at,cam,who,set)
    table.insert(scene.shots,{id=id,at=at,camera=cam,set=set or "suite",
        visible=who=="both" and {"M","G"} or who and {who} or array{}})
end
local function tick(i)
    local id="box"..i
    local at=.55+list.row(i)
    scene.cameras[id]={from={-.007,1.29,at-.185,.005,.766,at-.033,35},to={-.009,1.27,at-.17,.008,.766,at-.025,35}}
    if i<=2 then
        scene.cameras[id]={from={-.007,1.491,.368,.005,.766,.487,36},to={-.009,1.468,.382,.008,.766,.486,36}}
    end
    cut(id,"line."..list.ticks[i]..".end-9",id)
end
cut("opening",0,"marv","M")
cut("question",62,"gus","G")
cut("precise",104,"explain","M")
cut("reply",141,"room","both")
cut("loan",208,"order","G")
cut("paper",246,"tray")
cut("instruction",300,"gus","G")
cut("phonecall",345,"clerk","M")
tick(1)
cut("next",473,"order","G")
cut("clockface",523,"caution","M")
tick(2)
cut("please",628,"gus","G")
cut("tip",672,"clerk","M")
tick(3)
cut("retreat",760,"passage",nil,"hall")
cut("company",793,"explain","M")
cut("concern",899,"help","G")
cut("transport",1014,"marv","M")
tick(4)
cut("warning",1091,"lookup","G")
cut("evacuate",1114,"outside",nil,"street")
cut("diagnosis",1174,"gus","G")
cut("terms",1241,"pair","both")
cut("price",1329,"bidding","M")
tick(5)
cut("partner",1406,"value","G")
cut("deal",1450,"tiny","M")
cut("released",1555,"out","G","hall")
return scene
