using System.Runtime.InteropServices;
using static Gia.Model;

namespace Gia.Tests;

public class StreetTests
{
    [Fact]
    public void TagsStayOnThePeopleInsteadOfTheRoadShadows()
    {
        var m = new Mesh();
        m.Box(O,Vec.One,"ffaabb","thread",spec:7);
        StreetLife.Walker(m,254,77,O);
        var tags = m.Pack().Values.SelectMany(values => values.Where((_,i) => i%12 == 11)).ToHashSet();
        Assert.True(tags.SetEquals([7,-335,-18]));
        Assert.Throws<Failure>(() => StreetLife.Walker(m,255,0,O));
        Assert.Throws<Failure>(() => StreetLife.Walker(m,0,0,O,period:0));
        Assert.Throws<Failure>(() => StreetLife.Vehicle("unknown",1));
    }

    [Fact]
    public void RealDepthHidesPeopleBehindAWall()
    {
        using var context = new HeadlessGL();
        var camera = new CameraRow("lane",(0,1.4,5),(0,.9,0),48);
        var people = new Mesh();
        StreetLife.Walker(people,1,0,(-.6,0,0),still:true);
        StreetLife.Walker(people,3,0,(.6,0,0),still:true);
        var wall = new Mesh();
        wall.Box((-.55,1,1),(.95,2.4,.2),"ffffff");
        Assert.Equal(2,StreetLife.Crowd(context,camera,[people.Pack()]));
        Assert.Equal(1,StreetLife.Crowd(context,camera,[people.Pack(),wall.Pack()]));
        Assert.Equal(1,StreetLife.Crowd(context,camera,[wall.Pack(),people.Pack()]));
        Assert.Equal(0,StreetLife.Crowd(context,camera,[people.Pack()],minPixels:200000));
    }

    [ArchiveFact]
    public void ReproducePedestriansAndPassingTraffic()
    {
        string folder = Path.Combine(Program.Home,".golden","Street");
        foreach (var (key,tex) in StreetLife.Maps())
        {
            var expected = MemoryMarshal.Cast<byte,float>(File.ReadAllBytes(Path.Combine(folder,key+".f32")));
            Assert.True(expected.SequenceEqual(tex.Data),key);
        }
        var samples = Files.Load(Path.Combine(folder,"index.json")).Arr();
        using var stream = File.OpenRead(Path.Combine(folder,"meshes.bin"));
        float[] peak = new float[Packed.Stride];
        int n = 0;
        foreach (var row in samples)
        {
            var m = new Mesh();
            var item = row.Arr();
            string kind = item[0].Str();
            int i = item[1].Int();
            double f = item[2].Num();
            if (kind == "walker")
            {
                m.Box(O,Vec.One,"ffaabb","thread");
                using (m.At((.24,-.15,.9),Ry(21.7)*Rz(4.2)))
                    StreetLife.Walker(m,i,f,(.5,.125,-1.5),-73,f == 0,34,
                        i%2 != 0 ? x => .57*Math.Sin(.1*x) : null);
            }
            else
            {
                using var placement = m.At((.5,0,13),Ry(-34.2));
                StreetLife.Vehicle(m,kind,i);
            }
            var layers = m.Pack();
            Assert.Equal(item[3].Obj().Keys(),layers.Keys);
            foreach (var (name,count) in item[3].Obj())
            {
                var values = layers[name];
                Assert.Equal(count.Int(),values.Length);
                float[] reference = new float[values.Length];
                stream.ReadExactly(MemoryMarshal.AsBytes(reference.AsSpan()));
                for (int j = 0; j < values.Length; j++) peak[j%12] = Math.Max(peak[j%12],Math.Abs(reference[j]-values[j]));
                n += values.Length/12;
            }
        }
        File.WriteAllText(Path.Combine(folder,"diff.txt"),$"{samples.Count} {n} {string.Join(" ",peak)}\n");
        Assert.Equal(115,samples.Count);
        Assert.Equal(761871,n);
        Assert.Equal(stream.Length,stream.Position);
        Assert.All(peak,e => Assert.InRange(e,0,.0001f));
    }
}
