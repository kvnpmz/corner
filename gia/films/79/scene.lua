local c={
 flag={-.609,1.26,2.46,-.456,1.292,.53,31},
 pair={.07,1.22,3.22,.02,1.085,.12,32},
 coupe={from={-.92,1.49,5.49,.02,1.33,.05,54},to={-.43,1.42,5.06,.01,1.28,.05,54}},
 gus={.12,1.13,.57,.373,1.052,-.21,47},
 across={-.048,1.11,.39,.351,1.069,-.19,53},
 marv={-.116,1.144,.53,-.372,1.045,-.22,46},
 glance={.019,1.09,.437,-.359,1.072,-.218,41},
 rear={-.026,1.114,-.062,-.028,1.043,-.922,49},
 stack={.109,1.148,.114,.003,1.045,-.848,54},
 brass={.086,1.437,1.576,.009,1.482,0,40},
 post={.08,1.568,2.11,0,1.568,.27,30},
 hail={.162,1.485,1.757,.189,1.819,.176,42.7},
 roof={.18,1.172,3.76,-.01,1.049,-.21,26.1},
 paper={from={0,1.525,.617,0,1.09,.493,37},to={0,1.455,.546,0,1.09,.481,37},at=963,over=44},
 brasskey={.443,1.397,1.17,.622,1.384,.551,30},
 knew={from={.149,1.17,.57,.366,1.068,-.195,46},to={.08,1.153,.478,.361,1.105,-.191,44}},
 word={-.002,1.132,.431,-.358,1.086,-.216,39},
 glass={-.499,1.222,1.71,-.28,1.111,-.05,37},
 trade={.144,1.327,4.92,0,1.228,.24,51},
 booth={.165,1.631,1.752,.049,1.554,.12,34},
 last={0,1.59,3.04,0,1.545,.38,48}
}
local shots={}
local function cut(id,f,lens,cast,set,h)
 local actors=array{}
 for k in cast:gmatch(".") do actors[#actors+1]=k end
 shots[#shots+1]={id=id,at=f,camera=lens,visible=actors,set=set or "road",subtitles=h}
end
cut("flying",0,"flag","M","road",1040)
cut("news",33,"gus","G")
cut("excuse",84,"marv","M")
cut("customs",118,"coupe","MG")
cut("declaration",188,"across","G")
cut("question",272,"glance","M")
cut("passenger",301,"rear","Q")
cut("knock",373,"brass","B","outside",1040)
cut("opinion",463,"marv","M")
cut("bad",538,"gus","G")
cut("booster",576,"stack","QB")
cut("lastman",658,"glance","M")
cut("checkpoint",697,"post","H","post")
cut("avert",731,"across","G")
cut("flare",772,"hail","H","hail")
cut("meter",829,"roof","MGQB")
cut("respect",867,"marv","M")
cut("ink",923,"paper","H","paper",1040)
cut("offer",1022,"glance","M")
cut("lost",1061,"gus","G")
cut("inquiry",1103,"marv","M")
cut("lockset",1144,"brasskey","","post")
cut("realization",1180,"knew","G")
cut("author",1244,"word","M")
cut("price",1295,"across","G")
cut("loaded",1413,"trade","HGQB")
cut("exchange",1492,"booth","M","post")
cut("curtain",1558,"last","M","post")
cut("private",1586,"last","","post")
local scene={
 version=1,title="Full Service", ["end"]=1597, moments={bang=803,bump=603,flag=844,thump=946,click=1561,down=1586},
 actors=ordered{"M",{stand={0,0,0},idle="calm",tempo=.94},
                "G",{sit={.37,0,0},idle="still",tempo=.94},
                "Q",{sit={-.10,-.77,0},idle="still"},
                "B",{stand={0,0,0},idle="still"},
                "H",{stand={0,0,0},idle="still"}},
 cameras=c,shots=shots,
 actions={
 {"blinkg","G","blink",67,{width=3}},
 {"agree","M","nod",102,{strength=.28}},
 {"notice","G","expression",229,{values={brow=.36}}},
 {"slight","M","turn",284,{values={roll=4,pitch=-2}}},
 {"receive","Q","blink",339,{width=3}},
 {"declare","B","nod",442,{strength=.59}},
 {"legality","M","expression",491,{values={brow=.32}}},
 {"fire","M","nod",523,{strength=.51}},
 {"slowblink","G","blink",557,{width=4}},
 {"wind","Q","blink",607,{width=4}},
 {"sunk","B","nod",614,{strength=.56}},
 {"scan","M","blink",668,{width=3}},
 {"flinch","H","blink",806,{width=3}},
 {"seen","G","blink",849,{width=3}},
 {"respectful","M","nod",902,{strength=.4}},
 {"give","M","nod",1046,{strength=.42}},
 {"they","G","expression",1077,{values={brow=.32}}},
 {"lock","M","turn",1132,{values={pitch=-3,roll=-4}}},
 {"thinks","G","blink",1191,{width=2.8}},
 {"mine","M","expression",1272,{values={brow=.27}}},
 {"boothbl","G","blink",1365,{width=3}},
 {"release","H","nod",1465,{strength=.64}},
 {"even","M","blink",1523,{width=3}}
 }}
local looks={
 M={{0,-10,-10,0},{47,-10,-10,0},{78,24,21,-2},{106,24,21,-2},{137,-10,-12,0},{252,-10,-12,0},{278,25,21,1},{398,25,21,1},{450,-4,-6,0},{498,24,20,-2},{600,25,21,0},{674,-7,-10,-4},{857,-7,-11,-3},{882,1,4,-1},{920,23,19,2},{1074,22,21,0},{1118,-7,-12,-4},{1180,-7,-13,-3},{1247,25,19,-2},{1284,24,19,-2},{1306,1,7,5},{1450,0,0,0},{1491,12,13,0},{1520,12,13,0},{1543,-2,-2,1}},
 G={{0,1,3,-3},{40,1,4,-3},{57,-26,-20,-1},{130,-26,-20,1},{179,-9,-8,-3},{213,-27,-21,0},{291,-27,-21,1},{430,-12,5,0},{526,-16,-9,0},{555,-23,-20,1},{605,-20,-10,0},{716,-7,-4,-3},{744,-3,11,3},{782,8,10,0},{872,-10,-10,0},{1002,2,0,0},{1071,-28,-21,1},{1153,-30,-18,-2},{1184,-8,-9,-3},{1207,-26,-21,0},{1305,-30,-20,-1},{1380,-33,-19,1},{1410,-29,-19,0},{1441,-12,0,2},{1482,-4,5,0}},
 Q={{0,-3,3,0},{338,-3,3,0},{364,19,18,-2},{589,19,18,-2},{622,6,10,3},{640,-4,-8,0},{1480,-3,-4,1}},
 B={{0,0,3,6},{436,-7,-4,9},{584,-11,-8,4},{646,-1,0,1},{1460,7,10,2}},
 H={{0,0,2,0},{778,-4,-4,0},{792,6,10,-6},{820,4,7,-4},{840,-8,-3,1},{1406,4,5,0},{1458,15,12,-1},{1492,2,2,1}}
}
function scene.base(who,f)
 local a=looks[who]
 local yaw,_,pitch=keys(f,a)
 local _,eye,up=keys(f+6,a)
 return {yaw=yaw,gazeX=eye,pitch=pitch,gazeY=-up,by=.18*yaw,bx=.48*sin(.052*f),bz=.56*sin(.036*f+.4)}
end
return scene
