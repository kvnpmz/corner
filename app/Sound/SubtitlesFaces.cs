using System.Text.Json.Nodes;
using static Gia.Subtitles;

namespace Gia;

public sealed partial class SubtitleTrack
{
    readonly record struct FaceBox(double Left, double Top, double Right, double Bottom)
    {
        public bool Touches(SubtitleBox box) =>
            box.Left < Right && Left < box.Right && box.Top < Bottom && Top < box.Bottom;
    }

    static FaceBox? Acting(CameraRow lens, (Vec Left, Vec Right, Vec Mouth) face)
    {
        Vec z = (lens.Eye - lens.Aim).Unit, x = Vec.UnitY.Cross(z).Unit, y = z.Cross(x);
        double size = Math.Tan(Model.Rad(lens.Fov / 2));
        bool Project(Vec point, out UV pixel)
        {
            Vec relative = point - lens.Eye;
            double w = -z.Dot(relative);
            double u = x.Dot(relative) / (size * 9 / 16 * w), v = y.Dot(relative) / (size * w);
            pixel = new(Math.Round((1 + u) * 360), Math.Round((1 - v) * 640));
            return w is > .06 and < 110 && Math.Abs(u) < 1 && Math.Abs(v) < 1;
        }
        if (!Project(face.Left, out UV a) || !Project(face.Right, out UV b) || !Project(face.Mouth, out UV c)) return null;
        double dx = (a.U + b.U) * .5 - c.U, dy = (a.V + b.V) * .5 - c.V;
        double pad = .15 * Math.Sqrt(dx * dx + dy * dy);
        return new(Math.Min(a.U, Math.Min(b.U, c.U)) - pad, Math.Min(a.V, Math.Min(b.V, c.V)) - pad,
            Math.Max(a.U, Math.Max(b.U, c.U)) + pad, Math.Max(a.V, Math.Max(b.V, c.V)) + pad);
    }

    /// Flag captions over visible eyes or mouths and suggest a height free throughout the shot.
    public JsonArray Covered(IReadOnlyList<CameraRow> lenses, Func<string, int, (Vec Left, Vec Right, Vec Mouth)?> face,
        IReadOnlySet<string>? hidden = null)
    {
        JsonArray alerts = [];
        foreach (var shot in shots)
        {
            string id = shot.S("id");
            List<(SubtitleCue Cue, int Frame, string Actor, FaceBox Face)> seen = [];
            foreach (var cue in Cues.Where(c => c.Shot == id))
            {
                int f = cue.Start;
                while (f < cue.End)
                {
                    var current = shots.First(s => s.I("start") <= f && f < s.I("end"));
                    if (hidden?.Contains(current.S("id")) != true)
                        foreach (var actor in current.A("visible").Strings())
                        {
                            try
                            {
                                if (face(actor, f) is { } points && Acting(lenses[f], points) is { } box)
                                    seen.Add((cue, f, actor, box));
                            }
                            catch (Exception ex) when (ex is Failure or KeyNotFoundException) { }
                        }
                    if (f == cue.End - 1) break;
                    f = Math.Min(f + 6, cue.End - 1);
                }
            }
            var hit = seen.FirstOrDefault(p => p.Face.Touches(p.Cue.Box));
            if (hit.Cue == null) continue;
            int now = shot.I("subtitles", Low);
            List<int> choices = [High];
            for (int b = SafeTop + 2 * Leading; b <= SafeBottom; b += 20) choices.Add(b);
            var best = choices.Where(b => !seen.Any(p => p.Face.Touches(Settled(p.Cue.Text, b))))
                .OrderBy(b => Math.Abs(b - now) > 40).ThenBy(b => b != High)
                .ThenBy(b => Math.Abs(b - now)).ThenBy(b => b).FirstOrDefault();
            string? place = best switch { 0 => null, Low => "\"low\"", High => "\"high\"", _ => best.ToString() };
            alerts.Add(new JsonObject
            {
                ["shot"] = id, ["actor"] = hit.Actor, ["frame"] = hit.Frame, ["place"] = place,
                ["line"] = string.Join(' ', Words.Tokens(hit.Cue.Text))
            });
        }
        return alerts;
    }
}
