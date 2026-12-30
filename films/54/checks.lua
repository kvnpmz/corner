local d=require("house.drawing")
local checks={
    floor=function(who,f,info)
        if f>=1580 then return info.car end
        return 0
    end,
    principal={secret="G",readagain="G",passing="G",honored="G",toast="M",blessing="B"},
    silence={{"music",0,"moment.click"},{"dialogue","line.family.end"}},
    audible={{"music","moment.click"}},
    sights={
        {"M","G",{15,30},6},
        {"G","black",{12,30},7},
        {"G","M",{150,240},10},
        {"M","G",{150,230},10},
        {"M","white",{850,900,930},7},
        {"M","G",{1040,1050},10},
        {"M","white",{1140,1170},8},
        {"G","white",{1415,1425},8}
    },
    match={15,60,100,150,230,290,370,400,440,500,600,680,740,775,795,850,940,1000,1080,1140,1210,1230,1300,1360,1410,1460,1550,1585,1600,1640,1790},
    hidden={
        lockeddoor="The guard wears opaque dark glasses.",
        basket="Overhead on the basket. The old man's crown hides his face.",
        risk="Above the two hands and the phone. His head is bowed over the table.",
        clink="Close on the fork and glass.",
        release="Close on the grip as the boss lets go. The barrel stays in frame.",
        bolt="Only the guard's hand and brass are in the shot.",
        wheel="Only the two hands and napkin matter at the wheel.",
        putaway="The phone and pocket are below his belt.",
        dial="The passenger's finger and driver's cloth take turns at the knob.",
        present="The napkin-wrapped phone is passed between the two hands below the faces.",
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
        pairs[#pairs+1]={"Marv",people.M.mesh,"Gus",people.G.mesh,0}
    end
    if people.B and f>=1395 and f<1441 then
        local a,r=prop_at("white",f)
        local bare=d.shape(function(m)
            m:at(a,r,function(m) require("objects").phone(m,true) end)
        end)
        local napkin=d.shape(function(m)
            m:at(a,r,function(m) require("linen").bundle(m,f) end)
        end)
        pairs[#pairs+1]={"Boss's left hand",d.hand_shapes("B").L,"phone under napkin",bare,.002}
        pairs[#pairs+1]={"Boss's fingers",d.hand_shapes("B").L,"napkin",napkin,.0045}
        pairs[#pairs+1]={"Gus's fingers",d.hand_shapes("G").L,"white",bare,.0045}
        pairs[#pairs+1]={"Gus's fingers",d.hand_shapes("G").L,"napkin",napkin,.0045}
    end
    if people.B and people.G then
        pairs[#pairs+1]={"Boss",people.B.mesh,"Gus",people.G.mesh,0}
    end
    if people.G and f>=827 and f<888 then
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
        if f<746 then
            local edge=d.shape(function(m)
                m:box({0,.701,1.525},{1.46,.088,2.4},"e1b990","cloth")
            end)
            local place=d.shape(function(m)
                m:at({0,.745,2.493},ry(180),require("trattoria").plate)
                m:at({-.334,.746,2.478},ry(-8),require("objects").basket)
            end)
            pairs[#pairs+1]={"Boss's resting hand",hands.L,"tabletop",edge,0}
            pairs[#pairs+1]={"Boss's resting hand",hands.L,"place setting",place,0}
        end
        if f<799 then
            local gun=d.prop_shape("steel",f)
            pairs[#pairs+1]={"Boss's hand",hands.R,"gun before test",gun,f>=780 and .003 or 0}
            if f<746 then
                pairs[#pairs+1]={"fork",d.prop_shape("fork",f),"gun",gun,0}
            end
        end
    end
    if people.G and f<1580 then
        local phone=f<778 and "black" or "white"
        local hem=d.shape(function(m)
            require("patrons").hem(m,people.G.pose)
        end)
        pairs[#pairs+1]={"Gus's hem",hem,phone,d.prop_shape(phone,f),0}
    end
    if f<1580 then
        local function grip(who,object)
            if not people[who] then return end
            local cuffs=d.shape(function(m)
                require("patrons").wrists(who,m,people[who].pose)
            end)
            pairs[#pairs+1]={who.." wrists",cuffs,object,d.prop_shape(object,f),0}
        end
        if f<801 then grip("G","black") grip("M","black") end
        if f<746 then grip("B","fork") end
        if f>=799 and f<1256 then grip("B","steel") end
        if f>=774 then grip("M","white") grip("B","white") grip("G","white") end
    end
    if people.G and f>=1593 and f<1747 then
        local car=require("car")
        local hands=d.hand_shapes("G")
        local towel=d.shape(function(m) car.towel(m,f) end)
        local cuffs=d.shape(function(m) require("patrons").wrists("G",m,people.G.pose) end)
        pairs[#pairs+1]={"G.R",hands.R,"striped cloth",towel,.0045}
        pairs[#pairs+1]={"G.L",hands.L,"striped cloth",towel,0}
        pairs[#pairs+1]={"G wrists",cuffs,"striped cloth",towel,0}
        if f>=1623 and f<1688 then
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
            pairs[#pairs+1]={"Cloth",towel,"wheel",rim,f>=1629 and f<1668 and .010 or 0}
            pairs[#pairs+1]={"G.R",hands.R,"wheel",rim,0}
            pairs[#pairs+1]={"G.L",hands.L,"wheel",rim,f>=1675 and .004 or 0}
        elseif f>=1688 then
            local knob=d.shape(function(m)
                m:ball({-.088,.744,.419},{.015,.015,.012},"ffffff","grain",8)
            end)
            pairs[#pairs+1]={"Cloth",towel,"knob",knob,f>=1720 and f<1732 and .0045 or 0}
            pairs[#pairs+1]={"G.R",hands.R,"knob",knob,0}
            pairs[#pairs+1]={"M.L",d.hand_shapes("M").L,"knob",knob,f>=1697 and f<1702 and .002 or 0}
            pairs[#pairs+1]={"M.L",d.hand_shapes("M").L,"striped cloth",towel,0}
        end
        if f<1620 then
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
    assert(#play.events==24,"Tell the released script in twenty four lines")
    assert(first.start==0 and first.id=="title" and first.speaker=="B","Start with the old man's rule of one fed")
    assert(when("word.title.goons")<24,"Name the goons in the opening beat")
    assert(last.id=="family" and last.speaker=="M","Marv must rhyme with family")
    assert(last["end"]<when("moment.brass"),"Wait for means before the bolt")
    assert(when("line.sick.end")<=when("moment.ping"),"Strike the glass after Marv's disgust")
    assert(when("moment.ping")<when("line.order.start"),"Strike before the order")
    assert(when("line.beautiful.end")<when("moment.stop") and when("moment.stop")<when("line.clear.start"),"Stop the fork between respect and the verdict")
    assert(when("moment.stop")<when("cue.acquits.peak") and when("cue.acquits.peak")<when("line.clear.start"),"Boss nods before he acquits")
    assert(play.shot(when("line.clear.end")+8).id=="returnphone","Give Marv time to take the black phone back")
    assert(when("line.last.start")>when("moment.stop"),"The last phone offer follows the verdict")
    assert(play.shot(when("line.last.start")).id=="slide","Watch the last phone slide under the offer")
    assert(when("cue.handbundle.peak")<when("line.toast.start") and when("cue.letgo.peak")<when("line.toast.start"),"Finish passing the wrapped phone before the toast")
    assert(when("word.toast.goons")+18<=when("word.toast.cleans"),"Give him time for two separate gestures")
    assert(when("cue.shut.start")<when("line.cleanup.start"),"Close Gus's eyes as the memory comes")
    assert(when("cue.shut.end")>when("line.day.end") and when("cue.shut.end")<=when("line.verdict.start"),"Keep the memory behind his eyes until the verdict")
    assert(when("cue.hatoff.peak")<when("cue.shut.end"),"Let the hat come off before Gus opens his eyes")
    assert(when("cue.offgun.peak")<when("line.verdict.start") and when("cue.relent.peak")<when("line.verdict.start"),"Let the boss take his hand off the gun before the verdict")
    assert(when("cue.returnsalute.peak")>last["end"],"Return the salute after the rhyme")
    assert(when("cue.open.peak")<when("shot.parked.start"),"Open the bolt before the coupe")
    assert(play.N>=1500 and play.N<=1800,"Keep the film between fifty and sixty seconds")
    return "PASS "..#play.events.." lines, goons at "..when("word.title.goons")..", fork ping "..when("moment.ping")..", verdict "..when("line.clear.start")..", toast hands "..when("word.toast.goons").." and "..when("word.toast.cleans")..", eyes shut "..when("cue.shut.start").." to "..when("cue.shut.end")..", bolt "..(when("moment.brass")-last["end"]).." frames after the rhyme"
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
    edge(0,775,"G","R","black",-.042)
    edge(924,1272,"M","L","white",.042)
    edge(1433,1564,"G","L","white",.042)
    edge(1593,1616,"G","L","case in car",.042,require("car").white)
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
    return wrists(play,0,390)
end

function checks.test_exchange_wrists(play)
    return wrists(play,390,764)
end

function checks.test_reaction_wrists(play)
    return wrists(play,764,1226)
end

function checks.test_bundle_wrists(play)
    return wrists(play,1226,1580)
end

function checks.test_departure_wrists(play)
    return wrists(play,1580,play.N)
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
    c.contact("black",{0,774},reads("G","R","black"),{tolerance=.012})
    c.contact("white",{924,1272},reads("M","L","white"),{tolerance=.012})
    c.contact("gift",{1433,1564},reads("G","L","white"),{tolerance=.024})
    c.contact("still",{0,1580},function(f)
        local a,r=prop_at("steel",f)
        return a+r*vec(.126,0,-.037),vec(.31,.777,2.488)+ry(7)*vec(.126,0,-.037)
    end,{tolerance=.0001,every=true})
    c.contact("grip",{799,when("line.day.end")},function(f)
        local p=play.pose("B",f)
        return d.drawn(p,"R",p.P["finger1-1.R"]),(spot("steel.heel",f))
    end,{tolerance=.028})
    c.clearance("release",{1237,1240},function(f)
        return palm(play,"B","R",f)[2]-spot("steel.handle",f)[2]
    end,{minimum=.09,every=true})
    local live=when("moment.click")
    c.contact("station",{live,live+4},function(f)
        return d.grip(play.pose("M",f),"L",{2}),vec(-.088,.744,.407)
    end,{tolerance=.003,every=true})
    local car=require("car")
    local linen=require("linen")
    c.contact("folds",{1593,1747},function(f)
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
    c.contact("wheelwipe",{1632,1661},function(f)
        return nearest(f,function(a)
            local hub=vec(.37,.879,.318)
            local p=rx(-23)*(a-hub)
            local centre=hub+rx(23)*norm(vec(p[1],p[2],0))*.174
            return centre+norm(a-centre)*.016
        end)
    end,{tolerance=.0035,every=true})
    c.contact("secondwipe",{1720,1732},function(f)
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
    c.contact("marvsheart",{when("word.toast.cleans"),1548},heart("M"),{tolerance=.03})
    c.contact("blessing",{1555,1564},heart("B"),{tolerance=.03})
end

return checks
