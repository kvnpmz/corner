local shots={}
local cameras={
    post={from={-.73,1.47,2.10,-.054,1.253,-.03,42},to={-.50,1.574,1.63,-.031,1.395,.02,39},curve="ease"},
    marv={-.366,1.644,1.196,.029,1.539,.052,36.5},
    marvLow={-.262,1.324,1.418,.018,1.485,.05,37},
    bill={from={-.40,1.678,1.313,.02,1.548,.063,34},to={-.30,1.64,1.025,.021,1.576,.069,34},at=845,over=51},
    answer={-.34,1.64,1.125,.026,1.55,.06,34},
    control={.356,1.575,1.382,-.069,1.556,.051,39},
    gus={.311,1.63,1.197,-.053,1.59,.061,38},
    order={.085,1.522,1.314,-.047,1.576,.036,36},
    free={.43,1.557,1.674,-.045,1.51,.015,38},
    lunch={from={-.195,1.492,1.28,0,1.27,.035,43},to={-.117,1.493,.806,0,1.332,.07,43},curve="ease"},
    edge={.421,1.172,.748,0,1.311,.06,40},
    inflate={from={-.136,1.361,1.829,.002,1.186,.084,41},to={-.081,1.304,1.628,.002,1.087,.084,41},at=586,over=33},
    landing="lua",
    pad={.313,1.465,.981,.204,1.088,.49,41},
    amount={from={.29,1.54,1.003,.526,1.462,.204,36},to={.303,1.518,.877,.55,1.477,.204,36},at=680,over=28},
    garnish={from={.132,1.007,.694,0,.914,.072,40},to={.092,1.052,.528,0,.935,.076,37},curve="ease"},
    hall={from={-.223,1.361,2.073,-.103,1.446,5.61,49},to={-.157,1.588,.23,-.147,1.21,5.72,57}},
    safe={-.166,1.27,.13,-.133,1.064,5.77,58},
    pull={from={-1.198,1.136,.652,-.15,1.171,.208,43},to={-1.469,1.427,.934,-.128,1.401,.43,50},curve="ease"},
    report={-.54,1.575,-.82,-.063,1.41,1.562,38},
    endpost={from={-.344,1.577,1.439,.012,1.477,.074,36},to={-.331,1.644,1.161,.01,1.547,.057,35},at=1495,over=21}
}
local function cut(id,f,k,lens,room,subtitles)
    shots[#shots+1]={id=id,at=f,visible=k and {k} or array{},camera=lens,set=room,subtitles=subtitles}
end
cut("call",0,"M","post","gate",1038)
cut("backup",69,"G","control","booth")
cut("partner",137,"M","marv","gate")
cut("reporting",186,"G","gus","booth")
cut("caught",211,nil,"lunch","vendor",1034)
cut("simple",288,"M","marvLow","gate")
cut("layer",318,"G","control","booth")
cut("risk",361,nil,"edge","vendor",1040)
cut("evacuation",425,nil,"hall","aisle",1030)
cut("rescue",493,"G","control","booth")
cut("button",544,"G","pad","booth",240)
cut("deploy",570,nil,"inflate","vendor",1032)
cut("estimate",633,"M","marvLow","gate")
cut("six",680,nil,"amount","vendor",896)
cut("quote",709,"G","order","booth")
cut("funds",740,"M","marv","gate")
cut("order",788,"G","gus","booth")
cut("period",843,"M","bill","gate")
cut("correction",899,"G","order","booth",893)
cut("rethink",938,"M","answer","gate")
cut("dispatch",1026,"G","control","booth")
cut("empty",1077,nil,"safe","aisle")
cut("confirm",1101,"M","marv","gate")
cut("green",1134,"G","gus","booth")
cut("draw",1159,"M","pull","gate")
cut("fire",1191,"M","report","aisle")
cut("spring",1207,nil,"landing","vendor")
cut("survived",1270,"G","order","booth",894)
cut("proof",1323,nil,"garnish","vendor",1032)
cut("handover",1377,"G","free","booth")
cut("terms",1486,"M","endpost","gate",1026)
local scene={
    version=1,title="Lunch Money",["end"]="line.lotion.end+26",moments={deploy=586,bang=1200,hit=1208,land=1230,pip=1254},
    actors=ordered{"M",{stand={0,0,0},idle="calm",strength=.85},"G",{stand={0,0,0},idle="still"}},
    cameras=cameras,shots=shots,
    subtitles={backup={"Marv, your goon break's on hold.","My lunch needs backup."},whole={"And lose a layer?","I want that club in 1 piece."},cushion={"Had to.","I'm deploying the airbag."},lotion={"To hell with the promotion.","I want my lotion."}},
    actions={}
}
local function look(id,who,f,x,y,manner)
    table.insert(scene.actions,{id,who,"look",f,{to={x,y},manner=manner or "turn",already=f==0}})
end
local function feel(id,who,f,state,v)
    table.insert(scene.actions,{id,who,"feel",f,{mood=state,strength=v,over=12}})
end
local function beat(id,who,f,channels,keys)
    table.insert(scene.actions,{id,who,"phrase",f,{channels=channels,keys=keys,blend="add"}})
end
look("onwatch","M",0,-21,-7)
look("inEar","M",16,6,1,"sidelong")
look("target","M",87,0,-3)
look("disbelief","M",134,11,0)
feel("case","M",137,"doubt",.28)
look("coil","M",233,1,-4,"slow")
feel("idea","M",264,"neutral",1)
beat("suggest","M",303,"pitch",{{-12,0},{0,3.6},{10,0}})
look("low","M",595,1,-10)
look("howmuch","M",648,11,0)
feel("quoteHit","M",711,"affront",.24)
look("review","M",817,-8,-5,"slow")
look("units","M",862,9,0,"sidelong")
feel("absorb","M",907,"neutral",1)
look("check","M",948,-2,-6,"slow")
beat("recalculate","M",953,"pitch roll",{{-17,0,0},{1,3,-2},{21,0,-1},{70,0,0}})
look("time","M",987,8,-1)
look("aim","M",1083,-1,-2,"snap")
feel("decision","M",1092,"cold",.29)
beat("brace","M",1191,"bx pitch",{{-31,0,0},{-13,-1,1},{0,3,2},{9,3,2},{12,1,0},{23,2,1},{62,0,0}})
look("down","M",1229,-1,-8)
feel("noted","M",1350,"neutral",1)
look("perk","M",1461,11,1,"slow")
feel("price","M",1501,"proud",.19)
beat("final","M",1554,"pitch",{{-24,0},{-10,-2},{7,2},{23,0}})
look("leave","M",1581,-17,1,"snap")
look("machine","G",0,-13,-4)
look("mike","G",76,-9,-12)
look("view","G",110,-11,0)
look("pick","G",183,-7,-4)
feel("insurance","G",301,"doubt",.26)
look("bread","G",345,-16,-1)
feel("procedure","G",401,"neutral",1)
look("plunger","G",505,-4,-12)
look("listen","G",546,-13,0)
beat("click","G",559,"pitch",{{-11,0},{0,2.8},{13,0}})
look("bill","G",684,-8,-7)
look("charge","G",725,-13,0)
feel("certified","G",774,"proud",.13)
look("costs","G",800,-9,-6,"sidelong")
look("explain","G",868,-14,0)
beat("smaller","G",916,"pitch",{{-10,0},{4,2.3},{20,0}})
feel("operational","G",951,"neutral",1)
look("eta","G",1011,-4,-7)
look("ensure","G",1060,-14,0)
look("scan","G",1110,7,-2)
look("over","G",1138,-8,-1,"snap")
look("fall","G",1230,-10,-7)
look("tiny","G",1309,-12,-3,"sidelong")
feel("impressed","G",1303,"warm",.21)
look("change","G",1397,-9,0)
beat("salute","G",1426,"pitch",{{-13,0},{0,4},{13,0}})
function scene.camera(f,shot)
    local u=ease(f,1213,1237)
    local t=ease(f,1243,1269)
    return {-.089+.069*u,1.348-.306*u,1.206-.251*u-.119*t},{0,1.214-.272*u-.036*t,.074},48-5*t
end
return scene
