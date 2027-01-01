local deluxe={}
local ink,hide,edge,gold,steel="391b25","963541","c05641","d7a454","9ea6a4"

function deluxe.angle(f)
    local down=ease(f,when("moment.spit")+10,when("moment.spit")+32)-ease(f,when("shot.taxi.start")-1,when("shot.taxi.start"))
    local marv=ease(f,when("shot.perk.start")-1,when("shot.perk.start"))
    return -18*down-(14+17*ease(f,when("line.mine.start")+16,when("line.mine.start")+50))*marv
end

function deluxe.chair(m,f)
    m:at({0,0,.38},function(m)
        m:part("pedestal",function(m)
            m:lathe({0,0,.07},{{0,.34},{.03,.347},{.057,.302},{.11,.135},{.15,.114},{.17,.084},{.372,.081}},steel,"grain",20,.49,4)
            m:lathe({0,0,.07},{{.112,.14},{.139,.137},{.164,.124},{.191,.104}},gold,"grain",20,.49,4)
            m:box({0,.348,.083},{.535,.091,.481},ink,"elm")
            m:lathe({0,.424,.114},{{-.07,.258,.22},{-.045,.307,.268},{-.013,.312,.269},{.017,.292,.264},{.033,.25,.232},{.035,0}},hide,"grain",24,.6,4)
            for _,s in ipairs{-1,1} do
                m:tube({{s*.26,.37,-.07},{s*.307,.632,-.06},{s*.307,.632,.28},{s*.28,.38,.25}},.023,steel,"grain",10,.6,4)
                m:box({s*.307,.664,.123},{.094,.067,.435},ink,"elm")
                m:box({s*.307,.699,.123},{.094,.024,.43},hide,"grain")
                m:ball({s*.307,.677,.338},{.044,.032,.013},gold,"grain",12,.5,4)
                m:ball({s*.287,.46,-.035},{.023,.045,.045},gold,"grain",12,.5,4)
                m:tube({{s*.197,.34,.275},{s*.197,.095,.46},{s*.197,.062,.58}},.022,steel,"grain",10,.5,4)
            end
            m:box({0,.058,.60},{.47,.05,.24},ink,"grain")
        end)
        m:at({0,.55,0},rx(deluxe.angle(f)),function(m)
            m:part("tufted",function(m)
                m:box({0,.195,-.195},{.54,.572,.089},ink,"elm")
                for j=-3,3 do
                    m:lathe({.071*j,0,-.152},{{-.062,.02,.011},{-.038,.041,.038},{.445,.041,.04},{.494,.034,.032},{.5,0,0}},hide,"grain",10,.67,4)
                end
                for _,s in ipairs{-1,1} do
                    m:tube({{s*.271,-.06,-.153},{s*.271,.458,-.153},{s*.244,.496,-.153},{s*.18,.496,-.153}},.012,edge,"grain",9,.5,4)
                    m:box({s*.062,.543,-.187},{.022,.207,.026},gold,"grain",1,4)
                    for j=0,5 do m:ball({s*.258,.072*j,-.133},.009,gold,"grain",7,.5,4) end
                end
                m:box({0,.616,-.148},{.247,.121,.075},ink,"grain")
                m:ball({0,.617,-.091},{.134,.078,.072},ink,"grain",20,.54,4)
            end)
        end)
    end)
end
return deluxe
