--- Keith from payroll. Short sleeves, a brown tie, big glasses and a haircut he has never thought about.
local d = require("house.drawing")
local g = require("house.guest")
local keith = {paint=g.paint}
local sides = {-1,1}
local tau = 2*pi
local FLESH,SHIRT,SEAM,TIE,WOOL,FRAME = "c98a63","cfdcd6","aebdb8","6d3f22","57534f","3b2a22"
local SKIN,CLOTH,GLASS = 5,2,70

function keith.cast(id,maps)
    return {id=id,fit={adapter="formal",seed=6301,tie=false,ring=false,hand=FLESH}}
end

function keith.pose(row,f)
    return g.pose(row,f)
end

--- A neat side parting, wide enough to cover the hair the figure was born with.
local function haircut(m,shade)
    local function c(k) return col(shade)*k end
    m:part("cut"..shade,function(m)
        m:ball({0,.014,-.073},{.0995,.092,.064},c(.80),"grain",20,.35)
        m:ball({0,.101,.050},{.098,.050,.068},c(.92),"grain",18,.4)
        m:lathe({0,0,0},{{.027,.0985,.084,0,-.016},{.062,.1130,.107,0,-.015},{.098,.1125,.126,0,-.016},{.124,.0950,.112,0,-.016},{.145,.0640,.080,0,-.015},{.156,0,0,0,-.012}},c(.90),"grain",22,.35)
        for i=0,10 do
            local z = .098-.0195*i
            local wide = .100*math.sqrt(math.max(.1,1-((z+.012)/.135)^2))
            local top = .062+.088*math.sqrt(math.max(.02,1-((z+.012)/.140)^2))
            local k = ({.88,1.06,.96,1.14,.90,1.04})[i%6+1]
            m:tube({{-.050,top-.004,z},{-.018,top+.007,z-.002},{.022,top+.006,z-.006},{.062,top-.014,z-.010},{wide+.006,top-.046,z-.014}},{.007,.0125,.0135,.0125,.006},c(k),"grain",7,.4)
            m:tube({{-.054,top-.004,z},{-.076,top-.016,z-.004},{-wide-.004,top-.046,z-.010}},{.006,.0115,.006},c(k*.94),"grain",7,.4)
        end
        m:tube({{-.0520,.112,.092},{-.0525,.143,.030},{-.0520,.148,-.030},{-.0500,.126,-.090}},.0022,FLESH,"grain",5,.4)
        for _,s in ipairs(sides) do
            for j=0,4 do
                local y = .056-.014*j
                m:tube({{s*.0905,y+.010,.050-.006*j},{s*(.1010-.0010*j),y+.004,.012},{s*(.1005-.0012*j),y-.006,-.044},{s*(.078-.003*j),y-.016,-.104+.004*j},{s*.030,y-.020,-.132+.006*j}},{.006,.0110,.0120,.0120,.0090},c(({.86,1.0,.92,.82,.90})[j+1]),"grain",7,.35)
            end
            m:tube({{s*.0915,.040,.046},{s*.0920,.012,.038},{s*.0890,-.014,.034}},{.007,.0075,.003},c(.84),"grain",7,.4)
        end
    end)
end

--- Keith's own hair, combed over from a low side parting. The paint turns it mousy.
local function combed(m)
    m:part("combed",function(m)
        for i=0,10 do
            local z = .108-.0200*i
            local h = .056+.093*math.sqrt(math.max(.05,1-((z+.006)/.138)^2))
            local k = ({1.05,1.30,.95,1.18,1.36,1.02})[i%6+1]
            m:tube({{-.052,h-.012,z+.004},{-.030,h+.004,z+.002},{.004,h+.010,z-.002},{.040,h+.002,z-.007},{.072,h-.021,z-.012},{.095,h-.054,z-.016},{.100,h-.078,z-.018}},{.006,.0125,.0145,.0145,.0130,.0095,.003},{k,k*1.04,k*1.10},"locks",8,.55,3,{1,1})
            m:tube({{-.054,h-.010,z+.004},{-.074,h-.022,z},{-.092,h-.048,z-.006},{-.097,h-.074,z-.010}},{.005,.0115,.0100,.003},{k*.92,k*.96,k},"locks",8,.55,3,{1,1})
        end
    end)
end

local function brows(m,shade,rise)
    for _,s in ipairs(sides) do
        m:tube({{s*.011,.0150+rise,.1130},{s*.026,.0205+rise,.1110},{s*.043,.0205+rise,.1040},{s*.058,.0140+rise,.0935}},{.0026,.0046,.0044,.0018},shade,"grain",7,.4)
    end
end

--- Big square frames from another decade. The eyes stay in plain view.
local function glasses(m,dark)
    m:part(dark and "shades" or "glasses",function(m)
        for _,s in ipairs(sides) do
            local ring,pane = {},{}
            for i=0,24 do
                local a = tau*i/24
                local c,q = cos(a),sin(a)
                local x = s*.0345+.0285*(c<0 and -1 or 1)*math.abs(c)^.52
                local y = -.0085+.0240*(q<0 and -1 or 1)*math.abs(q)^.52
                ring[i+1] = {x,y,.1255-.30*math.max(0,s*x-.020)}
                pane[i+1] = vec(x,y,.1235-.30*math.max(0,s*x-.020))
            end
            m:tube(ring,.0026,dark and "17151a" or FRAME,"grain",8,.6,GLASS)
            m:tube({{s*.0630,.004,.112},{s*.0850,.002,.060},{s*.0930,-.004,-.004}},.0024,dark and "17151a" or FRAME,"grain",7,.6,GLASS)
            if dark then
                local o = vec(s*.0345,-.0085,.1215)
                for i=1,24 do m:quad({o,pane[i],pane[i+1],o},"14141b","grain",{.1,.1},nil,GLASS) end
            end
        end
        m:tube({{-.0075,-.002,.1262},{0,.001,.1285},{.0075,-.002,.1262}},.0026,dark and "17151a" or FRAME,"grain",7,.6,GLASS)
    end)
end

local function moustache(m,shade,full)
    for _,s in ipairs(sides) do
        for i=0,2 do
            local k = ({1.0,.86,1.10})[i+1]
            m:tube({{s*.002,-.0495-.0030*i,.1185},{s*.013,-.0505-.0034*i,.1180},{s*.026,-.0550-.0034*i,.1120},{s*(full and .042 or .034),-.0615-.0035*i,.1010}},{.0040,.0055,.0045,.0014},col(shade)*k,"grain",7,.4)
        end
    end
end

local function beard(m,shade)
    for _,s in ipairs(sides) do
        m:tube({{s*.088,-.020,.030},{s*.084,-.060,.040},{s*.066,-.098,.060},{s*.034,-.122,.082},{0,-.128,.090}},{.010,.017,.020,.021,.021},shade,"grain",9,.4)
        m:tube({{s*.070,-.078,.066},{s*.046,-.100,.086},{0,-.108,.098}},{.010,.014,.015},shade,"grain",9,.4)
    end
end

function keith.build(m,actor,p)
    g.build(m,actor,p)
    local v = p.guise
    m:at(p.H,p.R.head,function()
        brows(m,v and v.brow or "6b543f",.007*(p.brow or 0))
        if v then haircut(m,v.hair) end
        if not v then
            combed(m)
            glasses(m)
            moustache(m,"8a6e52")
        else
            if v.glasses then glasses(m,true) end
            if v.tache then moustache(m,v.hair,true) end
            if v.beard then beard(m,v.hair) moustache(m,v.hair,true) end
        end
    end)
end

--- The outline of the shirt in the chest's own axes, as height, half width, half depth and how far forward.
local rows = {{-.420,.178,.150,.020},{-.330,.186,.158,.026},{-.230,.184,.152,.030},{-.140,.186,.142,.030},{-.060,.182,.126,.024},{-.005,.166,.108,.016},{.032,.124,.090,.010},{.054,.080,.074,.008}}

local function on(p,x,y,lift)
    local a,c = rows[1],rows[2]
    for i=2,#rows do a,c = rows[i-1],rows[i] if y<=c[1] then break end end
    local u = clip((y-a[1])/(c[1]-a[1]),0,1)
    local w,h,z = mix(a[2],c[2],u),mix(a[3],c[3],u),mix(a[4],c[4],u)
    return p.S+p.C*vec(x,y,z+h*math.sqrt(math.max(.05,1-(x/w)^2))+(lift or .003))
end

local function strip(m,p,x,w0,w1,y0,y1,n,c,lift,tex)
    for j=0,n-1 do
        local a,b = j/n,(j+1)/n
        local ya,yb = mix(y0,y1,a),mix(y0,y1,b)
        local wa,wb = mix(w0,w1,a),mix(w0,w1,b)
        m:quad({on(p,x-wb,yb,lift),on(p,x,yb,lift+.002),on(p,x,ya,lift+.002),on(p,x-wa,ya,lift)},c,tex or "cloth",{.4,.4},nil,CLOTH)
        m:quad({on(p,x,yb,lift+.002),on(p,x+wb,yb,lift),on(p,x+wa,ya,lift),on(p,x,ya,lift+.002)},c,tex or "cloth",{.4,.4},nil,CLOTH)
    end
end

local function shirt(m,p)
    local S,C,P,F = p.S,p.C,p.P,p.R.root
    local hip = P.root+F*vec(0,.02,.014)
    local list = {{hip+F*vec(0,-.055,0),F,.176,.146},{hip+F*vec(0,.010,.002),slerp(F,C,.3),.180,.150}}
    for _,r in ipairs(rows) do
        local o = S+C*vec(0,r[1],r[4])
        if r[1]>-.40 then list[#list+1] = {o,C,r[2],r[3]} end
    end
    m:hoops(list,SHIRT,"cloth",30,.6,CLOTH,{4,4})
    strip(m,p,0,.0135,.0135,.030,-.330,10,SEAM,.0015)
    m:at(S,C,function()
        m:tube({{-.066,.060,-.014},{-.048,.074,-.050},{0,.080,-.066},{.048,.074,-.050},{.066,.060,-.014},{.052,.052,.040},{.014,.040,.082}},{.013,.014,.014,.014,.013,.012,.008},SHIRT,"cloth",9,.6,CLOTH)
        m:tube({{.066,.060,-.014},{.052,.052,.040},{.014,.040,.082}},{.013,.012,.008},SHIRT,"cloth",9,.6,CLOTH)
        m:tube({{-.066,.060,-.014},{-.052,.052,.040},{-.014,.040,.082}},{.013,.012,.008},SHIRT,"cloth",9,.6,CLOTH)
    end)
    for _,s in ipairs(sides) do
        local a,b,c,e = on(p,s*.012,.034,.012),on(p,s*.066,.024,.012),on(p,s*.058,-.040,.012),on(p,s*.016,.010,.014)
        m:quad(s==1 and {e,c,b,a} or {a,b,c,e},"dfe9e4","cloth",{.4,.4},nil,CLOTH)
    end
    m:ball(on(p,0,.014,.010),{.017,.016,.012},TIE,"cloth",10,.6,CLOTH)
    strip(m,p,0,.0115,.030,.004,-.290,9,TIE,.010)
    strip(m,p,0,.030,.001,-.290,-.326,2,TIE,.010)
    for j=0,3 do
        local y,w = -.050-.066*j,mix(.016,.028,(.05+.066*j)/.29)
        m:quad({on(p,-w,y-.020,.0135),on(p,w,y,.0135),on(p,w,y+.010,.0135),on(p,-w,y-.010,.0135)},"a8763f","cloth",{.4,.4},nil,CLOTH)
    end
    strip(m,p,.098,.036,.036,-.086,-.166,3,SEAM,.004)
    strip(m,p,.098,.029,.029,-.076,-.108,1,"f6f2e6",.007)
    for i=0,2 do
        local x = .080+.017*i
        m:tube({on(p,x,-.100,.008),on(p,x,-.058+.006*(i%2),.009)},.0042,({"2a57a6","b5262b","1b1b20"})[i+1],"grain",7,.4,CLOTH)
    end
end

--- Short sleeves, then bare arms down to the hands.
local function arms(m,p)
    local C,P = p.C,p.P
    for side,s in pairs{L=1,R=-1} do
        local sh,el,w = P["upperarm01."..side],P["lowerarm01."..side],P["wrist."..side]
        m:tube({sh-C*vec(.085*s,-.004,0),sh-C*vec(.045*s,-.012,0),sh-C*vec(.008*s,-.004,0),mix(sh,el,.16),mix(sh,el,.40),mix(sh,el,.66),mix(sh,el,.70)},{.046,.064,.071,.070,.068,.070,.069},SHIRT,"cloth",18,.7,CLOTH,{3,3})
        m:tube({mix(sh,el,.655),mix(sh,el,.705)},.0715,SEAM,"cloth",18,.5,CLOTH)
        local arm,hand = norm(w-el),norm(P["finger3-1."..side]-w)
        m:tube({mix(sh,el,.60),mix(sh,el,.86),el,mix(el,w,.22),mix(el,w,.52),mix(el,w,.82),w-arm*.010,w+arm*.010+hand*.014,w+hand*.040},{.044,.043,.041,.042,.037,.030,.0275,.026,.018},FLESH,"grain",14,.75,SKIN,{.32,.45})
    end
    local el,w = P["lowerarm01.L"],P["wrist.L"]
    m:tube({mix(el,w,.86),mix(el,w,.925)},.0315,"2b2522","cloth",14,.5,CLOTH)
end

local function trousers(m,p)
    local P,F = p.P,p.R.root
    local hip = P.root+F*vec(0,.02,.014)
    m:hoops({{hip+F*vec(0,-.150,0),F,.150,.120},{hip+F*vec(0,-.090,0),F,.180,.150},{hip+F*vec(0,-.035,.001),F,.182,.153}},WOOL,"twill",26,.6,CLOTH,{4,3})
    m:hoops({{hip+F*vec(0,-.052,.001),F,.184,.155},{hip+F*vec(0,-.020,.001),F,.184,.155}},"3a261a","cloth",26,.5,CLOTH)
    m:at(hip+F*vec(0,-.036,.158),F,function() m:box({0,0,0},{.050,.034,.010},"cfa84e","metal",2,62) end)
    for _,side in ipairs{"L","R"} do
        local thigh,knee,ankle = P["upperleg01."..side],P["lowerleg01."..side],P["foot."..side]
        m:tube({mix(thigh,knee,-.06),mix(thigh,knee,.25),mix(thigh,knee,.70),knee,mix(knee,ankle,.35),mix(knee,ankle,.80),mix(knee,ankle,1.02)},{.096,.096,.080,.074,.070,.066,.068},WOOL,"twill",16,.7,CLOTH,{3,5})
        m:at(ankle,p.R["foot."..side],function()
            m:lathe({0,-.092,.052},{{0,.050,.132},{.022,.052,.134},{.024,.047,.126}},"281c16","elm",20,.6,CLOTH,nil,nil,nil,nil,.80)
            m:lathe({0,-.092,.052},{{.024,.047,.126},{.058,.043,.104,0,-.012},{.092,.042,.064,0,-.036},{.104,.034,.049,0,-.036}},"4a2c1c","elm",20,.6,CLOTH,nil,nil,nil,nil,.80)
        end)
    end
end

function keith.dress(m,actor,p)
    m:at(p.S,p.C,function() m:band(actor.id) end)
    shirt(m,p)
    arms(m,p)
    if not p.guise then trousers(m,p) end
end

return keith
