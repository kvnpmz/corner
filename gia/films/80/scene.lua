local a=require("performance")
local c={
    aisle={from={0,1.66,2.96,0,1.282,.06,51},to={0,1.61,2.61,0,1.35,.06,51},at=23,over=45},
    motor={-.706,1.398,4.639,0,1.013,.247,49},
    wheel={-.155,1.135,1.243,.367,1.006,-.058,33},
    seat={.06,1.107,1.138,-.371,1.024,-.124,31},
    both={0,1.173,3.113,0,1.054,.05,46},
    marv={.424,1.656,.863,-.469,1.566,.04,33},
    front={-.144,1.624,1.247,-.456,1.583,.061,34},
    caught={.124,1.65,1.089,-.413,1.602,.092,34},
    gus={-.32,1.637,.933,.477,1.608,-.131,35},
    bottle={.3,1.59,1.375,-.398,1.425,.132,40},
    arm={-1.937,1.66,.827,-.504,1.36,.359,63},
    muzzle={-.761,1.70,-.247,-.603,1.51,1.11,44},
    tunnel={-.575,1.538,1.07,-.545,1.496,9.5,47},
    lock={-.545,1.474,6.5,-.545,1.396,9.5,51},
    name={.146,1.29,1.002,.262,1.258,.235,41},
    dial={.03,2.42,-1.03,0,2.29,-2.37,54},
    view={-.545,1.474,6.5,-.545,1.396,9.5,51}
}
local shots={}
local function cut(name,f,cast,cam,place,sub,hold)
    local visible=cast=="MG" and {"M","G"} or cast and {cast} or array{}
    shots[#shots+1]={id=name,at=f,visible=visible,camera=cam or name,set=place or "range",subtitles=sub,hold=hold}
end
cut("aisle",0,"MG",nil,nil,916)
cut("bottle",76,"M")
cut("deadline",117,"G","gus")
cut("dial",166,nil,nil,nil,1040,"The last two minutes on the clock.")
cut("marv",200,"M")
cut("gus",242,"G")
cut("partners",340,"M","marv")
cut("years",391,"G","gus")
cut("ever",439,"M","marv")
cut("sheet",481,"G","gus")
cut("name",517,"G",nil,nil,1040)
cut("mine",554,"M","marv")
cut("never",605,"G","gus")
cut("anywhere",690,"M","bottle",nil,1040)
cut("idea",755,"G","gus")
cut("door",787,"M","bottle")
cut("hit",827,"G","gus")
cut("lock",865,nil,nil,nil,1030,"Read the button once.")
cut("tunnel",899,nil,nil,nil,1030,"Give the width of the empty lane a beat.")
cut("walk",934,"M","front")
cut("sounds",976,"G","gus")
cut("arm",1014,"M")
cut("muzzle",1040,"M")
cut("view",1051,nil,nil,nil,1030,"The cover retracts and reveals the test.")
cut("passed",1124,"G","gus")
cut("work",1204,"M","caught")
cut("welcome",1247,"G","gus")
cut("collect",1302,"M","bottle",nil,1040)
cut("motor",1370,"MG",nil,"yard")
cut("wheel",1401,"G",nil,"yard")
cut("seat",1438,"M",nil,"yard")
cut("both",1537,"MG",nil,"yard")
local scene={
    version=1,title="Passenger Side",["end"]="line.side.end+42",
    moments={bang=1048},actors=ordered{
        "M",{stand={-.48,0,19},idle="calm",strength=.51},
        "G",{stand={.481,-.15,-37},idle="still",strength=.69}},
    cameras=c,shots=shots,base=a.base,actions=a.actions,
    subtitles={closed={"You shut down the firing range","to goon?"},rule={"Marv,","you can't goon where you work."},red={"Just hit that red button","at the end of the lane."},score={"Bullseye.","You just passed your firearms test."},ride={"You drive.","I ride."}}
}
return scene
