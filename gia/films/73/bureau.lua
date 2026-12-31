local d=require("house.drawing")
local bird=require("mallard")
local b={perch=vec(-.034,1.15,.66)}
local brass,wood,lacquer="dba15a","763a24","a95429"
--- The hand in each insert uses the same fitted fingers as the person at the cabinet.
local function fingers(m,point,forward,palm,sleeve,clasp)
    local p=d.perform({x=0,y=.96,z=0,seat=0})
    local grip=d.touching("R",O,{0,-1,0},forward,palm,clasp and "cup" or "point",clasp and "palm" or "index")
    local wrist=vec(point)+grip.wrist
    grip.wrist=vec(-.2,1.22,.27)
    d.repose(p,{R=grip})
    m:at(wrist-p.P["wrist.R"],function() m:hands(clasp and "M" or "R",p,"R") end)
    local n=norm(vec(sleeve))
    m:tube({wrist-.012*n,wrist+.048*n,wrist+.15*n,wrist+.5*n},{.031,.037,.044,.06},clasp and "171623" or "188987","cloth",11)
    m:tube({wrist+.017*n,wrist+.031*n},.038,clasp and "262333" or brass,"metal",10)
end
function b.chest(m)
    m:box({0,.545,.66},{1.11,1.09,.5},wood,"elm")
    for _,y in ipairs{1.048,1.075,1.099} do
        m:box({0,y,.66},{1.17+y-1,.026,.58},y==1.075 and brass or wood,"elm")
    end
    m:box({0,1.113,.66},{1.25,.01,.59},lacquer,"elm")
    m:lathe({-.034,1.118,.66},{{0,.211},{.006,.219},{.011,.199},{.012,0}},"3d1f1b","elm",28)
end
function b.spin(f)
    return 20+166*ease(f,272,302)-4*ease(f,301,307)
end
function b.rotate(m,f)
    local a=b.spin(f)
    m:at(b.perch,ry(a),function()
        m:lathe(O,{{-.02,.204},{-.014,.219},{-.01,.219},{0,.212},{0,0}},wood,"elm",32)
        m:lathe(O,{{-.014,.22},{-.008,.22}},brass,"metal",32)
        for i=1,16 do
            local x=i*pi/8
            m:ball({.193*cos(x),.001,.193*sin(x)},{.006,.002,.006},brass,"metal",6)
        end
    end)
    bird.draw(m,b.perch,a)
    if f>=266 and f<300 then
        local t=ease(f,268,273)-ease(f,280,291)
        local v=math.min(a-17,62)
        local q=b.perch+ry(v)*vec(-.171,0,.109)+vec(-.252,.042,.049)*(1-t)
        fingers(m,q,{.58,-.79,-.19},{-.6,-.57,.22},{-.95,.44,.1})
    end
end
--- The glass frame encloses Marv's live performance on the far side of the plane.
function b.glass(m)
    local center=vec(.219,1.62,.53)
    local rot=ry(-19)
    m:at(center,rot,function()
        m:box({0,-.324,.033},{.067,.25,.051},"753e2a","elm")
        local function rim(i,k)
            local t=2*pi*i/44
            return vec(.151*k*cos(t),.204*k*sin(t),-.011)
        end
        for i=0,43 do
            m:quad({rim(i,1),rim(i,5),rim(i+1,5),rim(i+1,1)},"7a3622","elm")
        end
        for s=-1,1,2 do
            m:box({s*.205,0,0},{.012,.544,.024},brass,"metal")
            m:box({0,s*.264,0},{.415,.014,.021},brass,"metal")
        end
        for j=0,2 do
            local pts={}
            for i=0,44 do
                local theta=2*pi*i/44
                pts[#pts+1]={(.151+j*.013)*cos(theta),(.204+j*.013)*sin(theta),0}
            end
            m:tube(pts,.009,j==1 and wood or brass,"elm",8)
        end
        for i=-1,1 do m:ball({i*.026,.224-.008*math.abs(i),0},{.014,.024,.015},brass,"metal",8) end
        for s=-1,1,2 do
            m:box({s*.189,-.025,0},{.016,.154,.018},wood,"elm")
            m:ball({s*.176,-.01,0},.019,brass,"metal")
        end
    end)
    bird.draw(m,{-.087,1.225,.899},47)
end
function b.slide(f)
    return .405*(1-ease(f,471,493)+ease(f,1324,1343))+.007*pulse(f,495,1.5)
end
local function plate(m)
    m:box({0,0,0},{.079,.12,.011},"371e1a","elm")
    m:box({0,0,.006},{.073,.114,.008},brass,"metal")
    for _,y in ipairs{-.068,.068} do
        m:ball({0,y*.78,.004},{.036,.035,.008},brass,"metal",12)
        m:ball({0,y,.011},{.005,.005,.002},"6c4126","metal",8)
        m:box({0,y,.013},{.007,.001,.001},"2c1e25","elm")
    end
    m:ball({0,.015,.011},{.026,.026,.004},"24141d","elm",16)
    m:box({0,-.013,.014},{.017,.046,.002},"180e17","elm")
    m:box({0,-.037,.014},{.024,.009,.002},"180e17","elm")
end
local function shine(m)
    m:ball({0,.015,.013},{.023,.023,.005},"11433a","elm",16)
    m:ball({0,.015,.017},{.016,.016,.004},"e59c36","grain",16)
    m:ball({.001,.015,.02},{.012,.012,.004},"140e18","metal",12)
    m:ball({-.004,.02,.024},{.0038,.0038,.0015},"fffcde","flat",8,.55,-1)
    m:ball({.006,.012,.024},{.0017,.0017,.001},"efce7e","flat",6)
end
function b.case(m)
    m:box({0,-.703,-.297},{1.113,.63,.579},wood,"elm")
    m:box({0,-1.04,0},{7,.055,7},"613426","elm")
    m:box({0,.83,-.812},{6,3,.086},"294e46","plaster")
    m:box({0,.105,-.3},{1.17,.043,.638},wood,"elm")
    m:box({0,.126,-.31},{1.22,.014,.626},brass,"elm")
    m:box({0,.151,-.31},{1.25,.039,.64},lacquer,"elm")
    m:box({0,-.378,-.321},{1.09,.34,.565},wood,"elm")
    m:box({0,-.065,-.591},{1.11,.56,.045},"351b1b","elm")
    for s=-1,1,2 do m:box({.53*s,0,-.3},{.071,.46,.58},wood,"elm") end
end
function b.drawer(m,f)
    local z=b.slide(f)
    m:at({0,0,z},function()
        m:box({0,-.187,-.255},{.942,.02,.506},"351518","elm")
        m:box({0,-.059,.006},{.964,.289,.024},wood,"elm")
        m:box({0,-.059,.018},{.905,.239,.018},lacquer,"elm")
        for s=-1,1,2 do
            m:box({0,-.059+.114*s,.03},{.89,.009,.009},brass,"elm")
            m:box({s*.441,-.059,.03},{.009,.232,.009},brass,"elm")
            m:box({s*.462,-.062,-.249},{.019,.229,.485},wood,"elm")
            m:ball({s*.254,-.053,.038},{.062,.038,.017},wood,"elm")
            m:ball({s*.254,-.053,.055},{.038,.025,.024},brass,"metal")
        end
        m:at({0,-.036,.031},function() m:part("lockplate",plate)
            if z<.009 then m:part("glint",shine) end
        end)
        if f<500 or f>=1321 then
            local lift=ease(f,1352,1374)
            local a=vec(-.108-.077*lift,-.177+.441*lift,-.16+.054*lift)
            bird.draw(m,a,0)
            if f>=1331 then
                local hover=1-ease(f,1332,1351)
                fingers(m,a+vec(-.061-.206*hover,.148+.24*hover,.075+.036*hover),{.36,-.55,.77},{.03,-.81,-.67},{-.7,.56,-.25},true)
            end
        end
    end)
    if f>=1321 and f<1358 then
        local leave=ease(f,1343,1352)
        fingers(m,{.254+.272*leave,-.057+.12*leave,z+.065+.163*leave},{-.42,-.29,-.87},{-.3,-.82,-.08},{1,.1,.77})
    end
    if f>=459 and f<=500 then
        local leave=ease(f,493,503)
        fingers(m,{.254+.186*leave,-.052+.03*leave,z+.077+.123*leave},{-.54,-.2,-.86},{-.1,-1,.3},{1,.1,.78})
    end
end
return b
