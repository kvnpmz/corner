local tau=2*math.pi
local mix={gain=.25}
function mix.levels(e)
    return {db=e.id=="yes" and -18 or -17.4,pan=e.speaker=="M" and .065 or -.065,fade=.0017}
end

function mix.reflection(s,e,x)
    s.add("atmosphere",s.filt(x,286,2350),{line=e.id,offset=970,db=-41,pan=e.speaker=="G" and .29 or -.29,fade=.004})
end

--- Layer the small impacts of individual drops over the much slower push of water.
function mix.design(s)
    local r=rng(680)
    local function play(x,at,level,pan,fade)
        s.add("foley",x,{frame=at,db=level,pan=pan or 0,fade=fade or .002})
    end
    local function pop(f,hz,db,pan)
        local t=s.clock(.103)
        local phase=hz*tau*(t+3.74*t*t)
        local x=s.sin(phase)+.29*s.sin(phase*1.99)+.09*s.air(r,#t,280,3550)
        play(x*s.exp(-70*t),f,db,pan,.001)
    end
    local function wash(f,db,len,pan,weight,n)
        local t=s.clock(len)
        local body=s.air(r,#t,73,610)*.85+.6*s.air(r,#t,318,2950)+.17*s.air(r,#t,2310,7020)
        local ripple=.86+.14*s.sin(17*t+1.2*s.sin(t*10))
        local front=(1-s.exp(-14*t))*s.exp(t*(-3.2/len))
        play(body*front*ripple,f,db-4,pan,.015)
        for i=1,n do
            local portion=r:uniform(.02,.86)
            local hz=r:uniform(250,1020)/weight
            pop(f+math.floor(portion*len*30),hz,db-r:uniform(1,10)-portion*3,pan+r:uniform(-.15,.15))
        end
    end
    local function thud(f,hz,db,pan)
        local t=s.clock(.23)
        local b=s.air(r,#t,750,5200)
        local x=(s.sin(hz*tau*t)+.53*s.sin(hz*tau*1.73*t))*s.exp(-43*t)+.32*b*s.exp(-99*t)
        play(x,f,db-3,pan,.002)
    end
    local function creak(f,len,db)
        local t=s.clock(len)
        local p=142*tau*t+2.7*s.sin(42*t)+1.21*s.sin(79*t)
        local e=s.sin(t*(math.pi/len))^1
        play((s.sin(p)+.37*s.sin(2.7*p)+s.air(r,#t,195,1350))*e,f,db,.015,.011)
    end
    for _,pan in ipairs{-.55,.55} do
        for start=0,1600,269 do
        local t=s.clock(math.min((1620-start)/30,9.2))
        local wind=s.air(r,#t,84,415)*(.75+.19*s.sin(t*1.08+pan)+.1*s.sin(t*3.49))
        local lapping=s.air(r,#t,375,2950)*(.6+.18*s.sin(t*4.22+pan*4)+.17*s.sin(t*7.5))
        s.add("atmosphere",wind+lapping*.43,{frame=start,db=-45.1,pan=pan,fade=.103})
        end
    end
    for f=45,1556,54 do
        local i=f+r:integers(0,26)
        wash(i,r:uniform(-48,-41),r:uniform(.47,1.21),r:uniform(-.6,.6),1.05,4)
    end
    for _,f in ipairs{0,229} do
        s.fx("cloth",{at=f,seconds=.35,db=-39,pan=-.18})
        thud(f+6,550,-37,-.25)
        wash(f+10,-33,.69,-.16,.83,16)
        wash(f+21,-29,.92,-.31,1.61,22)
        thud(f+44,289,-34,-.16)
    end
    creak(50,.74,-40)
    pop(82,387,-36,-.14)
    thud(121,365,-39,.42)
    wash(167,-33,.89,-.18,1.6,11)
    thud(174,136,-35,-.25)
    creak(295,.41,-43)
    wash(342,-35,.55,-.15,1.08,9)
    thud(352,243,-30,-.21)
    wash(359,-33,.69,-.18,1.16,13)
    thud(377,392,-32,.05)
    wash(383,-35,.54,.02,.9,12)
    for _,f in ipairs{411,423,440,478,486} do thud(f,356+f%44,-39,.16) end
    s.fx("cloth",{at=470,seconds=.71,db=-37,pan=.16})
    thud(494,244,-34,.17)
    creak(505,.63,-35)
    thud(525,308,-29,.13)
    thud(528,387,-36,.15)
    thud(589,209,-39,.09)
    creak(606,.68,-38)
    creak(722,.46,-41)
    wash(773,-35,.83,.31,1.11,12)
    for _,f in ipairs{778,800,961,1006,1025,1031,1038,1063,1098} do
        thud(f,r:uniform(216,386),r:uniform(-40,-34),r:uniform(-.38,.38))
    end
    creak(1114,.95,-37)
    wash(1142,-34,.89,-.39,1.43,14)
    pop(1161,166,-32,-.22)
    creak(1195,.99,-35)
    thud(1214,92,-28,-.15)
    wash(1217,-27,1.44,.21,2,29)
    wash(1228,-25,1.71,-.32,1.77,47)
    wash(1241,-31,1.04,.07,1.45,18)
    for _,f in ipairs{1231,1238,1248,1253,1257,1262} do pop(f,r:uniform(106,303),-32,-.16) end
    thud(1260,249,-33,.31)
    wash(1293,-34,.83,-.17,1.25,12)
    thud(1316,296,-29,-.17)
    wash(1319,-32,.82,-.26,1.43,12)
    thud(1330,193,-33,-.03)
    thud(1372,394,-40,-.3)
    pop(1388,242,-38,-.2)
    thud(1450,225,-39,.38)
    thud(1511,257,-40,.17)
    wash(1581,-35,.51,-.2,1.41,7)
    thud(1607,247,-28,-.2)
    pop(1612,367,-35,-.1)
    local air=s.clock((s.samples-1617*s.spf)/s.rate)
    for _,pan in ipairs{-.55,.55} do
        local wind=s.air(r,#air,84,415)*(.78+.18*s.sin(air*1.08+pan))
        local lap=s.air(r,#air,375,2950)*(.61+.16*s.sin(air*4.22+4*pan))
        s.add("atmosphere",wind+.43*lap,{frame=1617,db=-45.1,pan=pan,fade=.103})
    end
    wash(1622,-41,.56,.27,1.7,4)
    local shot=s.raw("marv_pistol/sync.wav")
    local report=s.slice(shot,31*s.spf-240,40*s.spf)
    s.add("foley",report*s.exp(-8*s.time(report)),{frame="moment.bang",offset=-240,db=-22.5,pan=.18,fade=.003})
    wash(1717,-46,1.53,-.19,1.1,4)
end
return mix
