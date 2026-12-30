local guest=require("house.guest")
local hank={pose=guest.pose,paint=guest.paint}
local flesh,shade,uniform,hem="cf916c","a9634c","fa6b23","a83b1e"
function hank.cast(id,maps)
    return {id=id,fit={adapter="formal",hand=flesh,seed=6407,ring=false,tie=false}}
end

--- Sunburned dome, two pinholes and a great old walrus moustache.
local function head(m,p)
    m:lathe({0,0,0},{{-.14,.04,.048,0,.035},{-.12,.083,.093,0,.018},{-.070,.109,.117,0,0},{-.025,.104,.114},{.024,.102,.121,0,-.003},{.080,.094,.105,0,-.008},{.112,.069,.079,0,-.014},{.129,.031,.044,0,-.016},{.132,0,0}},flesh,"grain",18,.58,5)
    local hurt=ease(p.frame or 0,1765,1786)
    for _,s in ipairs{-1,1} do
        m:ball({s*.103,-.015,.001},{.021,.037,.021},flesh,"grain",10,.60,5)
        m:ball({s*.113,-.013,.018},{.009,.021,.006},shade,"grain",8,.5,5)
        m:ball({s*.048,-.034,.088},{.047,.038,.023},"d88963","grain",11,.5,5)
        m:ball({s*.035,-.003,.110},{.014,.010,.007},"6f3c2e","grain",10,.45,5)
        local eyelid=math.max(.08,1-(p.blink or 0))
        m:ball({s*.035,-.004,.116},{.012,.006*eyelid,.004},"fff3cf","grain",10,.5,5)
        m:ball({s*.035,-.004,.120},{.0068,.007*eyelid,.004},"31201d","grain",9,.6,5)
        m:tube({{s*.012,.011+.018*hurt,.121},{s*.034,.019+.004*hurt,.113},{s*.063,.016-.007*hurt,.098},{s*.084,.008,.077}},{.004,.009,.007,.002},"e1c9a9","grain",6,.24,5)
        for j=0,2 do
            m:tube({{s*.052,-.006-j*.004,.107},{s*.066,-.003-j*.007,.097},{s*.076,-j*.008,.084}},.0011,"874735","grain",4,.3,5)
        end
        for j=0,5 do
            local shade=({"cbb99c","fffce0","ede0bf","fff8db","e8d7b9","bfab93"})[j+1]
            m:tube({{0,-.041-.005*j,.126},{s*.029,-.042-.006*j,.124},{s*.057,-.050-.006*j,.112},{s*.077,-.060-.006*j,.097},{s*(.094-.002*j),-.078-.005*j,.074}},{.008,.012,.012,.009,.002},shade,"grain",6,.35,5)
        end
    end
    for i=0,2 do
        m:tube({{-.049,.045+.009*i,.096-.003*i},{-.015,.041+.009*i,.116-.003*i},{.022,.043+.009*i,.113-.003*i},{.047,.046+.009*i,.098-.003*i}},.0015,"9c5f47","grain",5,.3,5)
    end
    m:ball({0,-.017,.116},{.020,.035,.021},flesh,"grain",10,.5,5)
    m:ball({0,-.035,.134},{.029,.019,.021},"d88462","grain",11,.52,5)
    m:tube({{-.022,-.085,.114},{0,-.083,.119},{.022,-.085,.114}},.003,"6c3325","grain",6,.3,5)
end

function hank.build(m,actor,p)
    m:at(p.H,p.R.head,function(m) head(m,p) end)
    m:hands("H",p)
end

function hank.dress(m,actor,p)
    local P,C,S,F=p.P,p.C,p.S,p.R.root
    local a=P.root
    m:tube({p.H-C*vec(0,.060,0),S,S-C*vec(0,.12,0)},.083,flesh,"grain",12,.5,5)
    m:hoops({{a-F*vec(0,.12,0),F,.178,.136},{a+F*vec(0,.025,.024),F,.202,.168},{S+C*vec(0,-.25,.032),C,.214,.171},{S+C*vec(0,-.12,.018),C,.207,.154},{S+C*vec(0,-.025,.014),C,.205,.128},{S+C*vec(0,.034,.012),C,.163,.103},{S+C*vec(0,.068,.012),C,.073,.084}},uniform,"cloth",20,.5,2,{5,4})
    m:at(S,C,function(m)
        for _,s in ipairs{-1,1} do
            m:tube({{s*.083,.064,.01},{s*.080,.046,.080},{s*.043,.001,.140},{0,-.055,.164}},{.020,.022,.017,.008},hem,"cloth",7,.45,2)
        end
        m:tube({{0,-.055,.16},{0,-.142,.178},{0,-.25,.205}},.005,hem,"cloth",6,.4,2)
        m:at({.091,-.094,.153},ry(21),function(m)
            m:box({0,0,0},{.098,.044,.012},"fce8bf","cloth",1,2)
            for i=1,6 do m:box({-.047+.013*i,0,.007},{i%2==1 and .008 or .004,.025,.002},"3e2921","cloth",1,2) end
        end)
    end)
    for _,side in ipairs{"L","R"} do
        local sh,el,w=P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        m:tube({mix(S,sh,.57),sh,mix(sh,el,.4),el,mix(el,w,.35),mix(el,w,.85),mix(el,w,.91)},{.061,.083,.079,.066,.064,.049,.047},uniform,"cloth",13,.5,2,{4,5})
        m:tube({mix(el,w,.85),mix(el,w,.93)},.050,hem,"cloth",12,.5,2)
        m:tube({mix(el,w,.84),w,mix(w,P["finger3-1."..side],.52)},{.036,.030,.022},flesh,"grain",10,.5,5)
        local h,k,b=P["upperleg01."..side],P["lowerleg01."..side],P["foot."..side]
        m:tube({mix(h,k,-.09),mix(h,k,.32),k,mix(k,b,.4),mix(k,b,.95),b},{.096,.099,.081,.079,.077,.073},uniform,"cloth",14,.52,2,{4,5})
        m:at(b,p.R["foot."..side],function(m)
            m:lathe({0,-.092,.048},{{0,0,0},{0,.055,.133},{.022,.055,.133},{.025,.05,.128},{.061,.049,.110,0,-.010},{.098,.044,.065,0,-.038},{.108,0,0}},"3a2929","grain",16,.43,2)
        end)
    end
end
return hank
