using System.Runtime.InteropServices;

namespace Gia.Tests;

public class LetteringTests
{
    [Fact]
    public void SkinGeometryAndTexturesSurviveAnEmbeddedBufferRoundTrip()
    {
        var writer = new GlbWriter();
        byte[] pixels = [0,1,2,4,6,100,128];
        int tex = writer.AddTexture(pixels,"red");
        int material = writer.Material("coat",[1,0,0,1],tex);
        var primitive = new GlbPrimitive([Vec.Zero,Vec.UnitX,Vec.UnitY],[Vec.UnitZ,Vec.UnitZ,Vec.UnitZ],
            [new Face(0,1,2)], material, [default,(1,0),(0,1)], new byte[12], [1,0,0,0,1,0,0,0,1,0,0,0]);
        int index = writer.Mesh("actor",[primitive]);
        var glb = Glb.Parse(writer.Encode());
        Assert.Equal(pixels,glb.Bytes(glb.Document["images"]![0]!["bufferView"].Int()));
        var read = glb.Document["meshes"]![index]!["primitives"]![0].Obj();
        Assert.Equal(primitive.Positions,glb.Points(read["attributes"]!["POSITION"].Int()));
        Assert.Equal(primitive.Texture,glb.UVs(read["attributes"]!["TEXCOORD_0"].Int()));
        Assert.Equal(primitive.Faces,glb.Faces(read["indices"].Int()));
        Assert.Equal(new double[]{1,0,0,0},glb.Accessor(read["attributes"]!["WEIGHTS_0"].Int())[2]);
        Assert.Throws<InvalidDataException>(() => writer.Mesh("bad",[primitive with { Joints = null }]));
    }

    [Fact]
    public void OnlyTextThatFitsCanTouchThePage()
    {
        var page = new Page(300,80);
        var blank = page.Bytes.ToArray();
        Assert.Contains("off the page",Assert.Throws<Failure>(() => page.Text("GOON INTELLIGENCE AGENCY",150,40,"102030",90)).Message);
        Assert.Contains("off the page",Assert.Throws<Failure>(() => page.Text("low",150,75,"102030",40)).Message);
        Assert.Contains("font has no",Assert.Throws<Failure>(() => page.Text("shrimp 🍤",150,40,"102030",20)).Message);
        Assert.Contains("does not fit into 20",Assert.Throws<Failure>(() => page.Text("a whole sentence",150,40,"102030",20,20)).Message);
        Assert.Contains("does not fit into its box",Assert.Throws<Failure>(() => page.Fit("a whole sentence",[0,0,30,20],"102030")).Message);
        Assert.True(page.Bytes.SequenceEqual(blank));
        var box = page.Text("a fairly long sentence",150,40,"000000",90,280);
        Assert.InRange(box[2]-box[0],250,280);
    }

    [Theory]
    [InlineData("POLICE",372,102,false)]
    [InlineData("47",128,118,false)]
    [InlineData("FIRST NATIONAL",1056,188,true)]
    public void AFinishedSignFillsItsSpace(string text, int w, int h, bool serif)
    {
        var page = Lettering.Sign(text,w,h,"ffffff","000000",serif:serif);
        int l = w,t = h,r = 0,b = 0;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if (page.Bytes[3*(y*w+x)] < 215)
                {
                    l = Math.Min(l,x); t = Math.Min(t,y);
                    r = Math.Max(r,x+1); b = Math.Max(b,y+1);
                }
        Assert.InRange(Math.Abs(l+r-w),0,3);
        Assert.InRange(Math.Abs(t+b-h),0,3);
        Assert.InRange(Math.Max((r-l)/(w-.52*h),(b-t)/(.66*h)),.93,1.02);
        var m = new Mesh();
        Lettering.Hang(m,"phone",.085,.169,new Vec(1,2,3),true,-1);
        var quad = m.Pack()["phone"];
        Assert.True(quad[0] > 1 && quad[12] < 1);
        Assert.Equal(-1,quad[11]);
    }

    [ArchiveFact]
    public void OriginalPhoneSignAndMultilineLayouts()
    {
        string folder = Path.Combine(Program.Home,".golden","Paint");
        var reference = Files.Load(Path.Combine(folder,"letters.json")).Obj();
        var log = new List<string>();
        int bad = 0;
        foreach (var (id,node) in reference)
        {
            var row = node.Obj();
            bool anchor = id.StartsWith("anchor",StringComparison.Ordinal);
            var page = anchor ? new Page(740,260,"ffeab8") : new Page(640,690,"ffeab8");
            string file = Path.Combine(folder,anchor ? id : "page"+id);
            string layout;
            bool matches;
            if (anchor)
            {
                var box = page.Text(row.S("text"),370,130,"102345",42,anchor:row.S("anchor"));
                layout = string.Join(",",box);
                matches = box.SequenceEqual(row["box"].Doubles());
            }
            else
            {
                int size = page.Fit(row.S("text"),row["box"].Doubles(),"722431",row.B("serif"));
                layout = $"{size}/{row.I("size")}";
                matches = size == row.I("size");
            }
            var bytes = File.ReadAllBytes(file+".rgb");
            int changed = 0;
            for (int i = 0; i < bytes.Length; i++) if (page.Bytes[i] != bytes[i]) changed++;
            float peak = 0;
            if (!anchor)
            {
                var grained = page.Grain(3);
                var expected = MemoryMarshal.Cast<byte,float>(File.ReadAllBytes(file+".f32"));
                for (int i = 0; i < expected.Length; i++) peak = Math.Max(peak,Math.Abs(expected[i]-grained.Data[i]));
            }
            log.Add($"{id} {layout} {matches} {changed} {peak:R}");
            if (!matches || changed > 0 || peak > 1e-6) bad++;
        }
        File.WriteAllLines(Path.Combine(folder,"type.txt"),log);
        Assert.Equal(0,bad);
    }
}
