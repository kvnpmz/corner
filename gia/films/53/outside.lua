local ops = require("operations")
local PANEL,CHROME = ops.PANEL,ops.CHROME
local outside = {}

--- Look through the security gate into the warm light beyond it.
function outside.gate(m)
    m:box({0,-.04,-2},{11,.08,13},"73506a","elm")
    m:box({0,3.156,-2.431},{4,.18,6},"efa66f","plaster")
    for _,s in ipairs{-1,1} do
        m:box({2.235*s,1.95,.265},{3.21,4,.224},"6d516b","plaster")
        m:box({s*.621,1.19,.393},{.098,2.38,.165},PANEL,"metal")
        m:box({s*.584,1.19,.479},{.042,2.38,.012},"d69386","metal")
        m:box({s*1.359,1.769,-3},{.2,3.65,6.3},"a87960","plaster")
        for _,z in ipairs{-.865,-1.9,-3.1,-4.3} do
            m:box({s*1.221,1.64,z},{.124,3.34,.106},"442e40","metal")
            m:box({s*1.142,1.68,z},{.049,1.43,.101},"ffc682","grain",1,-1)
        end
    end
    m:box({0,2.883,.32},{1.61,1.208,.21},PANEL,"metal")
    m:hang("war",1.077,.193,{0,2.424,.439},false,-1)
    m:box({0,1.443,-4.3},{3,4,.21},"ca8667","plaster")
    for _,x in ipairs{-.64,0,.64} do
        m:box({x,1.647,-4.111},{.594,2.74,.026},"f5a564","grain",1,-1)
        for _,y in ipairs{.433,1.103,1.783,2.447,3.12} do
            m:box({x,y,-4.079},{.652,.028,.059},PANEL,"metal")
        end
    end
    m:box({-.814,1.344,.445},{.236,.337,.097},"251e30","metal")
    m:box({-.814,1.344,.492},{.224,.318,.025},"685467","metal")
    m:box({-.814,1.324,.51},{.186,.165,.024},"201d34","metal")
    m:hang("badge",.171,.049,{-.814,1.46,.513},false,-1)
    for j=0,4 do m:box({-.893+.04*j,1.216,.509},{.021,.019,.013},"a2868a","metal") end
end

--- Slide each bolt back four frames after its neighbour.
function outside.latch(m,i,f)
    local u = ease(f,928+i*4,933+i*4)
    local x = i==0 and -.813 or -.87
    local z = .47-1.31*i
    m:box({x,1.053,z},{.364,.193,.118},PANEL,"metal")
    for _,y in ipairs{.976,1.125} do
        m:box({x,y,z+.077},{.351,.047,.054},CHROME,"metal")
    end
    m:box({x+.202-.225*u,1.051,z+.062},{.369,.079,.055},"f4cba1","metal")
    m:box({x+.43,1.05,z+.094},{.141,.202,.043},"55425b","metal")
    for _,j in ipairs{-1,1} do
        m:ball({x+.43,1.052+j*.067,z+.118},.015,"b09f9a","metal",6)
    end
    m:box({x-.141,1.05,z+.105},{.034,.074,.006},u==0 and "ff3161" or "57ffae","grain",1,-1)
end

function outside.gate_move(m,f)
    m:at({.582,0,.297},ry(104*ease(f,1190,1218)),function()
        m:box({-.575,1.146,0},{1.15,2.292,.088},"50435f","metal")
        for _,y in ipairs{.51,1.626} do
            m:box({-.574,y,.048},{.99,.807,.018},"6d5368","metal")
            m:box({-.574,y,.059},{.914,.737,.015},"5b445c","metal")
        end
        m:hang("war",.734,.136,{-.575,1.636,.071},false,-1)
        for _,y in ipairs{1.263,1.98} do
            m:box({-.575,y,.071},{.847,.012,.007},"e6a168","grain",1,-1)
        end
        m:box({-.94,1.052,.105},{.075,.144,.088},"ada2a4","metal")
        m:box({-.849,1.071,.153},{.235,.034,.041},"c7b385","metal")
    end)
    local green = f>=925
    m:box({-.814,1.325,.524},{.156,.135,.005},green and "42ec87" or "f53049","grain",1,-1)
    m:box({-.814,1.302,.532},{.068,.047,.005},"251b30","grain",1,-1)
    local p = {}
    for i=0,10 do
        local t = i*(pi/10)
        p[i+1] = {-.849+.035-.029*cos(t)+(green and .051 or 0),1.327+.041*sin(t),.533}
    end
    m:tube(p,.007,"241b34","grain",6,.45,-1)
    if f<1190 then outside.latch(m,0,f) end
end

function outside.hall(m)
    m:box({0,-.064,-4},{4,.128,13},"6c5666","elm")
    m:box({0,2.9,-4},{4,.121,14},"493450","plaster")
    m:box({0,1.5,-9.33},{4,3,.12},"362942","plaster")
    m:hang("exit",1.27,.467,{0,2.3,-9.19},false,-1)
    for j=1,7 do
        local z = .36-j*1.31
        for _,s in ipairs{-1,1} do
            m:box({s*1.43,1.47,z},{1.12,3,.227},"503c55","metal")
            m:box({s*.852,1.45,z},{.121,2.9,.13},"907185","metal")
            m:box({s*.769,1.451,z},{.032,2.814,.068},"ffc48a","grain",1,-1)
        end
        m:box({0,2.649,z},{1.71,.391,.251},"392943","metal")
        m:box({0,2.468,z+.1},{1.266,.079,.122},"ffd185","grain",1,-1)
    end
end

--- Light the street windows in their original seeded order.
function outside.street(m)
    m:box({0,-.061,0},{28,.122,31},"786378","plaster",4)
    local random = rng(75)
    local colours = {"c78965","9c604b","90647a","ca9172"}
    for _,side in ipairs{-1,1} do
        m:box({side*3.89,.059,-.44},{2.524,.118,28},"ae826b","plaster")
        for z=-10,7 do
            m:box({side*2.601,.061,z},{.224,.147,.983},"cda895","plaster")
            m:box({side*2.017,.003,z},{.079,.005,.76},"efd9b8")
        end
        for i=0,3 do
            m:at({side*5.171,0,-8+i*5.232},ry(-90*side),function()
                m:box({0,4.12,-.3},{5.23,8.7,.57},colours[i+1],"plaster")
                for _,y in ipairs{.33,2.97,5.78,8.55} do
                    m:box({0,y,.05},{5.23,.142,.223},"ebb479","plaster")
                    m:box({0,y-.097,.029},{5.23,.052,.112},"753745","plaster")
                end
                for j=-1,1 do
                    local x = 1.691*j
                    for h=0,2 do
                        local y = 1.654+h*2.809
                        m:box({x,y,.082},{1.147,1.882,.181},"ffc997","plaster")
                        local lit = random:random()<.53
                        m:box({x,y,.173},{.994,1.683,.045},lit and "f6ab69" or "463850","grain",1,lit and -1 or 0)
                        m:box({x,y,.224},{.05,1.72,.044},"542e3f","elm")
                        for _,v in ipairs{-.84,.228,.83} do
                            m:box({x,y+v,.211},{1.039,.053,.036},"673345","elm")
                        end
                        for _,s in ipairs{-1,1} do
                            m:box({x+s*.661,y,.153},{.248,1.69,.132},"46475d","rib")
                        end
                        m:box({x,y-.914,.234},{1.234,.115,.49},"eab081","plaster")
                        if h>0 then
                            m:box({x,y-.262,.475},{1.28,.036,.041},"281928","metal")
                            for a=-4,4 do
                                m:box({x+.146*a,y-.566,.464},{.021,.604,.021},"251c2a","metal")
                            end
                        end
                    end
                end
            end)
        end
    end
    m:box({0,2.31,-10},{13,5,.6},"80556a","plaster")
    for i=-4,4 do
        m:box({i*1.34,1.967,-9.677},{1.02,2.636,.051},"41334b","elm")
        m:box({i*1.34,2.605,-9.64},{.926,.996,.052},"ffba74","grain",1,-1)
        m:box({i*1.34,2.588,-9.591},{.061,1.075,.041},"583443","elm")
    end
    for i=-4,4 do
        local x = i*1.34
        for _,y in ipairs{.658,2.052,3.183,4.391} do
            m:box({x,y,-9.548},{1.34,.087,.282},"c68162","plaster")
        end
        for _,s in ipairs{-1,1} do
            m:box({x+s*.563,2.592,-9.542},{.087,1.054,.191},"e7be90","plaster")
            m:box({x+s*.646,1.32,-9.496},{.123,1.853,.15},"7c4852","rib")
        end
        m:box({x,2.543,-9.526},{1.08,.031,.056},"693f46","elm")
        m:box({x,1.36,-9.619},{.378,1.258,.061},"584b58","elm")
        if i%2==0 then
            m:box({x,2.211,-9.352},{.811,.133,.332},"9e4447","plaster")
            for j=0,6 do
                m:ball({x+(j-3)*.114,2.306+.03*sin(j*4),-9.357},.111,"36524f","grain",6)
            end
        end
    end
    for _,v in ipairs{{-2.8,-3.4},{2.89,-5.64},{-2.82,1.776}} do
        local x,z = table.unpack(v)
        m:tube({{x,0,z},{x,.355,z},{x,.526,z},{x,2.985,z}},{.135,.133,.066,.045},"211e30","metal",8)
        m:box({x,3.186,z},{.271,.419,.263},"ffd99d","grain",1,-1)
        m:ball({x,3.432,z},{.279,.085,.251},"281e36","metal",8)
    end
end

return outside
