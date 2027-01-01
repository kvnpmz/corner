local patron={}
local flesh,shadow,lips,brass="d59366","9b5134","95422f","dba743"
local tau=2*math.pi

--- The jaw travels sideways on its return. On the last cycle it stays open for the drop.
function patron.chew(f)
    local t=f-when("moment.spit")
    local a=t*tau/20+.17*sin(.13*t)
    local before=1-ease(t,-11,-5)
    return (.5+.5*cos(a))*before+1.28*(ease(t,-9,-2)-ease(t,2,7)),.009*sin(a)*before
end

function patron.wad(m,at,r,size)
    m:at(at,r,function(m)
        m:ball({0,0,0},{.021*size,.014*size,.016*size},"ff5288","grain",12,.54,5)
        m:ball({.009*size,.005*size,.007*size},{.011*size,.009*size,.011*size},"ff81aa","grain",9,.55,5)
        m:ball({-.009*size,-.004*size,.009*size},{.01*size,.007*size,.008*size},"de3168","grain",9,.5,5)
    end)
end

--- A smooth crown, craggy cheeks, gold spectacle rims and a single diamond in each ear.
function patron.head(m,f)
    local bite,x=patron.chew(f)
    local y=-.019*bite
    m:lathe({0,0,0},{{-.126+y,0,0,x,.048},{-.123+y,.045,.057,x,.043},{-.11+y,.069,.08,x,.027},
        {-.089+.72*y,.091,.099,x,.012},{-.051+.25*y,.102,.111,.35*x,.003},{-.029,.103,.112},
        {.016,.098,.116},{.052,.099,.114,0,-.004},{.087,.089,.102,0,-.012},{.112,.069,.079,0,-.015},
        {.129,.041,.052,0,-.017},{.137,.018,.025,0,-.017},{.139,0,0,0,-.017}},flesh,"grain",24,.66,5)
    for i=1,2 do
        local y0=.045+.009*i
        m:tube({{-.051,y0+.003,.090-i*.003},{-.029,y0,.105-i*.003},{.004,y0-.003,.112-i*.003},{.04,y0,.099-i*.003},{.052,y0+.004,.088-i*.003}},.0013,"ae6947","grain",5,.4,5)
    end
    for _,s in ipairs{-1,1} do
        m:ball({s*.103,-.020,-.009},{.021,.035,.021},flesh,"grain",12,.58,5)
        m:ball({s*.108,-.017,.008},{.009,.019,.006},shadow,"grain",10,.5,5)
        m:ball({s*.108,-.044,.009},.011,brass,"grain",8,.3,5)
        m:ball({s*.109,-.044,.013},.009,"b5fffb","grain",6,.1,-1)
        m:ball({s*.057+.42*x,-.043+.17*y,.086},{.037,.031,.022},"d38659","grain",13,.72,5)
        m:tube({{s*.013,.015,.115},{s*.035,.026,.111},{s*.068,.023,.087},{s*.088,.014,.057}},{.003,.008,.007,.0015},"44262a","grain",6,.3,5)
        m:tube({{s*.078,.002,.096},{s*.096,.002,.067},{s*.106,.011,-.01},{s*.105,-.002,-.03}},.0038,brass,"grain",6,.32,5)
        m:at({s*.044,-.007,.113},ry(s*21),function(m)
            m:ball({0,0,0},{.041,.032,.009},brass,"grain",18,.45,5)
            m:ball({0,0,.004},{.038,.029,.009},"211e2b","grain",18,.49,5)
            m:tube({{-.027,.007,.011},{-.016,.014,.013},{.007,.018,.012}},.0022,"83979e","grain",5)
            m:tube({{-.021,.002,.012},{-.008,.010,.013}},.0013,"9db5bb","grain",4)
        end)
        m:tube({{s*.019,-.039,.117},{s*.031,-.054,.112},{s*.042,-.072+y*.23,.105}},{.001,.0018,.0004},shadow,"grain",5)
    end
    m:ball({0,-.019,.115},{.016,.032,.019},flesh,"grain",12,.55,5)
    m:ball({0,-.038,.132},{.022,.016,.018},"cc7854","grain",12,.62,5)
    m:tube({{-.014,-.002,.126},{0,.005,.134},{.014,-.002,.126}},.0035,brass,"grain",7)
    m:ball({x*.5,-.071+.5*y,.112},{.036,.004-.55*y,.008},"441824","grain",14,.51,5)
    m:tube({{-.037,-.071,.106},{-.011,-.065,.117},{0,-.066,.117},{.010,-.065,.117},{.036,-.071,.106}},{.002,.005,.004,.005,.002},lips,"grain",8,.42,5)
    m:tube({{-.035,-.071,.106},{-.017+x,-.075+y,.114},{.004+x,-.076+y,.116},{.020+x,-.074+y,.113},{.036,-.071,.106}},{.002,.005,.006,.005,.002},"b25947","grain",8,.42,5)
    if f<when("moment.spit") and bite>.25 then
        patron.wad(m,{x+.008,-.071+.51*y,.115+.016*ease(f,when("moment.spit")-6,when("moment.spit"))},ry(10),(.27+.41*bite)*ease(bite,.25,.89))
    end
end

--- A pinstriped drape covers the arms and knees in the chair.
function patron.cape(m,p)
    local S,C,R,H=p.S,p.C,p.R.root,p.P.root
    m:tube({S-C*vec(0,.09,0),S,p.H-p.R.head*vec(0,.064,0)},.073,flesh,"grain",16,.6,5)
    local rows={{H+R*vec(0,-.33,.35),R,.367,.31},{H+R*vec(0,.043,.26),R,.344,.368},
        {S+C*vec(0,-.188,.106),C,.315,.252},{S+C*vec(0,-.037,.037),C,.284,.179},
        {S+C*vec(0,.022,.019),C,.207,.13},{S+C*vec(0,.059,.011),C,.085,.09}}
    m:hoops(rows,"d0ded4","cloth",32,.56,2,{4,4})
    for j=-12,12 do
        local a=j*tau/32
        local line={}
        for i,row in ipairs(rows) do
            line[i]=row[1]+row[2]*vec(row[3]*sin(a),0,row[4]*cos(a))
        end
        m:tube(line,j%2==0 and .004 or .002,"31636a","cloth",5,.5,2)
    end
    m:at(S,C,function(m)
        m:lathe({0,0,.011},{{.04,.109,.105},{.063,.09,.094},{.078,.088,.09},{.078,.078,.079}},"233340","cloth",24,.57,2)
        m:lathe({0,0,.011},{{.077,.087,.089},{.093,.085,.087},{.093,.072,.075}},"fff6de","cloth",24,.63,2)
    end)
end
return patron
