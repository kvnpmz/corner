namespace Gia;

internal static class Printed
{
    /// Attach the woven shirt and the lettering independently from the fabric used for the trousers.
    public static void Maps(Figure actor,Dictionary<string,PaintMap> library,Dictionary<string,RawMap> plain)
    {
        if(actor.Design.Print==null) return;
        if(actor.Design.Cloth=="shirtWeave" && !library.ContainsKey("shirtWeave"))
            library["shirtWeave"]=Suit.Weave(Formal.Duty,new Painter(1501));
        plain["jersey"+actor.Key]=Shirts.Artwork(actor.Key,actor.Design.Words);
    }

    /// Place a fitted two-line shirt print using the supplied width and vertical offset.
    public static Dictionary<string,float[]> Pack(Figure actor,Pose p,Mesh mesh)
    {
        var packed=mesh.Pack();
        if(actor.Design.Print is not { } print) return packed;
        if(print.Length!=2) throw new Failure($"{actor.Key}: print needs width and offset");
        return Shirts.Printed(actor.Key,p,packed,print[0],print[1]);
    }
}
