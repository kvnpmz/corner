local d=require("house.drawing")
local v={}
local red,light,claret,blue,coal,brass,chrome="b22f25","e65731","6c2327","204152","101e2b","e7ad52","9bb5b2"
function v.signs(maps)
    maps.fresh=d.sign("CLUB  DELUXE",873,142,"ffc361","632125","a84321",true):grain(5)
    maps.lane=d.sign("B4",175,105,"223739","fff1bc","edb262"):grain(6)
    local price=d.page(252,146,"182431")
    price:fit("CLUB",{6,7,246,46},"ffd17a")
    price:fit("$6",{12,50,240,141},"87f1c1")
    maps.money=price:grain(5)
    maps.slot=d.sign("PICK UP",409,86,"5a2628","fad48c","f7b666"):grain(5)
end
local function can(m,x,y,k)
    local col=({"269186","d85332","ffac33","658b37"})[k]
    m:lathe({x,y,0},{{0,0},{0,.032},{.013,.036},{.108,.036},{.117,.032},{.117,0}},col,"grain",12,.35)
    for _,h in ipairs{.008,.116} do m:tube({{x,h+y-.004,0},{x,h+y,0}},.035,chrome,"metal") end
    m:ball({x,y+.063,.033},{.017,.023,.004},"ffdf86","grain")
end
function v.build(m)
    m:box({.068,1.07,-.461},{1.27,2.14,.13},claret,"metal")
    m:box({0,1.14,-.386},{1.09,1.35,.064},coal,"metal")
    for j=0,8 do
        m:box({0,.65+j*.132,-.341},{.9,.113,.014},j%2==0 and "233543" or "293d49","metal")
    end
    for _,s in ipairs{-1,1} do
        m:box({s*.503,1.058,-.157},{.082,2.07,.704},red,"metal")
        m:box({s*.458,1.081,.17},{.021,1.63,.026},brass,"metal")
        m:box({s*.288,1.142,-.134},{.012,1.143,.389},blue,"metal")
        m:box({s*.287,1.136,.065},{.017,1.128,.016},chrome,"metal")
        m:box({s*.263,1.127,.037},{.007,1.065,.013},"ffda86","grain",1,-1)
        m:box({s*.42,1.1,.185},{.052,1.408,.051},claret,"metal")
        for j=1,7 do
            local h=.575+(j-1)*.146
            m:box({s*.37,h,-.057},{.156,.015,.372},chrome,"metal")
            can(m,s*.361,h+.009,1+(j+s)%4)
        end
        for i=0,5 do m:ball({s*.507,.215+i*.32,.194},.009,"bf9161","metal") end
        m:box({s*.461,.053,-.13},{.119,.106,.48},coal,"metal")
    end
    m:box({.57,1.054,-.114},{.245,2.053,.642},red,"metal")
    m:box({.568,1.165,.212},{.203,.917,.021},coal,"metal")
    m:hang("money",.161,.095,{.57,1.518,.224},false,-1)
    for j=0,3 do
        for i=-1,1 do
            m:box({.57+i*.054,1.344-j*.057,.233},{.049,.042,.026},i==1 and j==2 and "85d8a3" or chrome,"metal")
        end
    end
    m:box({.57,1.02,.237},{.131,.014,.024},brass,"metal")
    m:box({.57,.886,.234},{.055,.125,.025},"626665","metal")
    m:box({.57,.889,.249},{.012,.096,.013},coal,"metal")
    m:box({.06,1.919,-.11},{1.213,.339,.622},red,"metal")
    m:box({.062,2.104,-.12},{1.264,.055,.656},light,"metal")
    m:box({.064,1.919,.212},{1.17,.244,.023},claret,"metal")
    m:hang("fresh",1.138,.185,{.063,1.919,.23},false,-1)
    m:box({0,1.71,-.063},{.928,.055,.488},brass,"metal")
    m:box({0,1.662,-.08},{.583,.043,.465},blue,"metal")
    m:box({0,1.64,.051},{.526,.01,.073},"fff6bb","grain",1,-1)
    m:hang("lane",.134,.079,{0,1.683,.183},false,-1)
    m:tube({{0,1.393,-.351},{0,1.393,-.312}},.114,blue,"metal",20)
    m:box({0,1.264,-.18},{.55,.038,.359},blue,"metal")
    m:box({0,1.263,.003},{.553,.026,.012},chrome,"metal")
    m:box({0,.557,-.079},{.949,.074,.757},blue,"metal")
    m:box({0,.575,.304},{.955,.051,.023},brass,"metal")
    m:box({.058,.312,-.118},{1.217,.483,.653},red,"metal")
    m:box({.056,.346,.205},{.814,.234,.039},claret,"metal")
    m:box({.056,.338,.226},{.714,.184,.029},coal,"metal")
    m:hang("slot",.38,.08,{.061,.358,.242},false,-1)
    for j=1,4 do m:box({.057,.088+j*.025,.212},{.69,.011,.015},claret,"metal") end
end
return v
