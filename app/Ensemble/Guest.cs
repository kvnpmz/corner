using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

internal sealed record Guest(string Module,JsonObject Adapter,Dictionary<string,PaintMap> Maps)
{
    internal static JsonObject Checks(FilmLua lua) => lua.Present("checks") ? lua.Read("checks").Obj() : [];

    /// Validate the film-local names and five operations before taking a reading or playing the edit.
    internal static Dictionary<string,string> Modules(Context ctx,FilmLua lua,JsonObject actors,JsonObject cast)
    {
        Require(cast.Keys().All(actors.ContainsKey),"cast","unlisted character override");
        var result = new Dictionary<string,string>(StringComparer.Ordinal);
        foreach (string key in actors.Keys())
        {
            Require(Directions.Identifier(key),key,"give this character an identifier");
            var item = cast[key];
            if (item is not JsonObject row || !row.ContainsKey("module"))
            {
                string? adapter = item is JsonObject arg ? arg["adapter"]?.Str() : item?.Str();
                Figure.Style(key,ctx.Episode!.Value,adapter,item as JsonObject);
                continue;
            }
            Fields(row,"module",key);
            string name = row.S("module");
            Require(Directions.Identifier(name) && name is not ("scene" or "voices" or "sound" or "checks" or "set") &&
                Files.Singular(Files.Inside(ctx.Film,name+".lua")) && lua.Present(name),key,"name a guest module in this film");
            Require(result.TryAdd(key,name),key,"duplicate character");
            lua.CheckGuest(name,key);
        }
        return result;
    }

    internal static FigureMaps Include(FigureMaps basis,Figure[] actors)
    {
        foreach (var actor in actors)
            if (actor.Guest is Guest guest)
                foreach (var (name,image) in guest.Maps)
                    basis.Library.Add(name,image);
        return basis;
    }
}
