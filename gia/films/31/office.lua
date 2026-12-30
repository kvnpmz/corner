local d = require("house.drawing")
local office = {}

--- Paint the four entries on the sheet Gus takes out of the case file.
function office.schedule()
    local p = d.page(440,608,"fff2ce")
    local function label(x,y,text,size,ink,anchor)
        p:text(text,x,y,ink or "22383e",size,nil,anchor or "lm")
    end
    p:rectangle({20,19,420,586},nil,"646455",3)
    p:rectangle({22,21,418,111},"214146")
    label(220,66,"DAILY SCHEDULE",39,"ffedc6","mm")
    local jobs = {{"8h","SLEEP","496477"},{"8h","WORK","436f69"},{"","EXERCISE","be5d3b"},{"","SOCIALIZE","ad853d"}}
    for i,row in ipairs(jobs) do
        local y = 168+(i-1)*108
        p:line({35,y+54,405,y+54},"af9a77",3)
        p:rectangle({39,y-32,109,y+32},row[3])
        if row[1] ~= "" then
            label(74,y,row[1],38,"fff2ce","mm")
        else
            p:line({51,y,69,y+16,98,y-18},"fff2ce",9)
        end
        label(125,y,row[2],49)
    end
    label(220,566,"OPERATIONS    /    PERSONNEL",18,"7f4436","mm")
    return p:noise(rng(31),.042,false)
end

function office.paper(m,f)
    m:box({0,.0003,0},{.304,.0006,.22},"e4c999","grain",4,32)
    m:quad({{-.152,.001,-.11},{-.152,.001,.11},{.152,.001,.11},{.152,.001,-.11}},"ffffff","schedule",nil,nil,35)
end

function office.sidearm(m)
    m:at({-.108,.767,.36},ry(-21)*rx(-90),function() m:pistol(0,"prop") end)
end

local function wallclock(m)
    for _,plate in ipairs{{.02,.234,"233137"},{.071,.211,"b28754"},{.078,.201,"fff2c6"}} do
        local z,r,c = table.unpack(plate)
        m:tube({{0,0,z-.013},{0,0,z+.014}},r,c,"grain",36,.62,32)
    end
    for a=0,330,30 do
        m:at({0,0,.095},rz(a),function() m:box({0,.165,0},{.012,.038,.005},"202830","elm",3,32) end)
    end
    for _,hand in ipairs{{68,.116},{-48,.144}} do
        local a,l = table.unpack(hand)
        m:at({0,0,.101},rz(a),function() m:box({0,l*.45,0},{.016,l,.004},"24262a","elm",3,32) end)
    end
    m:ball({0,0,.11},.021,"9b3c28","metal",8)
end

local function window(m)
    m:box(O,{1.51,1.9,.14},"67412a","elm",2,32)
    m:box({0,0,.08},{1.34,1.68,.05},"c9dee2","grain",2,31)
    for i=0,14 do
        m:box({0,.79-i*.073,.134},{1.35,.042,.065},"caba94","elm",2,32,nil,rx(12))
    end
    for _,q in ipairs{-.5,.5} do m:box({q,.264,.17},{.014,1.12,.02},"73614a","rib",4,32) end
    m:box({0,-.5,.127},{1.34,.046,.05},"886948","elm",2,32)
    m:box({0,-.86,.145},{1.58,.072,.37},"aa814c","elm",3,32)
end

local function cabinets(m)
    local covers = {"8f4b2a","b68c4c","d0ad6a"}
    for i=0,2 do
        local x = -(.42+i*.545)
        m:box({x,.61,-2.17},{.533,1.22,.59},"384e50","metal",4,32)
        for j=0,2 do
            local y = .243+j*.374
            m:box({x,y,-1.86},{.499,.352,.055},"59716a","metal",2,33)
            m:box({x,y+.074,-1.82},{.154,.058,.024},"b09253","metal",1,32)
            m:box({x,y+.074,-1.804},{.131,.034,.01},"ecdcaf","grain",5,32)
            m:box({x,y-.03,-1.82},{.184,.056,.06},"1e3030","metal",2,32)
            m:box({x,y-.02,-1.78},{.19,.024,.017},"ae844c","metal",2,32)
        end
        for j=0,1+i do
            m:box({x,1.243+j*.048,-2.12},{.375,.042,.307},covers[j%3+1],"elm",2,32,nil,ry(7*j-13))
        end
    end
end

local function chair(m)
    m:box({0,.737,-.212},{.456,.69,.062},"4a2f23","elm",3,32)
    m:box({0,.741,-.18},{.41,.598,.034},"643a2c","cloth",3,32)
    m:box({0,.432,0},{.456,.066,.427},"4a3025","elm",3,32)
    for _,a in ipairs{-.187,.187} do
        for _,b in ipairs{-.17,.17} do m:box({a,.2,b},{.053,.4,.053},"553526","elm",2,32) end
    end
end

--- Build the personnel office with two chairs, a desk and an open case file.
function office.draw(m)
    for _,a in ipairs{0,90,-90} do
        m:at(O,ry(a),function()
            m:box({0,1.47,-2.53},{5.2,3.25,.06},"7eaaa4","plaster",2.1,30)
            m:box({0,.377,-2.472},{5,.75,.06},"4a5047","elm",2.8,32)
            m:box({0,.764,-2.449},{5,.067,.076},"835c43","elm",2.2,32)
            for _,x in ipairs(arange(-2.3,2.4,.38)) do
                m:box({x,.375,-2.43},{.042,.716,.023},"664933","elm",2.2,32)
            end
        end)
    end
    m:box({0,-.045,0},{6,.09,8},"75533b","elm",3,36)
    m:box({0,3,0},{6,.1,8},"c2b496","plaster",1,32)
    m:at({0,1.98,-2.42},wallclock)
    for _,x in ipairs{-1.21,1.21} do m:at({x,1.66,-2.39},window) end
    m:at(O,ry(-90),cabinets)
    m:at({-.704,0,0},ry(90),chair)
    m:at({.704,0,0},ry(-90),chair)
    m:box({0,.715,0},{.89,.07,1.45},"92552e","elm",2.33,34)
    m:box({0,.673,0},{.87,.034,1.426},"4d3223","elm",3,32)
    for _,z in ipairs{-.583,.583} do
        m:box({0,.33,z},{.814,.66,.215},"543522","elm",2,32)
        m:box({0,.38,z*1.186},{.73,.53,.012},"69452d","elm",2,32)
    end
    m:box({0,.442,.411},{.75,.475,.051},"5a3c28","elm",2,32)
    m:box({.228,.7503,-.395},{.342,.00055,.275},"ca863a","grain",3,32)
    m:box({.348,.7502,-.547},{.097,.00034,.036},"e7b765","grain",4,32)
    office.sidearm(m)
end

return office
