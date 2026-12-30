using static Gia.Model;

namespace Gia;

public sealed record ViewLens(double[][] VP,Vec Eye,Vec RayX,Vec RayY,Vec RayZ)
{
    public float[] Transposed()
    {
        var result = new float[16];
        for (int i = 0; i < 16; i++) result[i] = (float)VP[i%4][i/4];
        return result;
    }

    public (double X,double Y,double Z,double W) Project(Vec at)
    {
        double Value(double[] row) => row[0]*at.X+row[1]*at.Y+row[2]*at.Z+row[3];
        return (Value(VP[0]),Value(VP[1]),Value(VP[2]),Value(VP[3]));
    }
}

public sealed partial class Look
{
    /// Find the view projection and the three rays used to reconstruct world positions.
    public static ViewLens View(CameraRow camera,double ratio,Vec? up = null,double near = .06,double far = 110)
    {
        var (_,eye,aim,fovy) = camera;
        var z = (eye-aim).Unit;
        var x = (up ?? Y).Cross(z).Unit;
        var y = z.Cross(x);
        double s = Math.Tan(Rad(fovy/2));
        double[] Row(Vec v, double k, double offset = 0) =>
            [k*v.X,k*v.Y,k*v.Z,Math.FusedMultiplyAdd(k,-v.ColumnDot(eye),offset)];
        double[][] vp = [Row(x,1/(s*ratio)),Row(y,1/s),Row(z,-(far+near)/(far-near),-2*near*far/(far-near)),Row(z,-1)];
        return new(vp,eye,x*2*s*ratio,y*2*s,-z);
    }

    public static (float[] Half,int Radius) Gaussian(double sigma)
    {
        int radius = ((int)Math.Round(sigma*8+1)|1)/2;
        if (!(sigma > 0) || radius >= 64) throw new ArgumentOutOfRangeException(nameof(sigma));
        Span<double> kernel = stackalloc double[radius+1];
        kernel[0] = 1;
        double sum = 1;
        for (int i = 1; i <= radius; i++)
        {
            double x = i/sigma;
            kernel[i] = Math.Exp(-.5*x*x);
            sum += 2*kernel[i];
        }
        var half = new float[64];
        for (int i = 0; i <= radius; i++) half[i] = (float)(kernel[i]/sum);
        return (half,radius);
    }
}
