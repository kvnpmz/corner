using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    private readonly Dictionary<int, Page> pages = [];
    private readonly Dictionary<int, PaintMap> images = [];
    private long pixels;

    private void ReservePage(int width, int height)
    {
        if (width is < 1 or > 8192 || height is < 1 or > 8192 || pages.Count + images.Count >= 512 ||
            (pixels += (long)width * height) > 16_777_216) throw new Failure("Use fewer pixels in one set of signs");
    }

    private JsonNode? Letter(JsonNode?[] a)
    {
        CheckScope();
        JsonNode? Arg(int index) => a.ElementAtOrDefault(index);
        int Width(int i) => Arg(i)?.Int() ?? 1;
        string? Ink(int i) => Arg(i)?.Str();
        bool Serif(int i) => Arg(i)?.Bool() ?? false;
        (bool Serif,bool Aileron) Face(int i) => Arg(i) switch
        {
            null => (false,false),
            JsonValue v when v.TryGetValue<bool>(out bool serif) => (serif,false),
            JsonValue v when v.IsString() && v.Str()=="Aileron" => (false,true),
            _ => throw new Failure("Choose false for Inter, true for DejaVu Serif or 'Aileron' for shop signs")
        };
        string action = a[0].Str();
        if (action is "new" or "sign")
        {
            int i = action == "new" ? 1 : 2;
            int width = a[i].Int(), height = a[i+1].Int();
            ReservePage(width, height);
            var paper = Ink(i+2) ?? "fff8ea";
            int id = lua.NextDrawing();
            pages[id] = action == "new" ? new Page(width, height, paper) :
                Lettering.Sign(a[1].Str(), width, height, paper, a[5].Str(), Ink(6), Serif(7));
            return id;
        }
        if (!pages.TryGetValue(a[1].Int(), out var page)) throw new Failure("This page belongs to another drawing call");
        switch (action)
        {
            case "paste":
                if (!photos.TryGetValue(a[2].Int(), out var photo)) throw new Failure("Use a portrait made during this map callback");
                page.Paste(photo, a[3].Int(), a[4].Int(), Arg(5)?.Bool() ?? false);
                break;
            case "rectangle": page.Rectangle(a[2].Doubles(), Ink(3), Ink(4), Width(5)); break;
            case "rounded_rectangle": page.RoundedRectangle(a[2].Doubles(), a[3].Num(), Ink(4), Ink(5), Width(6)); break;
            case "ellipse": page.Ellipse(a[2].Doubles(), Ink(3), Ink(4), Width(5)); break;
            case "line": page.Line(a[2].Doubles(), a[3].Str(), Width(4)); break;
            case "polygon": page.Polygon(a[2].Arr().Select(Data.Doubles).ToArray(), Ink(3), Ink(4), Width(5)); break;
            case "arc": page.Arc(a[2].Doubles(), a[3].Num(), a[4].Num(), a[5].Str(), Width(6)); break;
            case "fit": return page.Fit(a[2].Str(), a[3].Doubles(), a[4].Str(), Serif(5));
            case "measure":
            {
                var face = Face(5);
                return Data.Array(Page.Extent(a[2].Str(),a[3].Int(),Ink(4) ?? "la",face.Serif,face.Aileron));
            }
            case "text":
            {
                var face = Face(9);
                return Data.Node(page.Text(a[2].Str(), a[3].Num(), a[4].Num(), a[5].Str(), a[6].Int(),
                    Arg(7)?.Num(), Ink(8) ?? "mm", face.Serif, face.Aileron));
            }
            case "status": page.Status(a[2].Str(), Ink(3) ?? "", Arg(4)?.Num()); break;
            case "noise":
            case "grain":
            case "image":
                ReservePage(page.Width, page.Height);
                int id = lua.NextDrawing();
                images[id] = action switch
                {
                    "image" => page.Image,
                    "noise" => page.Noise(lua.Stream(a[2].Int()),a[3].Num(),Arg(4)?.Bool() ?? true),
                    _ => page.Grain(a[2].Int(), Arg(3)?.Num() ?? .035)
                };
                return id;
            default: throw new Failure("Unknown page operation");
        }
        return null;
    }
}
