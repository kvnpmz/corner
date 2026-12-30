namespace Gia.Tests;

public sealed class ReviewCheckOrder
{
    [Fact]
    public void MotionTiesSelectTheSameFramesAsTheReferenceSort()
    {
        double[] values = [..Enumerable.Range(0,1800).Select(i => (double)(((i*73+2)*i+1)%13))];
        int[] ordered = Review.MotionOrder(values,Enumerable.Range(0,values.Length));
        Assert.Equal([1732,1729,1719,328,325,315,312,341],ordered[..8]);
        Assert.Equal([41,40,1770,1769,28,27,2,1],ordered[^8..]);
        Assert.Equal(Enumerable.Range(0,values.Length),ordered.Order());
        Assert.Equal(values.Order(),ordered.Select(i => values[i]));
        Assert.Empty(Review.MotionOrder(values,[]));
        Assert.Equal([0,3,6,5,7,4,2,1],Review.MotionOrder(values,Enumerable.Range(0,8)));
        Assert.Throws<Failure>(() => Review.MotionOrder(values,[-1]));
        Assert.Throws<Failure>(() => Review.MotionOrder([1,double.NaN],[0,1]));
    }
}
