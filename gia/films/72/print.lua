local d=require("house.drawing")
local paper={}
local cream,gold,night,red="ffefc9","eeb557","15373d","962438"
local function money()
    local p=d.page(320,640,"d9e5b1")
    local ink="275449"
    p:rectangle({17,17,303,623},ink)
    p:rectangle({25,25,295,615},"b2c996")
    for i=1,9 do p:rectangle({50,160+31*i,270,165+31*i},ink) end
    p:ellipse({67,195,253,445},ink)
    p:ellipse({79,208,241,432},"a1b889")
    p:ellipse({119,251,195,347},ink)
    p:ellipse({100,337,217,398},ink)
    for _,y in ipairs{54,492} do p:fit("$100",{38,y,282,y+91},ink,true) end
    return p:grain(5)
end
local function crest()
    local p=d.page(1360,500,red)
    for _,i in ipairs{9,20} do
        for _,y in ipairs{i,500-i} do p:rectangle({10,y-2,1350,y+2},gold) end
    end
    for _,x in ipairs{232,1128} do
        p:ellipse({x-40,52,x+6,101},gold)
        p:ellipse({x-6,52,x+40,101},gold)
        p:polygon({{x-39,85},{x+39,85},{x,131}},gold)
    end
    p:fit("CHARITY",{338,40,1022,143},gold,true)
    p:fit("ARM WRESTLING",{36,173,1324,318},cream,true)
    p:fit("C H A M P I O N S H I P",{131,362,1229,446},gold)
    return p:grain(5)
end
function paper.maps()
    return {seal=d.sign("1",206,206,"ab5b27","ffeb7f",nil,true):grain(5),
        first=d.sign("1",206,206,"9c2630","ffef98",nil,true):grain(5),
        benefit=crest(),bank=money(),
        finals=d.sign("FINALS",706,190,night,cream,gold,true):grain(4),
        lotion=d.sign("LOTION",640,338,"fff2c7","1b5048","ba813f",true):grain(3)}
end
return paper
