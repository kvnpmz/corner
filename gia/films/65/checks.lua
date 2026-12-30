local aim=require("aim")
local x=require("business")
local checks={
    hidden={
        armour="The vest lands between Gus and Marv's shoes.",
        targets="He already wears the patch on his left eye.",
        stick="Focus moves from his face to the rubber foot.",
        retirement="The patch replaces his hand.",
        letters="Only the two printed rows and the lot card are in frame.",
        keys="The ring and the winning bid fill the frame below her chin.",
        shock="Tilt from his face to his chest.",
        command="Gus closes his eyes before the order.",
        duck="Her eyes are squeezed shut behind the umbrella.",
        swap="Both eyes are obscured by his hand and patch.",
        kick="The shoe and vest fill the frame."
    },
    floor=aim.floor,
    cast={M="shirt",G="shirt",
        A={adapter="women",seed=651,band="13263e",locks_tint={9,9,10},dress=true},
        B={adapter="women",seed=652,band="854494",locks_tint={10,8,8},dress=true},
        P={adapter="formal",seed=653,tie="bow"},H={adapter="formal",seed=654,tie="bow"},
        W={adapter="women",seed=655,band="911b35",locks_tint={7,7,8},dress=true}}
}
checks.silence={{"music","moment.bang",null},{"dialogue","line.rest.end",null},{"foley",0,"line.terms.end"},{"foley","line.name.end","line.order.start"}}
checks.match={115,164,186,213,217,218,399,505,514,585,597,630,635,799,870,1036,1115,1214,1238,1292,1305,1315,1478,1494,1516,1531,1545,1559,1659,1715,1749,1783}
function checks.test_pistol(play)
    local bang=when("moment.bang")
    assert(play.shot(bang).id=="shock" and bang>when("line.car.end") and bang<when("line.sold.start"),"The gavel interrupts the music between bid and sale")
    for f=1200,play.N-1 do
        local _,r=x.pistol(play.pose("A",f),f)
        assert((r*vec(1,0,0)).y>.99,"muzzle left ceiling "..f)
    end
    return "PASS The auctioneer points straight up from the last bid through the end. One gavel between car and sale."
end
function checks.test_order(play)
    local lines={}
    for i,e in ipairs(play.events) do lines[e.id]=e end
    for id,words in pairs({terms="You give the orders.",watch="Nobody could stand to watch.",shut="You can't aim with your eyes shut.",tonight="Tonight you promised to stop. Now they can aim.",sold="Sold to Gus.",order="Goon."}) do
        assert(lines[id] and lines[id].text:find(words,1,true),"missing story beat "..id)
    end
    assert(lines.shut["end"]<lines.curtains.start and lines.curtains.start<660,"Explain the misses before the curtains joke")
    assert(lines.sold.start<lines.say.start and lines.say.start<lines.evening.start and lines.evening.start<lines.name.start,"Confirm the terms before Gus gives the order")
    assert(when("line.order.start")-when("line.name.end")==29,"leave the silence inside the order")
    assert(play.row("G",lines.order.start).blink>.95,"Gus must shut his eyes before the order")
    assert(play.events[#play.events].speaker=="M" and play.events[#play.events].id=="rest","Marv closes")
    assert(when("moment.knock")>lines.rest["end"] and play.N-lines.rest["end"]>=90,"Leave Mom a silent three seconds after the rhyme")
    local g=require("guests")
    for _,k in ipairs{"B","H","W","P"} do
        assert(g.raise(k,134)==1 and g.raise(k,1716)==(k=="B" and 1 or 0),"bidder "..k)
    end
    assert(g.raise("B",399)==1 and g.raise("B",1036)==1 and play.row("B",1756).blink<.1,"Identify Mom twice and keep her watching")
    return "PASS The misses are explained early. Gus wins, shuts his eyes and waits 29 frames. Only Mom raises her paddle after Marv's rhyme."
end

local function inside(v,pt,margin)
    local eye=vec(.155,aim.height(v),4.5)
    local hit=(pt-eye)*((4.5-.562)/(4.5-pt.z))-vec(0,.256,-3.938)
    return length(hit)+margin<.198
end

function checks.test_memory(play)
    for _,v in ipairs(aim.views) do
        local f=v.start
        assert(play.shot(f).id==v.id and play.shot(f+12).id==v.id,"Hold on "..v.id)
        assert(play.row(v.person,f-3).blink<.25 and play.row(v.person,f+5).blink>.9,"Watch then shut eyes in "..v.id)
        if v.draw then
            for j=v.draw+10,f do
                local m=play.pose("M",j)
                local bottle,r=x.bottle(m,j)
                assert(inside(v,m.H,.06) and inside(v,bottle+r*{0,.169,0},.036),"Show both eyes and the whole cap in the scope at "..j)
            end
            local _,at=aim.skip(v,f)
            local _,nextY=aim.skip(v,f+1)
            local _,lost=aim.skip(v,f+13)
            assert(abs(at)<.005 and nextY<at-.006 and lost<-.55,"Scope must leave Marv with the flinch in "..v.id)
        end
    end
    return "PASS Both scopes contain eyes and cap before the sky. All five watchers shut their eyes on cue."
end

function checks.test_aim(play)
    local groups={0,0,0}
    for i=1,12 do
        local a,b,_,before=aim.dot(i,769)
        local tx,ty,_,locked=aim.dot(i,801)
        assert(before==0 and locked==1 and abs(tx)<.15 and ty<-.11 and ty>-.2,"set sight "..i)
        local moved
        for f=802,1559 do
            local px,py,_,strength=aim.dot(i,f)
            if not moved and (px~=tx or py~=ty or strength~=1) then
                local v=aim.pair(f)
                assert(v and f==v.start+1 and play.row(v.person,f).blink>.1,"Aim should follow the face on frame "..f)
                moved=v
                local group=({flinch=1,duck=2,swap=3})[v.id]
                groups[group]=groups[group]+1
            end
            if moved and f>=moved.start+11 then assert(strength==0 and abs(px)>.2,"Returning dot "..i) end
        end
        assert(moved,"Stuck dot "..i)
    end
    assert(groups[1]==6 and groups[2]==4 and groups[3]==2 and play.shot(when("moment.clear")).id=="clear","Leave a clean shirt")
    return "PASS 12 steady sights through the order. Six, four and two depart with their owners and stay off."
end

function checks.test_keys(play)
    local b=require("ballroom")
    for f=879,play.N-1 do
        local id=play.shot(f).id
        local expected=({price="212",dollar="213",keys="sold"})[id]
        if expected then assert(b.bid(f)==expected,"Incorrect bid in "..id.." at "..f) end
        if f>=1301 then assert(b.bid(f)=="sold","Do not reopen the sale") end
    end
    local last=vec(-.356,1.127,.296)
    for f=1301,1314 do
        local pos=x.ring(play.pose("A",f),f)
        assert(pos.y>=last.y-.001 and length(pos-last)<.06,"Keep the key ring with the auctioneer's hand at "..f)
        last=pos
    end
    assert(last.y>1.35 and play.shot(when("line.say.start")).id=="buyer","Lift the keys before Gus checks the terms")
    return "PASS The board agrees with both bids. The auctioneer lifts the keys and the sale stays closed."
end
return checks
