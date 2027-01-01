local H=require("business")
local c={
    plate={from={.014,-.104,.391,.007,.006,0,49},to={.008,-.077,.346,.004,-.014,0,47},curve="ease"},
    through={from={-.445,1.521,1.591,-.432,1.525,.174,39},to={-.42,1.582,1.479,-.417,1.537,.167,38},curve="ease"},
    partners={.197,1.67,2.81,.003,1.402,.131,51},
    risk={-.136,1.65,1.253,-.396,1.545,.065,37},
    gus={.395,1.65,1.174,-.405,1.536,.067,34},
    marv={-.337,1.643,1.153,.388,1.562,.035,34},
    stroke={-.456,1.548,1.227,-.411,1.399,.52,36},
    glass={-.207,1.612,1.872,-.4,1.546,.199,38},
    reply={.136,1.674,1.281,.388,1.49,.073,42},
    pastry={.078,1.636,1.342,.387,1.483,.169,45},
    curbside={from={3.206,1.335,3.29,.13,1.033,-2.62,56},to={2.121,1.049,2.641,.18,.977,-2.5,55},curve="ease"},
    question={.126,1.58,1.432,-.394,1.455,.057,42},
    works={1.174,1.607,1.086,-.26,1.426,.094,36},
    powder={.335,1.512,2.25,.238,1.233,.19,46},
    shell={-.179,1.61,1.826,-.044,1.372,.779,51},
    exhibit={from={-.19,1.52,1.535,-.083,1.204,.836,46},to={-.19,1.398,1.535,-.083,1.02,.836,44},over=16,curve="ease"},
    measure={.46,1.346,1.908,-.275,1.395,.277,37},
    close={-.042,1.675,1.033,-.385,1.56,.033,39},
    closer={from={.135,1.579,1.324,-.382,1.461,.071,43},to={.191,1.631,1.059,-.362,1.541,.051,36},curve="ease"},
    soft={-.182,1.584,1.357,.364,1.504,.084,39},
    phone="lua",
    ring={-.158,1.765,1.22,-.336,1.557,.187,37},
    read={.041,1.667,1.137,-.328,1.557,.123,39},
    meal={.114,1.626,1.25,-.376,1.528,.054,39},
    button={-.403,1.598,1.068,.377,1.536,.041,36},
    caught={-.035,1.424,2.943,-.027,1.166,.04,48}
}
local shots={}
local function cut(id,f,k,cam,place,h,hold)
    local people=k=="both" and {"G","M"} or k and {k} or array{}
    shots[#shots+1]={id=id,at=f,visible=people,camera=cam,set=place or "yard",subtitles=h or 1028,hold=hold}
end
cut("trail",0,"G","through","bakery",1040)
cut("pane",60,"both","partners","bakery",1040)
cut("progress",93,"M","reply","bakery")
cut("risk",117,"G","risk","bakery")
cut("clean",169,"G","stroke","bakery",1040)
cut("snap",199,"G","glass","bakery",1040)
cut("other",286,"M","reply","bakery")
cut("went",323,"G","through","bakery",1040)
cut("jam",357,"M","pastry","bakery",1040)
cut("skyline",396,nil,"curbside","curb",1040)
cut("lost",468,"G","question","curb")
cut("deaf",521,"M","marv","curb")
cut("what",572,"G","gus","curb")
cut("works",620,"M","works","lot")
cut("flash",642,"M","powder","lot")
cut("eject",660,nil,"shell","lot")
cut("drop",684,nil,"exhibit","lot",1040)
cut("bagged",720,"G","question")
cut("level",771,"M","measure","lot",1040)
cut("bad",804,"M","marv")
cut("penny",842,"G","closer")
cut("retired",932,"G","gus")
cut("misses",981,"M","soft")
cut("toast",1031,nil,"plate","breakfast",1040)
cut("quiet",1096,"G","close")
cut("buzz",1166,"G","ring")
cut("proof",1229,"G","phone",nil,1040)
cut("son",1312,"G","read")
cut("appointment",1399,"M","soft")
cut("lasagna",1426,"G","meal")
cut("partners",1524,"M","button")
cut("again",1599,"both","caught")
local scene={version=1,title="Quality Time",["end"]=1636,cameras=c,shots=shots,
    moments={shutter=205,bang=650,brass=690,ring=1167,last=1613},
    actors=ordered{"M",{stand={.41,0,-28},idle="calm"},"G",{stand={-.41,0,28},idle="still"}},
    subtitles={tail={"Marv, a detective's tracking","your goon breaks."},sunday={"Sunday.","He's making lasagna."},time={"I do the crime.","You get quality time."}},
    actions={{"aim","M","place",620,{stand={-.57,0,69}}},{"return","M","place",804,{stand={.41,0,-28}}}}}
function scene.camera(f,shot)
    local o,r=H.phone(f)
    local z=.262-.032*ease(f,1231,1260)
    return o+r*vec(.008,.004,z),o+r*vec(0,-.019,0),53
end
scene.base=require("acting").base
return scene
