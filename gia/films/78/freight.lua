local d=require("house.drawing")
local press=require("press")
local f={}
local ink,green,sea,lip,red,cream,gold="1c1d2b","174350","276877","619095","b12e22","f7dea1","ffa935"
local function bar(m,a,b,r,c)
    m:tube({a,b},r,c,"metal",10,.38,8)
end
local function axle(m)
    for _,i in ipairs{-1,1} do
        m:at({i*.75,press.radius,0},ry(i*90),function() m:part("steel",press.wheel) end)
    end
    bar(m,{-.91,.389,0},{.91,.389,0},.14,"473132")
end
local function truck(m)
    for _,j in ipairs{-1,1} do
        m:box({j*.966,.645,0},{.175,.23,2.33},ink,"metal")
        m:box({j*.966,.492,0},{.198,.224,.77},"352f37","metal")
        for _,z in ipairs{-.69,.69} do
            m:box({j*.955,.469,z},{.214,.361,.375},"382d33","metal")
            bar(m,{j*1.049,.393,z},{j*1.127,.393,z},.149,"624338")
            bar(m,{j*1.122,.393,z},{j*1.132,.393,z},.101,"ae7542")
            for _,dx in ipairs{-.27,.27} do
                m:tube({{j*.987,.616,z+dx},{j*.987,.903,z+dx}},.078,"594141","metal",8)
                for t=1,4 do bar(m,{j*.987,.63+t*.059,z+dx},{j*.987,.666+t*.059,z+dx},.095,"24202a") end
            end
        end
    end
    for _,z in ipairs{-.69,.69} do m:at({0,0,z},axle) end
end
local function bogie(m,z)
    m:at({0,0,z},function() m:part("truck",truck) end)
end
local function lamp(m,x,y,z,r)
    bar(m,{x,y,z-.108},{x,y,z},r,ink)
    bar(m,{x,y,z},{x,y,z+.031},r*.93,"e59842")
    bar(m,{x,y,z+.031},{x,y,z+.063},r*.82,ink)
    m:ball({x,y,z+.063},{r*.68,r*.68,r*.21},"ffe491","grain",16,.3,62)
    m:ball({x,y,z+.09},{r*.38,r*.38,r*.15},"fffac5","grain",14,.4,-1)
end
local function grille(m,x,z)
    local i=x>0 and 1 or -1
    m:box({x,2.482,z},{.085,1.113,1.672},ink,"metal")
    for k=0,10 do m:box({x+.041*i,1.974+k*.101,z},{.057,.041,1.661},lip,"metal") end
    for _,u in ipairs{-.831,.831} do m:box({x+.052*i,2.502,z+u},{.064,1.159,.053},gold,"metal") end
end
local function engine(m)
    m:box({0,1.087,-4.02},{2.68,.39,10.78},ink,"metal")
    m:box({0,1.267,-3.934},{2.747,.085,10.78},gold,"metal")
    m:box({0,1.854,-4.108},{2.329,1.148,9.55},green,"metal",1.86)
    m:box({0,2.64,-5.42},{2.233,1.446,7.67},sea,"metal")
    m:box({0,3.361,-5.42},{2.373,.134,7.892},green,"metal")
    m:box({0,3.434,-5.42},{2.01,.114,7.842},ink,"metal")
    m:box({0,2.731,-.941},{2.594,2.86,2.357},green,"metal")
    m:box({0,4.127,-.94},{2.904,.169,2.791},ink,"metal")
    m:box({0,4.042,-.94},{2.867,.052,2.751},gold,"metal")
    m:box({0,2.33,.398},{2.227,2.023,.912},sea,"metal",.8)
    m:box({0,2.394,.867},{2.167,1.794,.094},green,"metal")
    m:box({0,3.288,.607},{2.37,.11,.689},gold,"metal")
    m:box({0,3.163,.885},{2.314,.129,.094},ink,"metal")
    m:box({0,1.583,.896},{2.161,.243,.101},red,"metal")
    for _,j in ipairs{-1,1} do
        local x=j*.65
        m:box({x,3.502,.249},{1.189,.952,.179},ink,"metal")
        m:box({x,3.62,.347},{1.061,.595,.033},"43606c","metal")
        m:box({x,3.81,.369},{1.057,.174,.039},"293b50","metal")
        bar(m,{x+j*.372,3.315,.375},{x-j*.101,3.693,.383},.017,ink)
        bar(m,{x-j*.26,3.566,.385},{x+j*.11,3.785,.385},.019,ink)
        m:box({j*1.299,3.453,-.914},{.057,1.019,1.91},ink,"metal")
        for _,k in ipairs{-.413,-1.346} do m:box({j*1.334,3.51,k},{.029,.758,.861},"374e5d","metal") end
        m:box({j*1.303,2.68,-.94},{.058,.163,2.302},gold,"metal")
        m:box({j*1.315,2.505,-.933},{.045,.044,2.299},cream,"metal")
        m:box({j*1.299,1.713,-.941},{.071,.446,2.313},red,"metal")
        for i=0,2 do grille(m,1.12*j,-3.25-2.36*i) end
        for _,x1 in ipairs{1.182,1.296} do
            m:tube({{j*x1,1.305,1.331},{j*x1,2.113,1.331},{j*x1,2.214,1.198},{j*x1,2.214,.839},{j*x1,2.242,.299}},.029,gold,"metal",8)
        end
        m:box({j*1.145,1.676,-5.434},{.063,.246,6.716},red,"metal")
        bar(m,{j*1.301,1.857,-2.2},{j*1.301,1.857,-9.16},.029,cream)
        for i=0,8 do bar(m,{j*1.301,1.271,-2.2-i*.87},{j*1.301,1.879,-2.2-i*.87},.026,gold) end
        m:box({j*.54,2.353,.928},{1.162,.285,.048},gold,"metal",1,0,nil,rz(j*22))
        m:box({j*.54,2.105,.928},{1.162,.082,.046},cream,"metal",1,0,nil,rz(j*22))
        lamp(m,j*.769,1.749,1.011,.142)
        for i=0,4 do
            bar(m,{j*(.876+i*.038),1.519,.958},{j*(.876+i*.038),1.519,.982},.011,cream)
        end
        m:box({j*.804,.851,1.227},{.991,.54,.317},red,"metal")
        for i=-1,1 do m:box({j*(.83+i*.306),.852,1.392},{.118,.589,.035},gold,"metal",1,0,nil,rz(-24*j)) end
        bar(m,{.727*j,1.014,1.191},{.727*j,1.014,1.501},.128,"30272d")
        bar(m,{.727*j,1.014,1.492},{.727*j,1.014,1.592},.181,ink)
    end
    m:box({0,1.334,1.448},{2.815,.067,.134},cream,"metal")
    m:box({0,.877,1.208},{.651,.547,.626},"332533","metal")
    m:box({0,.931,1.489},{.383,.228,.437},"574147","metal")
    m:box({.123,.931,1.693},{.183,.281,.181},ink,"metal")
    bar(m,{0,2.367,.951},{0,2.367,.988},.361,ink)
    bar(m,{0,2.367,.987},{0,2.367,.997},.331,gold)
    bar(m,{0,2.367,.997},{0,2.367,1.017},.302,"98272c")
    m:hang("plate",.486,.291,{0,2.367,1.019},false,-1)
    lamp(m,0,2.943,1.037,.202)
    for j=1,3 do
        bar(m,{-.441+.19*j,4.277,-.674},{-.441+.19*j,4.277,-.147+j*.12},.058,"ad6233")
        m:tube({{-.441+.19*j,4.277,-.147+j*.12},{-.441+.19*j,4.277,-.049+j*.12}},{.043,.103},gold,"metal",12)
        bar(m,{-.441+.19*j,4.277,-.048+j*.12},{-.441+.19*j,4.277,-.039+j*.12},.079,"452539")
    end
    for _,z in ipairs{-4.02,-6.55} do
        m:box({0,3.537,z},{1.88,.156,1.71},"262432","metal")
        for i=-3,3 do m:box({0,3.637,z+i*.193},{1.65,.055,.051},lip,"metal") end
    end
end
function f.run(m,t)
    local dist=press.distance(t)
    local rock=pulse(t,970,4.7)-.4*pulse(t,981,5)+.29*pulse(t,991,8)
    m:at({0,0,dist},function()
        bogie(m,-.11)
        bogie(m,-7.611)
        m:at({0,-.043*rock,0},rx(.65*rock),function() m:part("motor",engine) end)
    end)
    if t>=959 then
        for _,j in ipairs{-1,1} do
            for i=0,13 do
                local k=clip((t-959-i*1.58)/36)
                if k>0 and k<1 then
                    local q=vec(j*(1.002+1.86*k+.166*sin(i*7)),.676-.371*sin(k*pi)+k*k*.97+.095*cos(i*5),.764+1.64*k)
                    m:ball(q,vec(.42,.27,.45)*sin(k*pi),i%2==0 and "ceb19a" or "e5d1af","plaster",9,.51)
                end
            end
        end
    end
end
--- Scale the travel tube up to a cylindrical tank, with a deck, ladder and filling hatch.
function f.tanker(m)
    m:at(O,ry(90),function()
        bogie(m,-2.962)
        bogie(m,2.962)
    end)
    m:box({0,1.054,0},{10.44,.32,2.391},ink,"metal")
    m:box({0,.781,0},{3.884,.433,1.643},"372732","metal")
    for _,x in ipairs{-1.829,1.829} do
        m:tube({{x,.457,.92},{x,.927,.92}},.096,"7c4348","metal")
    end
    bar(m,{-1.78,.581,.781},{1.78,.581,.781},.135,"493039")
    m:box({0,1.186,0},{10.546,.052,2.541},gold,"metal")
    m:at({0,2.428,0},rz(-90),function()
        m:lathe(O,{{-5,0},{-4.97,.45},{-4.88,.827},{-4.65,1.09},{-4.29,1.205},{4.29,1.205},{4.65,1.09},{4.88,.827},{4.97,.45},{5,0}},"ea5d80","grain",36,.7,0,{5,3})
        for _,x in ipairs{-4,4,-2.37,2.37} do
            m:lathe(O,{{x-.061,1.206},{x-.033,1.224},{x+.033,1.224},{x+.061,1.206}},"a92c46","metal",36)
        end
        for _,x in ipairs{-1.79,1.79} do m:lathe(O,{{x-.045,1.209},{x+.045,1.209}},cream,"grain",36) end
    end)
    m:box({0,2.47,1.16},{2.84,1.424,.125},"a92c46","metal")
    m:hang("brand",2.8,1.393,{0,2.47,1.226},false,-1)
    m:box({0,1.381,1.208},{2.45,.369,.088},"712036","metal")
    m:hang("order",2.394,.334,{0,1.381,1.256},false,-1)
    for _,x in ipairs{-1.99,-1.61} do bar(m,{x,.77,1.374},{x,3.946,1.374},.033,"47313c") end
    for i=0,9 do bar(m,{-2,.822+i*.329,1.374},{-1.58,.822+i*.329,1.374},.027,cream) end
    m:box({0,3.661,.16},{4.23,.08,1.46},ink,"metal")
    for _,x in ipairs{-1.98,-.998,0,.998,1.98} do
        bar(m,{x,3.661,.845},{x,4.123,.845},.027,"86404a")
    end
    bar(m,{-2,4.123,.845},{2,4.123,.845},.034,"ffb875")
    bar(m,{0,3.683,0},{0,4.016,0},.56,"b93956")
    bar(m,{0,3.994,0},{0,4.139,0},.605,gold)
    for i=0,15 do
        m:at({0,4.056,0},ry(i*22.5),function()
            m:box({.605,0,0},{.022,.13,.059},"eca045","metal")
        end)
    end
end
return f
