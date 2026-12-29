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
            case "rectangle": page.Rectangle(a[2].Doubles(), Ink(3), Ink(4), Width(5)); break;
            case "rounded_rectangle": page.RoundedRectangle(a[2].Doubles(), a[3].Num(), Ink(4), Ink(5), Width(6)); break;
            case "ellipse": page.Ellipse(a[2].Doubles(), Ink(3), Ink(4), Width(5)); break;
            case "line": page.Line(a[2].Doubles(), a[3].Str(), Width(4)); break;
            case "polygon": page.Polygon(a[2].Arr().Select(Data.Doubles).ToArray(), Ink(3), Ink(4), Width(5)); break;
            case "arc": page.Arc(a[2].Doubles(), a[3].Num(), a[4].Num(), a[5].Str(), Width(6)); break;
            case "fit": return page.Fit(a[2].Str(), a[3].Doubles(), a[4].Str(), Serif(5));
            case "text":
                return Data.Node(page.Text(a[2].Str(), a[3].Num(), a[4].Num(), a[5].Str(), a[6].Int(),
                    Arg(7)?.Num(), Ink(8) ?? "mm", Serif(9)));
            case "status": page.Status(a[2].Str(), Ink(3) ?? "", Arg(4)?.Num()); break;
            case "grain":
            case "image":
                ReservePage(page.Width, page.Height);
                int id = lua.NextDrawing();
                images[id] = action == "image" ? page.Image : page.Grain(a[2].Int(), Arg(3)?.Num() ?? .035);
                return id;
            default: throw new Failure("Unknown page operation");
        }
        return null;
    }
}
