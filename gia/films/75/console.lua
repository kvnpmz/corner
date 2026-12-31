local d=require("house.drawing")
local h=require("inserts")
local kit=require("headset")
local panel={}
local brass,trim,ebony,face,gold="ae753d","65a499","121b2b","295054","ffcb72"
local jacks={{"G",-.064,"49bdc9","79fff1",1394},{"M",.064,"e5892d","ffbd42",929}}
function panel.maps(p)
    local function label(words,ink)
        local q=d.page(448,148,ebony)
        q:fit(words,{20,9,428,139},ink)
        return q:grain(3)
    end
    p.white=label("GUS","a1ffed")
    p.black=label("MARV",gold)
    local q=d.page(704,131,"e8c78e")
    q:fit("MIND READER",{14,8,690,123},"122431")
    p.reader=q:grain(4)
end
function panel.build(m)
    m:box({0,0,-.107},{1.8,2,.12},"63372d","elm")
    m:box({0,0,-.027},{.278,.547,.05},ebony,"metal")
    m:box({0,0,-.016},{.266,.536,.037},face,"metal",2)
    for i=-1,1,2 do
        m:box({.123*i,0,.006},{.006,.53,.006},brass,"metal")
        for _,y in ipairs{-.202,.188} do h.screw(m,i*.111,y,.004) end
    end
    m:hang("reader",.201,.037,{0,.172,.007},false,-1)
    m:box({0,.104,.004},{.222,.079,.012},"976b3f","metal")
    m:box({0,.104,.011},{.212,.071,.006},"ebd89f","plaster")
    for j=-8,8 do
        local r=rz(j*6)
        local v=vec(0,.018,.015)+r*vec(0,.107,0)
        m:box(v,{.002,j%2==0 and .013 or .007,.001},j< -4 and "c6321b" or ebony,"flat",1,0,nil,r)
    end
    m:box({0,.003,.009},{.245,.12,.008},ebony,"grain")
    for j,item in ipairs(jacks) do
        local k,x,c=table.unpack(item)
        m:box({x,.035,.015},{.105,.04,.008},c,"metal")
        m:hang(k=="G" and "white" or "black",.1,.034,{x,.035,.021},false,-1)
        m:ball({x,-.021,.015},{.032,.032,.009},brass,"metal",20)
        h.arc(m,vec(x,-.021,.021),.027,0,360,.003,"eac079")
        m:ball({x,-.021,.022},{.016,.016,.002},ebony,"flat",18)
    end
    m:box({0,.043,.026},{.022,.05,.025},ebony,"grain")
    m:box({0,-.114,.003},{.208,.055,.014},"152731","grain")
    for i=-9,9 do m:box({.0102*i,-.114,.01},{.003,.052,.006},brass,"metal") end
end
function panel.move(m,f)
    local sweep=keys(f,{{0,42},{207,42},{224,-11},{240,9},{890,-26},{928,-34},{933,-22},{952,-28},{1004,-35},{1024,-46},{1394,-46},{1405,45}})
    local angle=sweep+sin(f*1.259)*(sweep< -35 and 2.71 or 1.41)
    local v=rz(angle)*vec(0,.115,0)
    m:tube({{0,.02,.019},v+vec(0,.02,.019)},.0022,"d02e23","metal",6)
    m:box({0,.018,.022},{.034,.089,.027},ebony)
    for j,item in ipairs(jacks) do
        local k,x,c,led,at=table.unpack(item)
        local on=kit.on(k,f)
        m:ball({x,-.073,.006},{.012,.012,.009},on and led or ebony,"grain",10,.5,on and -1 or 0)
        if f<at+19 then
            local u=ease(f,at-4,at+3)
            local v=ease(f,at,at+14)
            local s=k=="M" and 1 or -1
            local where=vec(x+v*.138,-.021-v*.245,.026+.067*u+.02*v)
            local r=ry(-v*39)*rx(-v*49)
            m:at(where,r,function()
                m:tube({{0,0,-.034},{0,0,.004}},.007,"e5b363","metal",12)
                m:tube({O,{0,0,.046}},.019,c,"rib",14)
                for i=0,2 do m:tube({{0,0,i*.017},{0,0,.005+i*.017}},.021,i==0 and brass or "302e33","metal",14) end
                m:ball({0,0,.048},{.015,.015,.012},c,"grain",12)
            end)
            local origin=where+r*vec(0,0,.048)
            -- Right-angle strain relief keeps the flex below the palm on the pull.
            m:tube({origin,origin+vec(0,-.012,.004),origin+vec(.001,-.036,.006),origin+vec(.002,-.068,.012),
                origin+vec(.003,-.095,.026),{x+s*.046,-.32-v*.18,.141}},.007,c,"rib",9)
            if f>=at-26 then
                local retreat=1-ease(f,at-26,at-8)
                local target=where+r*vec(0,0,.024)+retreat*vec(.184,-.03,.029)
                h.contact(m,k=="M" and "D" or "M",k=="M" and "R" or "L",target,{-.936,.12,-.23},{0,-.3,-1},"hold","fingers",{1,-.37,.19})
            end
        end
    end
end
return panel
