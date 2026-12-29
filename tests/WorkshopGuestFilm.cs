namespace Gia.Tests;

internal sealed class WorkshopGuestFilm : IDisposable
{
    const string Scene = """
        return {
            version=1, ["end"]=24, actors={V={stand={0,0,0}}},
            cameras={close="lua"}, shots={{id="welcome",at=0,camera="close",visible={"V"}}},
            actions=array{}
        }
        """;

    internal const string Set = """
        local d = require("house.drawing")
        local function camera(f)
            local nose = spot("V.nose", f)
            return vec(0,1.68,1.95), nose+{0,-.12,0}, 28
        end
        local function room(m)
            m:box({0,1,-.95},{5,4,.15},"92aeb7","grain")
            m:box({-.48,1,-.8},{.11,4,.13},"445466","grain")
        end
        return {sets=room, light="day", camera=camera}
        """;

    internal const string Checks = """
        return {
            cast=ordered{"V",{module="usher"}},
            poses={V={12}},
            test_tip=function(play)
                local p=play.pose("V",12)
                assert(p.tip==6 and p.smile>.5)
                assert(length(p.P["wrist.R"]-p.P["shoulder01.R"])>.1)
                assert(not pcall(function() p.P.root=O end))
                local target=spot("V.nose",12)
                local eye,aim=play.lens(12)
                assert(length(target+{0,-.12,0}-aim)<1e-9)
                return "The usher tips her hat."
            end
        }
        """;

    internal const string Usher = """
        local d = require("house.drawing")
        local g = require("house.guest")
        local usher = {}
        function usher.paint(id)
            local page = d.page(32,32,"aa203a")
            page:rectangle({0,12,31,19},"ffd657")
            return {ribbon=page:image()}
        end
        function usher.cast(id, maps)
            return {id=id, fit={adapter="women",seed=4204}, ribbon=maps.ribbon}
        end
        function usher.pose(row, f)
            local t = math.sin(math.pi*f/24)
            row.yaw = row.yaw + 28*t - 12
            local p = g.pose(row, f)
            p.smile, p.tip = .6*t, 6*t
            return p
        end
        function usher.build(m, actor, p)
            g.build(m, actor, p)
            m:ball(p.H+p.R.head*{.035,-.046,.094},.003,"3a1619","flat",6)
        end
        function usher.dress(m, actor, p)
            g.dress(m, actor, p)
            m:at(p.H,p.R.head*rz(p.tip),function()
                m:lathe({0,.108,0},{{0,.114},{.069,.129},{.076,0}},"ffffff",actor.ribbon,32)
                m:ball({0,.111,.086},{.112,.007,.066},"29233b","cloth",24)
            end)
        end
        return usher
        """;

    readonly DirectoryInfo folder = Directory.CreateTempSubdirectory("guest-");
    internal Context Context { get; }

    internal WorkshopGuestFilm()
    {
        Context = new Context(Program.Home,["--project",folder.FullName]) { Episode=42 };
        Write("scene",Scene);
        Write("set",Set);
        Write("voices","return {silent=true,lines={}}");
        Write("checks",Checks);
        Write("usher",Usher);
    }

    internal void Write(string module,string text) => Files.Write(Files.Inside(Context.Film,module+".lua"),text);

    internal Play Open()
    {
        using var lua = new FilmLua(Context.Film,Context.House);
        var show = Directed.Play(Context,lua,[],checkLength:false);
        return new Play(Context,show);
    }

    public void Dispose() => folder.Delete(true);
}
