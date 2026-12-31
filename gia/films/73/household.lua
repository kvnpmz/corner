local d=require("house.drawing")
local home={}
local gold,wood,trim,night,cream="d5954e","663425","975232","2e242b","ffe2ac"
local function textile()
    local p=d.page(256,256,"32605b")
    for x=0,256,64 do
        p:line({x,0,x,256},"49736a",3)
        p:line({x+3,0,x+3,256},"234b4c",3)
        for y=x%128,256,128 do
            p:polygon({{x,y-29},{x+9,y-12},{x,y+2},{x-9,y-13}},"6c8a70")
            for s=-1,1,2 do
                p:polygon({{x,y+14},{x+s*9,y+1},{x+s*23,y-5},{x+s*16,y+8}},"61806a")
            end
            p:ellipse({x-4,y+21,x+4,y+29},"b29a6e")
        end
    end
    return p:grain(8)
end
local function landscape()
    local p=d.page(512,396,"c08163")
    for i=1,60 do
        local x=i*89%507
        local y=i*111%196
        p:ellipse({x,y,x+12+i%106,y+3+i%8},i%3==1 and "e2a16a" or "cf8e63")
    end
    p:ellipse({296,72,410,186},"f9d58b")
    p:polygon({{0,80},{98,152},{253,133},{410,202},{512,134},{512,396},{0,396}},"835957")
    p:rectangle({0,218,512,396},"567379")
    for i=1,60 do
        local y=220+(i*39)%171
        local x=(i*93)%530
        p:line({x,y,x+25+i%112,y},x>236 and x<388 and "efb36f" or "709594",2+i%5)
    end
    p:polygon({{512,156},{310,258},{512,315}},"463947")
    p:polygon({{0,168},{200,260},{68,272},{341,396},{0,396}},"2a353d")
    for i=1,17 do
        local x=(23*i)%138
        local y=204+x*.44
        p:polygon({{x-17,y},{x,y-75-51*(i%3)},{x+17,y+9}},"2e4544")
    end
    p:polygon({{218,264},{251,197},{251,264}},cream)
    p:polygon({{257,265},{257,225},{281,265}},"ecd197")
    p:polygon({{216,268},{288,268},{278,276},{224,276}},"452a2a")
    return p:grain(9)
end
function home.maps()
    return {brocade=textile(),lakes=landscape(),badge=d.sign("REALTY",420,132,"ffebb3","56261e","b18343"):grain(6)}
end
local function frame(m,x,y,z,w,h,c,t)
    for s=-1,1,2 do
        m:box({x+s*w/2,y,z},{t,h+t,.042},c,"elm")
        m:box({x,y+s*h/2,z},{w,t,.042},c,"elm")
    end
end
local function picture(m,x,y,w)
    local h=w*.775
    frame(m,x,y,.062,w+.12,h+.12,night,.073)
    frame(m,x,y,.079,w+.075,h+.075,gold,.05)
    frame(m,x,y,.076,w+.03,h+.03,"693a20",.035)
    frame(m,x,y,.072,w,h,"f4b95e",.014)
    m:quad({{x-w/2,y-h/2,.072},{x+w/2,y-h/2,.072},{x+w/2,y+h/2,.072},{x-w/2,y+h/2,.072}},"ffffff","lakes")
end
local function wall(m,w)
    m:box({0,1.64,-.057},{w,3.4,.1},"3a5e59","plaster")
    m:quad({{-w/2,.96,0},{w/2,.96,0},{w/2,3.3,0},{-w/2,3.3,0}},"fff9eb","brocade",{w*1.38,3.22})
    m:box({0,.47,.014},{w,.98,.05},wood,"elm")
    for i=-6,6 do
        local x=i*.45
        frame(m,x,.48,.05,.402,.732,trim,.035)
        frame(m,x,.48,.045,.34,.665,"46262a",.024)
    end
    for _,y in ipairs{.07,.894,.965,2.58,2.64,2.73} do
        m:box({0,y,.049},{w,.068,.099},wood,"elm",.86)
        m:box({0,y+.021,.102},{w,.009,.015},gold,"metal")
    end
end
local function sconce(m,x,y)
    m:box({x,y-.08,.056},{.115,.3,.077},"532b26","elm")
    m:tube({{x,y-.142,.062},{x,y-.156,.199},{x,y-.139,.23},{x,y+.019,.23}},.019,gold,"metal",10)
    m:ball({x,y-.068,.23},{.06,.069,.06},gold,"metal",10)
    m:lathe({x,y,.23},{{-.02,.146},{.169,.093},{.182,0}},"ffc972","rib",14,.48,-1)
    for _,p in ipairs{{-.02,.148},{.163,.099}} do m:tube({{x,y+p[1],.23},{x,y+p[1]+.012,.23}},p[2],gold,"elm",14) end
end
local function window(m,x)
    m:at({x,1.675,.065},function()
        m:box(O,{1.31,1.52,.06},"f9d5a0","plaster",1,-1)
        m:box({0,-.48,.031},{1.31,.56,.02},"bc9873","plaster")
        for i=1,10 do
            local px=i*.13-.73
            local h=.23+(i*23%9)*.05
            m:box({px,h/2-.745,.045},{.13,h,.032},i%2==1 and "b26346" or "bc8c67","plaster")
            m:box({px,h-.75,.063},{.155,.049,.036},night,"elm")
        end
        frame(m,0,0,.143,1.35,1.59,trim,.095)
        for i=-1,1 do
            m:box({i*.339,0,.103},{.035,1.54,.064},wood,"elm")
            m:box({0,.378*i,.117},{1.34,.038,.064},wood,"elm")
        end
        for s=-1,1,2 do
            for i=1,5 do
                local q=.77-.061*i
                m:tube({{s*q,.91,.19},{s*(q+.095),.03,.2+.039*sin(i*3)},{s*(q+.117),-.49,.18},{s*(q+.102),-.884,.213}},
                {.076,.06,.06,.09},i%2==1 and "893729" or "bb6139","cloth",9)
            end
        end
        m:box({0,-.834,.109},{1.61,.096,.26},wood,"elm")
        m:tube({{-.94,.881,.205},{.94,.881,.205}},.026,gold,"metal")
    end)
end
local function shelves(m,x)
    m:at({x,0,.145},function()
        m:box({0,1.22,.025},{1.16,2.44,.15},night,"elm")
        local colors={"8e341e","ba6130","356056","a28758","70393b","584955"}
        for j=0,3 do
            local y=1.02+j*.356
            m:box({0,y,.18},{1.26,.048,.28},wood,"elm")
            for i=1,13 do
                local h=.18+(i*j+i*13)%8*.015
                local x=.073*(i-7)
                m:box({x,y+h/2+.024,.202},{.066,h,.185},colors[(i*7+j*5)%6+1],"cloth")
                m:box({x,y+h-.013,.298},{.056,.011,.007},gold,"elm")
                m:box({x,y+.059,.298},{.056,.006,.007},gold,"elm")
            end
        end
        for s=-1,1,2 do m:box({s*.547,1.215,.198},{.1,2.43,.298},trim,"elm") end
        m:box({0,2.45,.222},{1.32,.097,.36},trim,"elm")
    end)
end
function home.parlor(m)
    m:box({0,-.064,.846},{5.6,.128,5.7},"884430","elm",3)
    m:at({0,0,-1.73},function()
        wall(m,5.6)
        window(m,-.14)
        picture(m,-1.48,1.74,1.01)
        sconce(m,-2.23,1.58)
        sconce(m,1.092,1.63)
        shelves(m,2.08)
    end)
    m:at({-2.74,0,1},ry(90),function()
        wall(m,5.55)
        window(m,-.3)
        picture(m,-1.86,1.713,.84)
        sconce(m,-1.255,1.67)
        sconce(m,1.05,1.54)
    end)
    m:at({0,0,3.73},ry(180),function()
        wall(m,5.52)
        picture(m,.35,1.768,1.26)
        sconce(m,1.54,1.55)
    end)
    m:at({2.74,0,1},ry(-90),function()
        wall(m,5.55)
        window(m,-.08)
        picture(m,-1.583,1.67,.98)
    end)
    m:box({0,3,1},{5.5,.1,5.8},"f1c389","plaster")
end
return home
