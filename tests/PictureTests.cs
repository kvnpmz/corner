namespace Gia.Tests;

public class PictureTests
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");

    [Fact]
    public void FilmLightRespondsToNormalsAndLeavesCornersClear()
    {
        var frame = Triangle.Draw(Root);
        int width = frame.Width, height = frame.Height;
        Assert.False(string.IsNullOrWhiteSpace(frame.Renderer));
        Assert.Equal(4 * width * height, frame.Rgba.Length);
        Assert.InRange(frame.LightGain, 80, 255);
        Assert.Equal(frame.Rgba[..4], frame.Rgba[^4..]);
        int coverage = 0;
        for (int i = 0; i < frame.Rgba.Length; i += 4)
            if (frame.Rgba[i] != frame.Rgba[0] || frame.Rgba[i + 1] != frame.Rgba[1])
                coverage++;
        Assert.InRange(coverage / (double)(width * height), .325, .337);
        int at = 4 * (height / 4 * width + width / 4);
        int opposite = at + 4 * (width / 2);
        Assert.True(frame.Rgba[at] > frame.Rgba[at + 2]);
        Assert.True(frame.Rgba[opposite] < frame.Rgba[opposite + 2]);
    }

    [Fact]
    public void AFailedShaderNamesThePassAndReleasesTheContext()
    {
        var folder = Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName());
        Directory.CreateDirectory(Path.Combine(folder, "shaders"));
        try
        {
            File.WriteAllText(Path.Combine(folder, "shaders", "light.glsl"), "#version 330\nnot a shader");
            var error = Assert.Throws<InvalidDataException>(() => Triangle.Draw(folder));
            Assert.Contains("light.glsl", error.Message);
            using var next = new HeadlessGL();
            next.Check("starting a second drawing");
        }
        finally
        {
            Directory.Delete(folder, true);
        }
    }
}
