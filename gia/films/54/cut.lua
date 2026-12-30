local cut={}
local function lens(x,y,z,a,b,c,v) return {x,y,z,a,b,c,v} end
local function push(a,b) return {from=a,to=b,curve="ease"} end

function cut.cameras()
    return {
        two=push(lens(-.23,1.469,2.16,.016,1.273,.1,44),lens(-.205,1.452,2.062,.022,1.272,.113,44)),
        diet=lens(-.061,1.414,1.161,-.269,1.212,.045,39),
        entrance=lens(-.935,1.483,2.279,-1.358,1.371,4.122,54),
        reverse=push(lens(-.012,2.669,-1.168,0,1.108,1.767,73),lens(-.01,2.386,-.97,0,1.115,1.975,71)),
        secret=lens(-.307,1.441,1.846,-.03,1.344,.094,45),
        proof=lens(.599,1.613,1.287,-.084,1.407,.138,54),
        clean=lens(.045,2.453,1.962,0,.79,2.476,58),
        weather=lens(-.244,1.419,1.651,-.04,1.318,.093,49),
        glass=lens(.398,1.115,1.822,.108,.912,2.413,45),
        readagain=push(lens(-.13,1.438,1.905,.008,1.353,.111,47.5),lens(-.136,1.446,1.872,.009,1.36,.115,46.8)),
        boss=push(lens(.066,1.448,1.452,0,1.081,2.843,47),lens(.042,1.433,1.635,0,1.169,2.873,43)),
        returnphone=lens(-.757,1.626,1.583,-.131,1.111,.239,52),
        risk=lens(.085,1.951,1.731,.003,.856,2.509,68),
        slide="lua",
        passing=lens(-.065,1.531,1.871,.017,1.258,.144,49),
        steering=lens(.205,1.579,1.59,-.214,1.429,.142,41),
        rescue=lens(-.016,1.417,1.335,.204,1.45,.072,37),
        lists=lens(.183,1.519,1.684,-.178,1.392,.127,44),
        release=lens(.366,1.384,1.936,.289,.82,2.492,44),
        respect=lens(.493,1.438,.155,-.627,1.301,2.296,76),
        honored=lens(-.044,1.453,1.539,.273,1.187,.13,42),
        credit={from=lens(1.012,1.541,1.899,-.013,1.238,.134,53),to=lens(.886,1.495,1.591,.04,1.32,.157,48),at=1176,curve="ease"},
        service=push(lens(-.041,1.405,1.475,.194,1.188,.092,44),lens(-.013,1.378,1.382,.26,1.224,.061,38)),
        decide=lens(.053,1.621,1.317,-.216,1.584,.161,35),
        arrival=push(lens(.154,1.874,1.425,.554,1.54,.197,37),lens(.979,1.901,1.488,.53,1.554,.218,39)),
        present=push(lens(.212,1.367,1.183,.564,.89,.391,55),lens(.29,1.461,1.313,.471,1.39,.435,50)),
        toast=lens(1.232,1.544,1.724,-.059,1.426,.138,40),
        blessing=lens(0.16,1.604,1.366,0.844,1.457,0.109,45),
        bolt=lens(-2.174,1.345,3.664,-1.715,1.109,4.243,72),
        parked=lens(-1.256,2.05,-10.01,.112,1.113,-.556,58),
        putaway=lens(.15,1.152,.4,.348,.657,-.056,55),
        wheel=lens(.078,1.251,-.199,.360,.91,.309,65),
        dial=lens(-.107,1.063,.197,-.081,.711,.428,50),
        back=lens(-.244,.902,-7.457,.125,1.241,1.015,47)
    }
end

function cut.shots()
    local list={}
    local function shot(name,start,on,lens,sub)
        local people=array{}
        for id in on:gmatch(".") do people[#people+1]=id end
        list[#list+1]={id=name,at=start,visible=people,camera=lens or name,set=start>=1580 and "street" or "room",subtitles=sub}
    end
    shot("supper",0,"MGHSDB","reverse",240)
    shot("basket",43,"B","clean","high")
    shot("lockeddoor",72,"D","entrance",1015)
    shot("bossrule",96,"B","boss","high")
    shot("secret",116,"MG")
    shot("filthy",216,"M","diet")
    shot("danger",264,"G","rescue")
    shot("sick",357,"M","diet")
    shot("clink",390,"B","glass","high")
    shot("order",410,"B","boss","high")
    shot("public",474,"MG","weather")
    shot("readagain",583,"MG","readagain")
    shot("clear",714,"B","boss","high")
    shot("returnphone",764,"MG","returnphone")
    shot("risk",786,"B","risk")
    shot("slide",803,"","slide")
    shot("passing",827,"MG","passing",1040)
    shot("lotion",930,"M","steering",1040)
    shot("more",985,"G","rescue")
    shot("real",1025,"M","lists","high")
    shot("remember",1063,"G","rescue","high")
    shot("scroll",1132,"M","lists")
    shot("day",1198,"M","steering")
    shot("release",1226,"B","release")
    shot("respect",1240,"HBD","respect")
    shot("honored",1252,"MG","honored")
    shot("verdict",1270,"MG","weather")
    shot("arrival",1350,"GB","arrival")
    shot("present",1395,"GB","present")
    shot("toast",1441,"MG","toast")
    shot("blessing",1546,"GB","blessing")
    shot("bolt",1564,"D","bolt")
    shot("parked",1580,"MG","parked")
    shot("putaway",1593,"G","putaway")
    shot("wheel",1623,"G","wheel")
    shot("dial",1688,"MG","dial")
    shot("back",1749,"MG","back")
    return list
end

function cut.camera(f,shot)
    local at=prop_at("white",f)
    local aim=mix(vec(-.1,.754,1.208),at,.52)
    local eye=aim+vec(.021,1.324,-.288)
    return eye,aim,43
end
return cut
