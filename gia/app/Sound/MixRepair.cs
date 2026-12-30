namespace Gia;

public static partial class Mixer
{
    /// Apply a named film repair to a copy of the original mono recording.
    public static float[] Repair(FilmLua lua, string key, string name, float[] raw)
    {
        using var audio = new LuaAudio(lua);
        string module = lua.Has("checks", "repair") ? "checks" : "sound";
        Data.Require(lua.Has(module, "repair"), key, "supply a repair hook in checks.lua or sound.lua");
        var result = audio.Transform("repair", SoundClip.From(raw), module, key, name);
        var y = Array.ConvertAll(result.Samples, value => (float)value);
        Data.Require(result.Channels == 1 && y.Length > 0 && y.All(float.IsFinite), key, "bad repaired signal");
        return y;
    }
}
