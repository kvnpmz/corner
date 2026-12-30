local v={}
function v.beer(m,open)
    m:lathe(O,{{0,.026},{.006,.034},{.018,.035},{.136,.035},{.147,.032},{.168,.019},{.181,.016},{.222,.013},{.224,.015},{.234,.015},{.234,0}},"512216","grain",16,.8)
    m:lathe(O,{{.021,.0352},{.024,.0357},{.115,.0357},{.118,.035}},"e8c688","grain",16,.44)
    for _,y in ipairs{.027,.031,.104,.109,.183,.211} do
        m:lathe(O,{{y,y>.15 and .016 or .036},{y+.003,y>.15 and .016 or .036}},"993a21","grain",16,.42)
    end
    m:hang("lager",.059,.024,{0,.063,.036},false)
    m:ball({0,.089,.035},{.012,.012,.002},"94342a","grain",10)
    m:ball({0,.089,.036},{.007,.007,.002},"fcd666","grain",8)
    if open then
        m:lathe(O,{{.227,.015},{.229,.016},{.232,.016},{.234,.014},{.234,.011}},"b97635","grain",18,.35)
        m:lathe(O,{{.2341,.011},{.2341,0}},"210f16","grain",18)
    else
        m:lathe(O,{{.229,.0165},{.236,.015},{.237,0}},"e6a849","metal",18,.35)
    end
    for i=1,42 do
        local a=i*3.79
        local y=.012+(i*23%140)*.001
        local r=.0012+(i%5)*.00026
        m:ball({.0355*sin(a),y,.0355*cos(a)},{r,r*1.52,r},"fde3b6","grain",5,.68)
    end
    m:tube({{-.012,.148,.029},{-.008,.169,.017},{-.008,.187,.014},{-.007,.219,.012}},{.0027,.002,.0017,.0012},"ce7d40","grain",5)
end
function v.bottle(m,open) m:part("lager",function() v.beer(m,open) end) end
function v.card(m)
    m:box(O,{.211,.116,.002},"f2d6ae","grain")
    m:hang("card",.212,.117,{0,0,.0015},false,-1)
end
function v.pen(m,pen,click)
    local r=pen and .011 or .007
    local n=pen and 14 or 6
    if pen then
        m:lathe(O,{{.003,.0021},{.007,.0043},{.014,.006},{.016,.0097},{.022,r}},"e2b961","metal",14,.47)
        m:tube({{0,.010,0},{0,.012,0}},.0058,"fff0b9","metal",14)
        m:tube({{0,.015,0},{0,.019,0}},.0098,"842020","grain",14)
    else
        m:lathe(O,{{.001,0},{.002,.002},{.021,r},{.024,r},{.024,0}},"eebf80","grain",n,.25)
    end
    m:lathe(O,{{.021,r},{.158,r},{.16,0}},pen and "d91f20" or "fcae15","grain",n,.5)
    m:tube({O,{0,.008,0}},{.0014,.0034},pen and "2f1a17" or "393235","grain")
    if pen then
        for _,y in ipairs{.022,.036,.099,.107,.153} do
            m:tube({{0,y,0},{0,y+.004,0}},r+.0006,"ffcf75","metal",14)
        end
        m:tube({{0,.153,0},{0,.173-.008*(click or 0),0}},.006,"dec582","metal")
        m:box({0,.128,.013},{.006,.052,.003},"ffd084","metal")
    else
        m:tube({{0,.144,0},{0,.159,0}},r+.0008,"aa9479","metal")
        m:tube({{0,.159,0},{0,.171,0}},r,"d86b5b","grain")
    end
end
function v.page(m,entry,clipped)
    m:box({0,0,-.004},{.505,.44,.007},"9d6138","elm")
    m:hang("month",.5,.435,O,false,-1)
    if entry then m:hang("beerday",.065,.013,{0,.085,.0003},false,-1) end
    if clipped then
        m:ball({0,.212,.004},.006,"46322a","metal")
        for i=-10,10 do
            m:tube({{i*.021,.208,.001},{i*.021,.22,.006},{i*.021,.225,0},{i*.021,.22,-.008}},.0016,"bf9755","metal",6)
        end
        m:at({.209,.067,.013},function() v.pen(m,true) end)
    end
end
function v.watch(m,f)
    m:lathe(O,{{-.023,.043,.049},{.023,.043,.049}},"181723","grain",14)
    m:box({0,0,.044},{.099,.062,.024},"251f22","grain")
    m:box({0,0,.056},{.095,.058,.004},"d89d50","metal")
    m:box({0,0,.059},{.09,.053,.004},"132229","grain")
    m:hang("time"..math.max(-2,math.min(3,(f-342)//30)),.086,.043,{0,0,.062},false,-1)
    m:box({.051,.008,.048},{.007,.015,.01},"d29746","metal")
end
return v
