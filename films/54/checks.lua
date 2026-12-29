local d=require("house.drawing")
local checks={
    floor=function(who,f,info)
        if f>=1562 then return info.car end
        return 0
    end,
    principal={reading="G",secret="G",proof="M",readagain="G",passing="G",honored="G",credit="M",service="G",toast="M",blessing="B"},
    silence={{"music",0,"moment.click"},{"dialogue","line.family.end"}},
    audible={{"music","moment.click"}},
    sights={{"M","G",{15,66},5},{"G","black",{16,68},7},{"M","white",{901,928},7},{"M","G",{1184},9},{"G","M",{1184},8}},
    match={66,454,600,744,849,1092,1106,1353,1372,1425,1451,1480,1534,1637,1692,1720,1793},
    hidden={
        lockeddoor="The guard wears opaque dark glasses.",
        basket="Overhead on the basket. The old man's crown hides his face.",
        risk="Above the two hands and the phone. His head is bowed over the table.",
        clink="Close on the fork and glass.",
        release="Close on the grip. The barrel stays in frame.",
        bolt="Only the guard's hand and brass are in the shot.",
        wheel="Only the two hands and napkin matter at the wheel.",
        putaway="The phone and pocket are below his belt.",
        dial="The passenger's finger and driver's cloth take turns at the knob.",
        present="The second transfer is in the hands below the faces.",
        returnphone="Watch the phone and the two cuffs as it changes hands."
    },
    cast=ordered{
        "M","shirt","G","shirt","B",{adapter="formal",seed=5402,tie="bow",ring=true,locks_tint={2.4,3,3.2}},
        "H",{adapter="formal",seed=5404,tie=false,locks_tint={.7,.76,.85}},"S",{adapter="formal",seed=5406,tie=false,locks_tint={1.32,1.5,1.47}},"D",{adapter="formal",seed=5408,tie=false,locks_tint={.55,.6,.6}}
    }
}

function checks.crossings(f,people)
    local pairs={}
    if people.M and people.G then
        local shoulder=f>=1433 and f<1519
        pairs[#pairs+1]={"Marv",people.M.mesh,"Gus",people.G.mesh,shoulder and .004 or 0}
        if shoulder then
            pairs[#pairs+1]={"Marv's hand",d.hand_shapes("M").L,"Gus",people.G.mesh,.004}
        end
    end
    if people.B and f>=1384 and f<1433 then
        local a,r=prop_at("white",f)
        local bare=d.shape(function(m)
            m:at(a,r,function(m) require("objects").phone(m,true) end)
        end)
        pairs[#pairs+1]={"Boss's bare hand",d.hand_shapes("B").L,"phone under cloth",bare,0}
        local napkin=d.shape(function(m)
            m:at(a,r,function(m) require("linen").bundle(m,f) end)
        end)
        pairs[#pairs+1]={"Boss's fingers",d.hand_shapes("B").L,"napkin",napkin,.0045}
        pairs[#pairs+1]={"Gus's fingers",d.hand_shapes("G").L,"white",bare,.0045}
        pairs[#pairs+1]={"Gus's fingers",d.hand_shapes("G").L,"cloth",napkin,.0045}
    end
    if people.B and people.G then
        pairs[#pairs+1]={"Boss",people.B.mesh,"Gus",people.G.mesh,0}
    end
    if people.G and f>=821 and f<883 then
        local plate=d.shape(function(m)
            m:at({.367,.745,.572},ry(0),require("trattoria").plate)
        end)
        pairs[#pairs+1]={"Gus's hand",d.hand_shapes("G").R,"plate",plate,0}
    end
    if people.B then
        local tablecloth=d.shape(require("trattoria").surface)
        local hands=d.hand_shapes("B")
        pairs[#pairs+1]={"Boss's right hand",hands.R,"dinner table",tablecloth,0}
        pairs[#pairs+1]={"Boss's left hand",hands.L,"dinner table",tablecloth,0}
    end
    if people.B and f<746 then
        local gun=d.prop_shape("steel",f)
        local edge=d.shape(function(m)
            m:box({0,.701,1.525},{1.46,.088,2.4},"e1b990","cloth")
        end)
        local place=d.shape(function(m)
            m:at({0,.745,2.493},ry(180),require("trattoria").plate)
            m:at({-.334,.746,2.478},ry(-8),require("objects").basket)
        end)
        pairs[#pairs+1]={"Boss's resting hand",d.hand_shapes("B").L,"tabletop",edge,0}
        pairs[#pairs+1]={"Boss's resting hand",d.hand_shapes("B").L,"place setting",place,0}
        pairs[#pairs+1]={"Boss's hand",d.hand_shapes("B").R,"gun before test",gun,0}
        pairs[#pairs+1]={"fork",d.prop_shape("fork",f),"gun",gun,0}
    end
    if people.G and f<1562 then
        local phone=f<771 and "black" or "white"
        local hem=d.shape(function(m)
            require("patrons").hem(m,people.G.pose)
        end)
        pairs[#pairs+1]={"Gus's hem",hem,phone,d.prop_shape(phone,f),0}
    end
    if f<1562 then
        local function grip(who,object)
            if not people[who] then return end
            local cuffs=d.shape(function(m)
                require("patrons").wrists(who,m,people[who].pose)
            end)
            pairs[#pairs+1]={who.." wrists",cuffs,object,d.prop_shape(object,f),0}
        end
        if f<771 then grip("G","black") grip("M","black") end
        if f<746 then grip("B","fork") end
        if f>=777 and f<1130 then grip("B","steel") end
        if f>=777 then grip("M","white") grip("B","white") grip("G","white") end
    end
    if people.G and f>=1588 and f<1742 then
        local car=require("car")
        local hands=d.hand_shapes("G")
        local towel=d.shape(function(m) car.towel(m,f) end)
        local cuffs=d.shape(function(m) require("patrons").wrists("G",m,people.G.pose) end)
        pairs[#pairs+1]={"G.R",hands.R,"striped cloth",towel,.0045}
        pairs[#pairs+1]={"G.L",hands.L,"striped cloth",towel,0}
        pairs[#pairs+1]={"G wrists",cuffs,"striped cloth",towel,0}
        if f>=1618 and f<1683 then
            local rim=d.shape(function(m)
                m:at({.37,.879,.318},rx(23),function(m)
                    local loop={}
                    for i=0,32 do
                        local a=i*math.pi/16
                        loop[#loop+1]={.174*cos(a),.174*sin(a),0}
                    end
                    m:tube(loop,.016,"33232a","grain",8,.78,0,{1,4},nil,false)
                end)
            end)
            pairs[#pairs+1]={"Cloth",towel,"wheel",rim,f>=1624 and f<1663 and .0045 or 0}
            pairs[#pairs+1]={"G.R",hands.R,"wheel",rim,0}
            pairs[#pairs+1]={"G.L",hands.L,"wheel",rim,f>=1670 and .004 or 0}
        elseif f>=1683 then
            local knob=d.shape(function(m)
                m:ball({-.088,.744,.419},{.015,.015,.012},"ffffff","grain",8)
            end)
            pairs[#pairs+1]={"Cloth",towel,"knob",knob,f>=1715 and f<1727 and .0045 or 0}
            pairs[#pairs+1]={"G.R",hands.R,"knob",knob,0}
            pairs[#pairs+1]={"M.L",d.hand_shapes("M").L,"knob",knob,f>=1692 and f<1697 and .002 or 0}
            pairs[#pairs+1]={"M.L",d.hand_shapes("M").L,"striped cloth",towel,0}
        end
        if f<1615 then
            local phone=d.shape(function(m) car.cell(m,f) end)
            pairs[#pairs+1]={"G.R",hands.R,"case",phone,0}
            pairs[#pairs+1]={"G.L",hands.L,"case",phone,.0045}
            pairs[#pairs+1]={"G wrists",cuffs,"case",phone,0}
            pairs[#pairs+1]={"Cloth",towel,"case",phone,0}
        end
    end
    return pairs
end

local function palm(play,who,side,f)
    local p=play.pose(who,f)
    return d.drawn(p,side,mix(p.P["wrist."..side],p.P["finger3-1."..side],.6))
end

function checks.test_story(play)
    local first,last=play.events[1],play.events[#play.events]
    assert(first.start==0 and first.id=="owner","Start with Gus naming the owner")
    assert(when("word.cardio.gooning")<120,"Get to gooning in four seconds")
    assert(last.id=="family" and last.speaker=="M","Marv must rhyme last")
    assert(last["end"]<when("moment.brass"),"Wait for means before the door")
    assert(when("word.toast.goons")+18<=when("word.toast.cleans"),"Give him time for two separate gestures")
    assert(play.shot(when("line.please.end")+8).id=="decide","Give Marv a silent moment to make up his mind")
    assert(play.N>=1500 and play.N<=1800,"Keep the film between fifty and sixty seconds")
    return "PASS opening word at "..when("word.cardio.gooning")..", decision at "..when("line.please.end+8")..", toast hands "..when("word.toast.goons").." and "..when("word.toast.cleans")..", last word clear "..(when("moment.brass")-last["end"]).." frames before bolt"
end

function checks.test_cases(play)
    local report={}
    local largest,count=0,0
    local function edge(first,last,who,side,phone,x,place)
        place=place or function(f) return prop_at(phone,f) end
        local widest,offset,peak=0,0,first
        for f=first,last do
            local at,r=place(f)
            local thumb=r.T*(d.grip(play.pose(who,f),side,{1})-at)
            local edge=vec(x,clip(thumb[2],-.086,.086),clip(thumb[3],-.0065,.0065))
            local mm=length(thumb-edge)*1000
            if mm>widest then widest,offset,peak=mm,thumb[1]*1000,f end
            count=count+1
        end
        largest=math.max(largest,widest)
        report[#report+1]=string.format("%s.%s %.2f mm to %s edge at frame %d, x %.2f mm",who,side,widest,phone,peak,offset)
    end
    edge(0,749,"G","R","black",-.042)
    edge(825,1140,"M","L","white",.042)
    edge(1425,1545,"G","L","white",.042)
    edge(1588,1611,"G","L","case in car",.042,require("car").white)
    local status=string.format("%d thumb positions, ",count)..table.concat(report,", ")
    assert(largest<=8,status)
    return "PASS "..status
end

local function wrists(play,start,finish)
    local largest,owner,peak,count=0,"",0,0
    for f=start,finish-1 do
        for _,who in ipairs(play.shot(f).visible) do
            local joints=play.pose(who,f).P
            for _,side in ipairs{"L","R"} do
                local axis=joints["wrist."..side]
                local forearm=norm(axis-joints["lowerarm01."..side])
                local fingers=norm(joints["finger3-1."..side]-axis)
                local angle=deg(acos(clip(dot(forearm,fingers),-1,1)))
                count=count+1
                if angle>largest then largest,owner,peak=angle,who.."."..side,f end
            end
        end
    end
    local report=string.format("%d wrist positions, deepest bend %.1f degrees for %s at frame %d",count,largest,owner,peak)
    assert(count>0 and largest<=80,report)
    return "PASS "..report
end

function checks.test_reading_wrists(play)
    return wrists(play,0,649)
end

function checks.test_exchange_wrists(play)
    return wrists(play,649,1107)
end

function checks.test_reaction_wrists(play)
    return wrists(play,1107,1384)
end

function checks.test_bundle_wrists(play)
    return wrists(play,1384,1546)
end

function checks.test_departure_wrists(play)
    return wrists(play,1546,play.N)
end

function checks.constraints(play,c)
    local function sync(id,frame,layer,level)
        c.foley(id,frame,function()
            return play.onset(layer,level,(frame-1)*1600,(frame+1)*1600)
        end,{tolerance_samples=400})
    end
    sync("ping",when("moment.ping"),"foley",.006)
    sync("latch",when("moment.brass"),"foley",.006)
    sync("door",when("moment.shut"),"foley",.006)
    sync("radio",when("moment.click"),"music",.001)
    local ping=when("moment.ping")
    c.contact("rim",{ping,ping+1},function(f)
        local a,r=prop_at("fork",f)
        local tine=vec(0,-.035,0)+ry(require("trattoria").twirl(f))*vec(-.009,.181,-.008)
        local tip=a+r*tine
        local centre=vec(.151,.903,2.341)
        return tip,centre+norm(vec(tip[1]-centre[1],0,tip[3]-centre[3]))*.0325
    end,{tolerance=.001})
    local function reads(actor,side,name)
        return function(f)
            return d.grip(play.pose(actor,f),side),(prop_at(name,f))
        end
    end
    c.contact("black",{0,742},reads("G","R","black"),{tolerance=.012})
    c.contact("white",{872,1106},reads("M","L","white"),{tolerance=.012})
    c.contact("gift",{1425,1546},reads("G","L","white"),{tolerance=.024})
    c.contact("still",{0,1562},function(f)
        local a,r=prop_at("steel",f)
        return a+r*vec(.126,0,-.037),vec(.31,.777,2.488)+ry(7)*vec(.126,0,-.037)
    end,{tolerance=.0001,every=true})
    c.contact("grip",{799,when("line.ceiling.end")},function(f)
        local p=play.pose("B",f)
        return d.drawn(p,"R",p.P["finger1-1.R"]),(spot("steel.heel",f))
    end,{tolerance=.028})
    c.clearance("release",{1104,1107},function(f)
        return palm(play,"B","R",f)[2]-spot("steel.handle",f)[2]
    end,{minimum=.09,every=true})
    local live=when("moment.click")
    c.contact("station",{live,live+4},function(f)
        return d.grip(play.pose("M",f),"L",{2}),vec(-.088,.744,.407)
    end,{tolerance=.003,every=true})
    local car=require("car")
    local linen=require("linen")
    c.contact("folds",{1588,1742},function(f)
        local _,_,grip=car.fabric(f)
        return d.grip(play.pose("G",f),"R"),grip
    end,{tolerance=.002,every=true})
    local function nearest(f,onSurface)
        local at,r=car.fabric(f)
        local tuck=linen.folds(f,at,r)
        local best,x,y=1
        local function sample(a)
            local b=onSurface(a)
            local delta=dot(a-b,a-b)
            if delta<best then best,x,y=delta,a,b end
        end
        for k=0,11 do
            for i=0,16 do
                sample(tuck(i/16-.5,math.pi*(k-5)/10,1-k/11))
            end
        end
        for row=1,11 do
            for side=0,15 do
                sample(at+r*linen.padding(row,side))
            end
        end
        return x,y
    end
    c.contact("firstwipe",{1627,1656},function(f)
        return nearest(f,function(a)
            local hub=vec(.37,.879,.318)
            local p=rx(-23)*(a-hub)
            local centre=hub+rx(23)*norm(vec(p[1],p[2],0))*.174
            return centre+norm(a-centre)*.016
        end)
    end,{tolerance=.0035,every=true})
    c.contact("secondwipe",{1715,1727},function(f)
        return nearest(f,function(a)
            local knob=vec(-.088,.744,.419)
            local v=a-knob
            local scale=math.sqrt((v[1]/.015)^2+(v[2]/.015)^2+(v[3]/.012)^2)
            return knob+v*(1/scale)
        end)
    end,{tolerance=.0035,every=true})
    local function heart(who)
        return function(f)
            local _,normal=d.hand_axes(play.pose(who,f),"R")
            local surface=palm(play,who,"R",f)+normal*.023
            return surface,(spot(who..".chest.L",f))
        end
    end
    c.contact("cleans",{when("word.toast.cleans"),1519},heart("M"),{tolerance=.03})
    c.contact("blessing",{1531,1546},heart("B"),{tolerance=.03})
end

return checks
