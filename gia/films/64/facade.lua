local paper=require("paper")
local facade={}
--- This side of the street gets the morning light. The notices went up before the shutters opened.
function facade.build(m)
    local rnd=rng(5918)
    local function block(x,y,z,w,h,d,c,t,s)
        m:box({x,y,z},{w,h,d},c,t or "plaster",2,s or 0)
    end
    local teal,green,ivory,rust="265359","507c73","ffe1aa","b05b41"
    block(0,-.102,0,90,.2,25,"78666a","plaster",30)
    for j=1,8 do for i=-35,35 do
        block(i*.415+.207*(j%2),-.022,.18+.253*j,.407,.044,.245,rnd:choice{"9d8b82","877372","9c8578","968380","958377"},"plaster",30)
    end end
    block(0,2.9,-1.06,50,7,.2,"f1b67a")
    block(0,.644,-.96,50,.39,.052,"c07951")
    block(0,.867,-.934,50,.055,.084,"ffd494")
    for j=0,3 do
        for i=-5,5 do
            block(.49*i+j%2*.25,.047+j*.101,-.411,.483,.096,1,rnd:choice{"b07f61","b78a73","d6a480","c78868"})
        end
    end
    for i=-22,22 do block(.69*i,.415,-.38,.68,.079,1.06,"e1bc95") end
    for _,x in ipairs{-11,-8,-5,-3,4,7,10,13,16,19} do
        block(x,1.713,-.939,1.17,2.049,.13,ivory)
        block(x,1.713,-.861,.92,1.869,.106,teal,"elm")
        block(x,1.716,-.794,.78,1.73,.05,"344353","grain")
        block(x,1.715,-.758,.04,1.76,.043,ivory)
        block(x,1.794,-.758,.79,.052,.043,ivory)
        block(x,.754,-.85,1.27,.104,.578,ivory)
        for _,s in ipairs{-1,1} do
            block(x+.768*s,1.724,-.915,.428,2.1,.11,green,"elm")
            for j=1,14 do block(x+.768*s,.696+j*.135,-.844,.363,.093,.057,teal,"elm") end
        end
        block(x,3.451,-.899,3.04,.39,.44,rust)
        block(x,3.327,-.81,3.04,.106,.542,ivory)
        block(x,4.619,-.873,1.016,1.61,.16,teal,"elm")
        block(x,4.619,-.759,.872,1.50,.08,"485162","grain")
        block(x,4.619,-.69,.061,1.50,.06,ivory)
        block(x,4.619,-.695,.882,.061,.06,ivory)
        if x==-5 or x==-8 then paper.sheet(m,"G",.438,vec(x+1.23,1.456,-.775),rz(-8)) end
    end
    for i=1,5 do
        local z=2.98*i-3.3
        block(19,3.2,z,4,7.8,3.015,i%2==0 and "bc7752" or "e19966")
        for j=1,3 do
            block(16.91,1.72*j,z,.21,1.38,1.24,ivory)
            block(16.779,1.72*j,z,.11,1.21,1.071,"445460")
            block(16.69,1.72*j,z,.09,1.21,.07,ivory)
            block(16.65,1.72*j-.71,z,.48,.132,1.40,"f4ba86")
        end
    end
    for _,x in ipairs{-1.4,1.86} do
        block(x,1.817,-.926,.58,3.11,.117,teal,"elm")
        for i=-1,1,2 do block(x+.252*i,1.817,-.86,.056,3.10,.08,green,"elm") end
        for i=0,28 do
            m:at({x,.615+.095*i,-.842},rx(-14),function(m)
                m:box({0,0,0},{.435,.075,.044},i%5==0 and "477169" or green,"elm")
            end)
        end
    end
    for j=1,2 do
        local x=1.144+.10*j
        block(x,1.844,-.902,.119,3.852,.131,j==1 and "db955d" or "ffcb8a")
    end
    for i=0,7 do block(1.318,.67+.392*i,-.834,.24,.346,.081,ivory) end
    block(.24,2.88,-.906,1.384,1.63,.135,teal,"elm")
    for j=-1,1,2 do
        block(.24+.308*j,2.895,-.825,.518,1.48,.046,"314556","grain")
        block(.24+.308*j,2.88,-.786,.051,1.49,.046,"e3b67a","elm")
        block(.24+.788*j,2.76,-.904,.137,1.43,.174,ivory)
    end
    for j=0,2 do block(.24,2.265+j*.411,-.78,1.37,.045,.041,"e3b67a","elm") end
    block(.24,2.08,-.78,1.88,.123,.47,ivory)
    block(.24,2.008,-.867,1.625,.055,.291,rust)
    for _,x in ipairs{-.335,.807} do
        block(x,2.203,-.606,.29,.178,.19,rust)
        block(x,2.284,-.606,.321,.047,.22,"df8543")
        for i=1,17 do
            local u=x+rnd:uniform(-.20,.20)
            local y=rnd:uniform(2.268,2.422)
            m:ball({u,y,-.628+rnd:uniform(-.093,.103)},{.055,.073,.057},rnd:choice{"244735","416340","637739","627947"},"grain",7,.47)
            if i%2==0 then m:ball({u,y+.032,-.51},.039,rnd:choice{"fa6c42","dd3e36","fa8a66"},"cloth",7,.44) end
        end
    end
    for i=-4,4 do block(.24+.191*i,2.366,-.45,.014,.584,.018,"322b35","metal") end
    for i=0,1 do block(.24,2.595+i*.066,-.45,1.68,.028,.042,"322b35","metal") end
    block(.69,1.19,.324,.15,2.38,.14,"754630","elm")
    block(.69,2.377,.324,.18,.06,.157,"59332b","elm")
    for _,y in ipairs{.16,.28,2.114} do block(.69,y,.325,.166,.041,.154,"403438","metal") end
    for i,v in ipairs{{-1.16,1.41,-.765,.367,5},{-1.082,2.13,-.785,.31,-8},{-1.26,2.61,-.781,.32,12},{1.24,.98,-.766,.38,6},{1.266,1.65,-.757,.396,-7},{-.866,.703,-.87,.263,-7}} do
        paper.sheet(m,"G",v[4],vec(v[1],v[2],v[3]),rz(v[5]))
    end
end
return facade
