local h={}
local black="161628"
local ink="262337"
local cream="fbd499"
local function head(m,i)
    local c=i==1 and "d63c29" or "f39229"
    m:lathe(O,{{-.221,.03},{-.209,.117,.134},{-.139,.187,.179},{.033,.213,.204},{.131,.181,.185},{.203,0}},ink,"cloth",13)
    m:ball({0,.003,.158},{.184,.091,.068},black,"cloth",12)
    m:ball({0,.002,.17},{.17,.078,.064},i==1 and "c88457" or "985238","grain",12)
    m:ball({0,-.043,.223},{.058,.048,.059},i==1 and "de8458" or "a95b46","grain",8)
    m:lathe(O,{{.08,.211},{.161,.215},{.232,.172},{.253,.113},{.263,.006}},c,"cloth",13)
    m:lathe(O,{{.071,.195},{.082,.227},{.149,.223},{.165,.215}},c,"cloth",14)
    for j=0,20 do
        m:at(O,ry(360*j/21),function()
            m:box({0,.117,.222},{.019,.059,.008},i==1 and "ae2e27" or "ca622a","cloth")
        end)
    end
    m:at({-.037,.24,-.042},rz(18),function() m:ball({0,.015,0},{.095,.083,.093},c,"cloth",7) end)
    m:ball({0,-.141,.183},{.081,.037,.024},black,"cloth",9)
    m:ball({0,-.141,.2},{.05,.012,.01},"a2594d","grain",7)
end
local function jumper(m,i)
    m:lathe(O,{{-.288,.111},{-.241,.202,.176},{.024,.223,.18},{.186,.253,.161},{.238,.183,.126},{.237,0}},black,"cloth",11)
    for j=0,2 do
        local y=-.196+j*.143
        local w=.216+.015*j
        m:lathe(O,{{y,w,.181},{y+.069,w+.008,.185}},cream,"cloth",11)
    end
    m:tube({{0,.189,0},{0,.312,0}},.133,ink,"cloth",9)
    m:tube({{0,-.272,0},{0,-.225,0}},.214,"452839","elm",10)
    m:box({0,-.25,.218},{.103,.075,.022},"bf8739","metal")
end
--- Keep the eyebrows under the hat brim while the pupils track the trumpet or the closing doors.
function h.upper(m,i,f,turn,tilt,stare,surprise)
    m:part("jersey"..i,function() jumper(m,i) end)
    local blink=1-.97*math.max(pulse(f,365+6*i,2.4),pulse(f,860+4*i,2),pulse(f,1422+4*i,2),pulse(f,128+23*i,2))
    m:at({0,.441,0},ry(turn)*rx(tilt)*rz(4*sin(f*.097+i)),function()
        m:part("wool"..i,function() head(m,i) end)
        for _,q in ipairs{-1,1} do
            m:at({q*.079,.017,.222},ry(q*16),function()
                local eye=.044*blink*(1+surprise*.4)
                m:ball(O,{.064,eye,.026},"ffeebe","grain",9)
                if blink>.28 then
                    m:ball({.024*stare,.009*surprise,.023},{.023,math.min(.034,eye),.011},black,"metal",7)
                    m:ball({.024*stare+.009,.017*surprise+.011,.034},.0067,"fff9d2","grain",5,1,-1)
                end
                m:at({0,.048+.038*surprise,.026},rz(q*(14-25*surprise)),function()
                    m:box(O,{.129,.023,.019},black,"cloth")
                end)
            end)
        end
    end)
end
function h.arm(m,a,b,c)
    m:tube({a,b,c},{.09,.076,.057},ink,"cloth",8)
    m:ball(a,.094,ink,"cloth",8)
    m:ball(b,.079,ink,"cloth",8)
    for _,t in ipairs{.16,.66} do m:tube({mix(a,b,t),mix(a,b,t+.205)},.088,cream,"cloth",8) end
    m:ball(c,{.076,.081,.09},black,"cloth",8)
    m:ball(c+vec(-.04,.054,.042),.043,"352a3e","cloth",6)
end
--- The boot drives the body forward on the planted half of each stride.
function h.walker(m,i,f,phase,hurry,shocked,lean,scan,pivot)
    local x=i==1 and .898 or 1.495
    local y=i==1 and .624 or .694
    local at=vec(x+.082*lean,y+.047*math.abs(sin(phase))*hurry-.04*shocked,i==1 and .028 or .005)
    local face=ry(-49+lean*30-82*pivot)*rz(7-8*lean)*rx(9+5*hurry)
    m:at(at,face,function()
        h.upper(m,i,f,12+41*scan-27*pivot,-12-14*shocked,-1+2*scan+1.89*pivot,shocked)
    end)
    for _,k in ipairs{-1,1} do
        local step=phase+(k==1 and pi or 0)
        local foot=vec(x+.19*cos(step)*hurry-.084*k,-.532+.159*math.max(0,sin(step))*hurry,.126*k)
        local hip=at+face*vec(k*.098,-.208,0)
        local knee=mix(hip,foot,.51)-vec(.082+(foot.y+.532)*.87,0,0)
        m:tube({hip,knee,foot},{.104,.087,.064},"314459","cloth",8)
        m:ball(knee,.09,"34445a","cloth",7)
        m:ball(foot+vec(-.044,0,0),{.167,.103,.096},black,"elm",8)
        local a=at+face*vec(.189*k,.137,0)
        local c=vec(.506+(i-1)*.584,.474+(i-1)*.214,.186*k)
        if i==2 and k==1 then c=at+vec(-.245-.043*sin(phase)*hurry,.184+.14*shocked,.306) end
        h.arm(m,a,mix(a,c,.51)+vec(.023,-.096,.085*k),c)
    end
end
return h
