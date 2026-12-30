using System.Numerics;

namespace Gia;

public static partial class Review
{
    /// Preserve NumPy's four-lane ordering when several frames tie for the least or greatest change.
    public static int[] MotionOrder(double[] motion,IEnumerable<int> frames)
    {
        int[] order = frames.ToArray();
        if (order.Any(f => (uint)f >= motion.Length || !double.IsFinite(motion[f])))
            throw new Failure("Every selected frame needs a finite motion measurement");
        if (order.Length > 1) Sort(0,order.Length,2*BitOperations.Log2((uint)order.Length));
        return order;

        void Sort(int first,int end,int depth)
        {
            int n = end-first;
            if (n <= 256)
            {
                Network(motion,order.AsSpan(first,n));
                return;
            }
            if (depth == 0)
            {
                Array.Sort(order,first,n,Comparer<int>.Create((a,b) => motion[a].CompareTo(motion[b])));
                return;
            }
            int stride = (n-1)/4;
            Span<double> sample = stackalloc double[4];
            for (int i = 0; i < 4; i++) sample[i] = motion[order[first+(i+1)*stride]];
            sample.Sort();
            double pivot = sample[2];
            int low = first, high = end;
            bool larger = false;
            for (int i = 0; i < n%16; i++)
            {
                double value = motion[order[low]];
                if (value < pivot) low++;
                else
                {
                    larger |= value > pivot;
                    high--;
                    (order[low],order[high]) = (order[high],order[low]);
                }
            }
            int left = low+16,right = high-16;
            Span<int> saved = stackalloc int[32];
            order.AsSpan(low,16).CopyTo(saved);
            order.AsSpan(right,16).CopyTo(saved[16..]);
            Span<int> block = stackalloc int[16];
            while (left < right)
            {
                if (high-right < left-low)
                {
                    right -= 16;
                    order.AsSpan(right,16).CopyTo(block);
                }
                else
                {
                    order.AsSpan(left,16).CopyTo(block);
                    left += 16;
                }
                Partition(block);
            }
            Partition(saved);
            if (low > first) Sort(first,low,depth-1);
            if (larger) Sort(low,end,depth-1);

            void Partition(ReadOnlySpan<int> items)
            {
                foreach (int f in items)
                {
                    double value = motion[f];
                    if (value < pivot) order[low++] = f;
                    else
                    {
                        larger |= value > pivot;
                        order[--high] = f;
                    }
                }
            }
        }
    }

    static void Network(double[] motion,Span<int> frames)
    {
        int length = (int)BitOperations.RoundUpToPowerOf2((uint)frames.Length);
        Span<int> indices = stackalloc int[length];
        frames.CopyTo(indices);
        indices[frames.Length..].Fill(-1);
        for (int size = 2; size <= length; size *= 2)
            for (int step = size; step >= 2; step /= 2)
                for (int first = 0; first < length; first += step)
                    for (int i = 0; i < step/2; i++)
                    {
                        int a = first+i, b = first+(step == size ? step-1-i : step/2+i);
                        int x = indices[a], y = indices[b];
                        if (y >= 0 && (x < 0 || motion[x] > motion[y]))
                        {
                            indices[a] = y;
                            indices[b] = x;
                        }
                    }
        indices[..frames.Length].CopyTo(frames);
    }
}
