local r=require("rites")
local s={version=1,title="Full Honors",["end"]=1566,
 actors=ordered{"M",{stand={.269,0,-18},idle="calm",strength=.67},"G",{stand={-.264,0,18},idle="still"}},
 shots={{id="service",at=0,camera="grave",set="cemetery",visible={"M","G"},subtitles=1040}},
 cameras={grave={0,1.59,2.53,0,1.27,.16,35.8}},
 moments={first=r.shots[1],second=r.shots[2],third=r.shots[3],returning=1161,spring=1530},
 base=require("visits").face,
 subtitles={honors={"I'm not firing a gun salute","for your goon lotion."},family={"Keep it down.","His kids are here."},repairs={"I had that seat replaced","twice."},kids={"Your dad","was a good man."},brass={"He saved your ass.","Now rain some brass."}},
 actions={
 {"refusal","G","phrase",20,{channels="roll",keys={{-18,0},{-9,-3},{1,3},{12,0}}}},
 {"certainty","M","nod",485,{strength=.44}},
 {"oldnews","G","blink",770,{width=4}},
 {"yes","G","nod",1425,{strength=.64}},
 {"report","G","blink",r.shots[1]+2,{width=2.4}},
 {"respect","M","blink",r.shots[2]+2,{width=2.3}},
 {"last","G","blink",r.shots[3]+1,{width=2.1}}
 }}
return s
