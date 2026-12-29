local dates = {}

--- Dress Svetlana in her red car coat, or Olga in blue with glasses.
function dates.dress(key,m,p)
    local red = key=="C"
    local hair = key.."locks"
    local cloth,edge,lapel = "185ae7","112978","2888ed"
    if red then cloth,edge,lapel = "e72230","93182b","ff3b38" end
    m:at(p.H,p.R.head,function()
        if red then
            m:ball({.014,.105,-.094},{.08,.074,.074},"ffedc7",hair,12,.76,3)
            m:tube({{-.055,.125,-.064},{.013,.146,-.035},{.067,.119,-.058}},.012,edge,"rib",8,.6,8)
        end
        for _,s in ipairs{-1,1} do
            if not red then
                m:ball({s*.054,-.035,-.065},{.061,.151,.087},"edc8d6",hair,11,.74,3)
            end
            for j=0,3 do
                local y = j*.009
                m:tube({{-.028,.111+y,.059},{.028*s,.095+y,.085},{.062*s,.074+y,.079},
                        {.083*s,.049+y,.046},{.085*s,.019+y,-.006},{.068*s,.043+y,-.079}},
                    {.011,.015,.015,.015,.017,.009},j%2==1 and "ffefcc" or "ebc8a4",hair,7,.56,3)
            end
            m:tube({{.031*s,.115,.067},{.061*s,.079,.081},{.078*s,.028,.065},
                    {.074*s,-.022,.068},{.086*s,-.074,.062},{.073*s,-.104,.051}},
                red and {.021,.018,.01,.007,.006,.001} or {.031,.03,.031,.032,.035,.029},
                "ffdda0",hair,8,.64,3)
            m:tube({{s*.087,-.038,.019},{s*.091,-.068,.029}},.003,"f2ac50","metal",6,.5,8)
            m:ball({s*.091,-.072,.03},{.01,.012,.01},"fff5cd","metal",7,.65,8)
        end
        if not red then
            for _,s in ipairs{-1,1} do
                local pts = {}
                for j=0,20 do
                    local t = j*(2*pi/20)
                    pts[j+1] = {s*.041+.035*cos(t),-.01+.026*sin(t),.106-s*.008*cos(t)}
                end
                m:tube(pts,.0035,"341541","elm",6,.6,8)
            end
            m:tube({{-.007,-.011,.113},{0,-.008,.119},{.007,-.011,.113}},.003,"54214c","elm",6,.6,8)
        end
    end)
    local S,C,P,R = p.S,p.C,p.P,p.R
    m:at(S,C,function() m:band(key) end)
    local hip = P.root+R.root*{0,0,.04}
    local mid = mix(hip,S,.52)+C*{0,0,.024}
    local stride = 0
    if p.frame>=1344 and p.frame<=1408 then
        stride = math.min(1,abs(P["lowerleg01.L"].z-P["lowerleg01.R"].z)/.31)
    end
    m:hoops({
        {hip-R.root*{0,.131-.022*stride,-.019*stride},R.root,.23+.02*stride,.167+.044*stride},
        {hip,R.root,.204,.166},{mid,C,.163,.134},
        {S+C*{0,-.127,.046},C,.192,.126},{S+C*{0,-.026,.049},C,.21,.113},
        {S+C*{0,.035,.041},C,.158,.099},{S+C*{0,.049,.036},C,.07,.072}
    },cloth,"cloth",20,.72,8,{2,2})
    m:at(S,C,function()
        m:lathe({0,0,.041},{{.018,.113,.093},{.066,.105,.082},{.109,.118,.103}},edge,"rib",18,.56,8)
        for _,s in ipairs{-1,1} do
            m:quad({{s*.066,.089,.139},{s*.171,.028,.067},{s*.1,-.053,.158},{0,-.193,.183}},lapel,"cloth",nil,nil,8)
            m:quad({{s*.171,.028,.068},{s*.14,-.098,.137},{0,-.193,.181},{s*.105,-.052,.157}},edge,"cloth",nil,nil,8)
            for _,y in ipairs{-.148,-.218} do
                m:ball({s*.047,y,y>-.2 and .172 or .157},{.012,.012,.007},"ffbf60","metal",7,.66,8)
            end
        end
    end)
    for _,s in ipairs{1,-1} do
        local side = s==1 and ".L" or ".R"
        local sh,el,w = P["upperarm01"..side],P["lowerarm01"..side],P["wrist"..side]
        local k,foot = P["lowerleg01"..side],P["foot"..side]
        m:tube({sh-.045*s*C:col(1),sh,mix(sh,el,.25),el,mix(el,w,.5),w},
               {.065,.077,.067,.054,.052,.043},cloth,"cloth",10,.71,8)
        m:tube({mix(el,w,.87),w},.046,edge,"rib",9,.56,8)
        m:tube({P["upperleg01"..side],k,mix(k,foot,.48),foot},{.082,.061,.057,.034},"281d38","cloth",9,.6,8)
        m:at(foot,R["foot"..side],function()
            m:ball({0,-.045,.059},{.054,.047,.128},"271629","elm",9,.53,8)
            m:ball({0,-.01,-.014},{.055,.048,.062},"331626","elm",8,.52,8)
        end)
    end
end

return dates
