namespace Gia;

/// Use matching blocks in the same order as the original source similarity check.
internal static class Similarity
{
    internal static double Ratio(string a,string b)
    {
        int size = a.Length+b.Length;
        if (2*Math.Min(a.Length,b.Length) < .95*size || size == 0) return 0;
        return 2d*Blocks(a.ToCharArray(),b.ToCharArray(),true).Sum(block=>block.Size)/size;
    }

    /// Return increasing common subsequences for a unified diff or a duplicate-source check.
    internal static (int A,int B,int Size)[] Blocks<T>(IReadOnlyList<T> a,IReadOnlyList<T> b,bool close=false) where T:notnull
    {
        var places = b.Index().GroupBy(pair => pair.Item).ToDictionary(g => g.Key,g => g.Select(p => p.Index).ToArray());
        if (close)
        {
            var remaining = places.ToDictionary(p => p.Key,p => p.Value.Length);
            int common = 0;
            foreach (T token in a)
                if (remaining.TryGetValue(token,out int left) && left > 0)
                {
                    common++;
                    remaining[token]--;
                }
            if (2*common < .95*(a.Count+b.Count)) return [];
        }
        if (b.Count >= 200)
            foreach (T frequent in places.Keys.Where(c => places[c].Length > b.Count/100+1).ToArray())
                places.Remove(frequent);
        var stack = new Stack<(int A,int EndA,int B,int EndB)>();
        stack.Push((0,a.Count,0,b.Count));
        var matched = new List<(int A,int B,int Size)>();
        while (stack.TryPop(out var window))
        {
            int first = window.A, second = window.B, length = 0;
            var prev = new Dictionary<int,int>();
            var next = new Dictionary<int,int>();
            for (int i=window.A; i<window.EndA; i++)
            {
                next.Clear();
                if (places.TryGetValue(a[i],out var indices))
                    foreach (int j in indices)
                    {
                        if (j < window.B) continue;
                        if (j >= window.EndB) break;
                        int sizeHere = next[j] = prev.GetValueOrDefault(j-1)+1;
                        if (sizeHere > length) (first,second,length) = (i-sizeHere+1,j-sizeHere+1,sizeHere);
                    }
                (prev,next) = (next,prev);
            }
            while (first > window.A && second > window.B && a[first-1].Equals(b[second-1])) { first--; second--; length++; }
            while (first+length < window.EndA && second+length < window.EndB && a[first+length].Equals(b[second+length])) length++;
            if (length == 0) continue;
            matched.Add((first,second,length));
            if (first > window.A && second > window.B) stack.Push((window.A,first,window.B,second));
            if (first+length < window.EndA && second+length < window.EndB)
                stack.Push((first+length,window.EndA,second+length,window.EndB));
        }
        return matched.OrderBy(m=>m.A).ToArray();
    }
}
