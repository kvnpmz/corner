local d=require("house.drawing")
local s=require("signals")
local cab={}
local enamel,ink,rim,gold="215363","172634","6d8c8c","f0b65f"
function cab.build(m)
    m:box({0,1.1,-.59},{3,2.3,.14},enamel,"metal",1.5)
    m:box({0,2.09,0},{3,.1,1.8},ink,"metal")
    for i=0,5 do m:box({0,.798+i*.246,-.513},{2.7,.013,.02},"376875","metal") end
    for _,side in ipairs{-1,1} do
        m:box({side*.446,1.622,-.483},{.303,.802,.092},ink,"metal")
        m:box({side*.446,1.653,-.434},{.263,.661,.012},"d49562","grain",2.8,-1)
        m:box({side*.445,1.707,-.422},{.264,.028,.028},ink,"metal")
        m:tube({{side*.285,1.24,-.396},{side*.285,1.906,-.396},{side*.256,1.94,-.398},{side*.188,1.978,-.446}},.023,"95633d","metal",9)
        m:box({side*.216,1.462,-.44},{.112,.19,.05},"162737","metal")
        for j=1,3 do
            m:ball({side*.216,1.36+j*.05,-.392},.014,j==1 and "ff4f2a" or "ffd687","grain",10,.6,-1)
        end
        m:box({side*.84,1.48,.445},{.032,2.6,.1},ink,"metal")
        m:box({side*.838,1.48,.488},{.033,2.6,.015},rim,"metal")
        for i=1,16 do m:ball({side*.839,1+i*.058,.503},.006,"cbc7a0","metal",7) end
    end
    m:box({1.33,1.55,.304},{.07,2.65,2.31},enamel,"metal")
    m:box({1.28,1.56,.355},{.052,.847,.83},ink,"metal")
    m:box({1.249,1.56,.355},{.03,.735,.732},"ebba79","metal",1.1,-1)
    m:box({0,1.968,.478},{.69,.076,.121},enamel,"metal",1.5)
    m:box({0,1.934,.532},{.698,.015,.032},gold,"metal",1.5)
    m:box({0,1.03,.476},{.722,.182,.31},enamel,"metal",2.6)
    m:box({0,1.093,.612},{.744,.059,.054},rim,"metal",2.6)
    m:box({-.146,1.127,.39},{.118,.027,.168},ink,"metal")
    for j=1,8 do m:box({-.093,1.143,.318+j*.016},{.022,.005,.005},gold,"metal") end
    for i=0,1 do
        local x=.016+i*.17
        m:tube({{x,1.158,.498},{x,1.158,.56}},.077,ink,"metal",24)
        m:tube({{x,1.158,.56},{x,1.158,.58}},.07,"b48b56","metal",24)
        m:tube({{x,1.158,.58},{x,1.158,.587}},.059,"fff0b4","grain",26,.4,-1)
        for j=-6,6 do
            m:at({x,1.158,.588},rz(j*19),function()
                m:box({0,.05,0},{.003,.012,.003},ink,"metal")
            end)
        end
        m:ball({x,1.158,.592},.011,ink,"metal")
    end
end
function cab.throttle(m,f)
    local q=s.lever(f)
    m:tube({{-.146,1.074,.384},q},.014,"b9b5a3","metal",10,.58,8)
    m:tube({q-.047*X,q+.062*X},.029,"a53621","grain",16)
    m:tube({q+.049*X,q+.058*X},.03,"ffbb56","metal",16)
    m:ball(q+.064*X,{.01,.027,.027},"661f1a","grain",16)
    for i=0,1 do
        local angle=(i==1 and 57 or -64)+1.7*sin(f*.32)+75*ease(f,947,960)
        m:at({.016+i*.17,1.158,.591},rz(angle),function() m:box({0,.023,0},{.004,.049,.003},"b62014","metal") end)
    end
end
--- The cap, goggles, sideburns and waxed moustache travel on the engineer's head.
local function uniform(m,f,brow)
    m:lathe(O,{{.037,.119,.142,0,-.002},{.068,.123,.147},{.103,.129,.156},{.15,.138,.154},{.16,.112,.137},{.17,0}},enamel,"cloth",22,.48,0,{3,1})
    m:lathe(O,{{.035,.123,.143},{.073,.128,.149}},ink,"grain",24)
    m:lathe(O,{{.039,.1235,.144},{.045,.125,.145},{.047,.125,.145}},gold,"grain",24)
    m:ball({0,.036,.109},{.127,.011,.085},ink,"grain",24)
    m:ball({0,.085,.155},{.034,.032,.006},gold,"metal",20)
    m:ball({0,.086,.16},{.024,.022,.002},ink,"grain",20)
    m:hang("patch",.036,.024,{0,.086,.163},false,-1)
    for _,j in ipairs{-1,1} do
        m:ball({j*.058,.083,.137},{.037,.006,.006},gold,"metal")
        m:ball({j*.055,.072,.14},{.029,.004,.005},gold,"metal")
        m:ball({j*.096,.009,.044},{.012,.049,.031},"8f7760","grain",14)
        m:ball({j*.11,-.002,.003},{.029,.054,.041},ink,"metal",16)
        m:ball({j*.133,0,.003},{.012,.045,.032},"af7138","metal",14)
        for i=0,4 do
            local u=i*.002
            m:tube({{j*.003,-.046+u,.126},{j*.022,-.051+u,.13},{j*.047,-.061+u,.115},{j*.071,-.06+u,.096},{j*.077,-.05+u,.091}},{.006,.009,.011,.006,.0015},i%2==0 and "b99b73" or "dbc391","grain",8)
        end
        local pts={}
        for k=0,22 do
            local t=k*2*pi/22
            pts[#pts+1]={j*.038+.036*cos(t),-.006+.029*sin(t),.128-.008*j*cos(t)}
        end
        m:tube(pts,.0023,"d49540","metal",7)
        m:tube({{j*.073,-.002,.121},{j*.106,0,.032}},.0024,"da9d4d","metal")
    end
    m:tube({{-.004,0,.131},{0,.006,.133},{.004,0,.131}},.0024,gold,"metal")
    local fall=ease(f,622,654)
    local t=ease(f,562,628)
    local q=vec(-.061-.011*fall,.029-.111*fall,.147-.018*fall)
    if f>556 and f<675 then
        m:ball(q,{.009*t,.011*t+.004*sin(pi*fall),.008*t},"85c2d7","grain",12,.69,-1)
        m:ball(q+vec(-.002,.003,.004)*t,.0026*t,"fff9cf","grain",8,.45,-1)
        local h=vec(-.086,.029-.048*ease(f,636,663),.160)
        m:ball(h,{.005*t,.009*t,.005*t},"c8e7d8","grain",12,.65,8)
    end
end
function cab.details(k,m,p)
    if k=="E" then
        m:at(p.H,p.R.head,function() uniform(m,p.frame or p.time or 0,p.brow) end)
    end
    for _,side in ipairs{"L","R"} do
        local w=p.P["wrist."..side]
        local h=norm(p.P["finger3-1."..side]-w)
        local a=norm(w-p.P["lowerarm01."..side])
        local c=k=="G" and "804730" or "b9734e"
        m:tube({w-.031*a,w,w+.02*h,w+.045*h},{.029,.031,.029,.024},c,"grain",12,.7,8)
    end
end
return cab
