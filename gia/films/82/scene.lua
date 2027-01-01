local l=require("lake")
local cams={
 offer={.575,1.655,1.126,.106,1.57,.043,38},
 explain={.203,1.63,1.18,.892,1.533,.034,36},
 granite={from={-.93,.59,.973,-.01,.19,.665,65},to={-.888,.418,.92,-.013,.168,.665,66}},
 lane={from={.07,4.1,1.64,0,.34,8.3,60},to={0,3.8,2.65,0,.51,8.85,60}},
 fine={.698,1.66,.967,.11,1.608,.06,34},
 partner={.135,1.64,1.41,.891,1.47,.063,36},
 two={.43,1.47,2.38,.497,1.289,.069,56},
 shine={-.428,.526,1.558,.023,.154,.749,66},
 note={.32,1.512,1.017,.072,1.55,.051,41},
 ask={.245,1.662,1.031,.866,1.571,.061,35},
 push={-.887,.474,.876,-.015,.206,.649,61},
 run="lua",over={0,7.37,7.91,0,0,8.05,61},
 result={.819,1.579,1.22,.902,1.548,.068,41},
 danger={.258,1.605,1.23,.099,1.542,.058,41},
 carline="lua",
 plan={.736,1.596,1.295,.892,1.586,.076,40},
 fire={-.719,1.465,.744,.913,1.477,.523,56},
 collapse={-4.4,1.687,32.42,.61,.934,33.99,69},
 ramp={-3.23,.823,33.35,.04,.55,33.31,77},
 vault="lua",
 settle="lua",
 please={.655,1.651,1.329,.099,1.5,.066,38},
 rule={.189,1.64,1.226,.9,1.54,.057,36},
 look={0,.665,41.89,0,.103,40.64,56},
 driver="lua",
 orbit={0,17,40.99,0,0,40.65,63},
 prove={from={0,17,40.99,0,0,40.65,63},to={0,15.78,40.94,0,0,40.65,63}}
}
local shots={}
local function shot(id,t,who,cam,y)
    local v=who=="both" and {"M","G"} or who and {who} or array{}
    shots[#shots+1]={id=id,at=t,visible=v,camera=cam,set="winter",subtitles=y}
end
shot("hook",0,"M","offer",872)
shot("terms",65,"G","explain",851)
shot("stone",105,nil,"granite",1035)
shot("target",144,nil,"lane")
shot("promise",190,"G","explain",851)
shot("loophole",228,"M","fine")
shot("agreed",252,"G","partner")
shot("penalty",320,"both","two")
shot("wax",378,"M","shine",1040)
shot("winter",443,"M","note",881)
shot("friction",475,"G","ask",910)
shot("credit",572,"M","fine")
shot("launch",622,"M","push")
shot("racing",662,nil,"run")
shot("past",675,nil,"over",1020)
shot("score",731,"G","result")
shot("yours",778,"M","danger",240)
shot("collision",806,nil,"carline",240)
shot("save",843,"G","plan")
shot("shot",882,"G","fire")
shot("powder",912,nil,"collapse")
shot("jump",970,nil,"ramp")
shot("flight",1009,nil,"vault")
shot("brake",1054,nil,"settle")
shot("safe",1087,"G","result",880)
shot("loan",1142,"M","please")
shot("refusal",1195,"G","rule",950)
shot("stopped",1249,nil,"look",1040)
shots[#shots].hold="The stone is absolutely still for Gus's ruling. Compare the upright red handle with the one at the centre of the donut."
shot("warning",1279,"G","rule",856)
shot("instead",1316,"M","fine")
shot("ignition",1351,"M","driver")
shot("circle",1385,"M","orbit")
shot("objection",1536,"G","plan",915)
shot("quote",1595,"M","driver",1036)
shot("proof",1651,"M","prove","high")
local scene={
    version=1,title="Any Ring",["end"]=1698,shots=shots,cameras=cams,
    actors=ordered{"M",{stand={.067,0,12},idle="calm",strength=.69},"G",{stand={.90,.045,-12},idle="still",strength=.8}},
    moments={free=657,bang=904,fly=1017,down=1065,go=1389,stop=1528,radio=1362},
    subtitles={winter={"If I work nights all winter,","when do I goon?"},wager={"1 throw.","That stone ends up in a ring,","I'll work nights."},deal={"Any ring.","You miss,","you work nights."},spring={"You said any ring.","You're on nights till spring."}},
    actions={
        {"request","M","feel",0,{mood="neutral"}},
        {"nod","G","nod",77,{strength=.58}},
        {"judge","M","expression",231,{values={brow=.39,smile=.06}}},
        {"read","G","blink",288},
        {"sign","G","nod",351,{strength=.42}},
        {"coat","G","feel",403,{mood="doubt",strength=.54}},
        {"product","M","nod",459,{strength=.38}},
        {"calculate","G","blink",528},
        {"easy","M","feel",580,{mood="proud",strength=.18}},
        {"professional","G","feel",725,{mood="neutral"}},
        {"risk","G","feel",835,{mood="worry",strength=.4}},
        {"focus","G","blink",908,{width=4}},
        {"relief","G","blink",1110},
        {"hint","M","expression",1160,{values={brow=.25}}},
        {"refuse","G","feel",1209,{mood="cold",strength=.39}},
        {"confusion","G","feel",1520,{mood="affront",strength=.36}},
        {"appeal","G","expression",1545,{values={brow=.17}}},
        {"concede","G","blink",1589}
    }
}
local thoughts={
 M={{0,6,6,7,-4},{22,7,6,9,-4},{33,7,6,19,1},{48,27,-1,16,0},{195,26,-1,15,0},{208,-4,5,-11,-5},{224,21,1,18,0},{236,25,0,17,0},{257,26,0,16,0},{310,27,0,16,0},{339,23,0,0,-14},{367,-9,24,-5,-10},{432,-8,16,-5,-11},{445,-6,10,5,0},{462,16,0,17,0},{567,17,2,15,0},{585,24,1,18,0},{609,24,1,17,0},{624,-9,24,-4,-9},{685,-10,6,-3,-4},{807,-12,3,0,-2},{864,0,4,1,0},{1065,-9,-2,-2,2},{1101,-9,3,0,-4},{1147,-6,3,18,0},{1165,23,0,18,1},{1254,23,1,18,1},{1316,24,1,12,1},{1336,20,1,-8,-2},{1351,-10,1,-5,0}},
 G={{0,-24,0,-16,1},{91,-24,0,-16,1},{104,-20,12,-12,-9},{147,7,7,1,-6},{174,5,6,-14,-2},{190,-23,1,-16,0},{278,-27,1,-14,1},{303,-27,1,-15,0},{348,-26,0,-16,0},{369,-21,0,-12,-16},{399,-23,24,-10,-9},{452,-23,24,-10,-10},{486,-23,18,-12,-3},{499,-23,10,-12,-3},{526,-23,11,-14,2},{548,-28,2,-16,0},{629,-29,3,-15,0},{664,3,14,-6,-11},{695,8,9,-2,-6},{735,9,5,-2,-4},{760,8,4,-1,0},{774,7,2,1,-1},{799,10,3,3,0},{840,12,2,2,1},{873,13,0,1,-2},{918,13,0,1,-2},{996,11,2,-1,-2},{1034,10,-5,-1,4},{1083,10,3,-2,-4},{1120,11,3,-1,-2},{1147,11,3,-2,-3},{1165,9,4,-20,-1},{1194,-24,1,-16,0},{1236,-23,2,12,1},{1259,8,2,0,-2},{1279,-16,2,-15,0},{1293,-22,1,-16,0},{1400,7,3,0,0},{1527,9,6,-7,-4},{1558,8,6,-4,-4},{1568,9,6,5,1},{1585,16,0,3,0}}
}
function scene.base(k,f)
    local yaw,pitch,x,y=keys(f,thoughts[k])
    local row={yaw=yaw,pitch=pitch,gazeX=x,gazeY=y}
    if k=="M" then
        local lean=(f>=378 and f<443 and 1 or 0)+(f>=622 and 1 or 0)-ease(f,671,719)
        row.bx=lean*(f<600 and 103 or 90)
        row.y=-.398*lean
        row.z=(f<600 and .092 or .015+.092*ease(f,643,656))*lean
        row.x=(f<600 and .021 or .227)*lean
        row.by=-12*lean
    else
        row.by=12*(ease(f,811,878)-ease(f,919,951))
        row.bx=2.4*pulse(f,894,15)-3.4*pulse(f,907,4)
    end
    return row
end
function scene.camera(f,shot)
    local p=l.stone(f)
    if shot.id=="racing" then return p+vec(-.695,.226,.59),p+vec(0,.147,.035),54 end
    if shot.id=="collision" then return vec(.12,.535,p.z-1.35),vec(.04,.51,p.z+2),45 end
    if shot.id=="flight" then
        local z=34.45+(p.z-34.45)*.73
        return vec(-5.07,1.19,z-.39),vec(0,1.02,z),53
    end
    if shot.id=="brake" then
        local z=39.913+.61*(p.z-39.913)
        return vec(-1.292,.641+.09*p.y,z+1.665),vec(0,.36+.232*p.y,z+.022),52
    end
    local c=l.car(f)
    return c.pos+c.rot*vec(.645,1.154,.465),c.pos+c.rot*vec(.376,1.062,-.182),54
end
return scene
