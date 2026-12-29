using System.Numerics;
using System.Runtime.InteropServices;

namespace Gia;

/// The MT19937 integer stream and sample selection used for historical permutation tests.
internal sealed class BatchDice
{
    const int Count=624;
    readonly uint[] state=new uint[Count];
    int next=Count;

    public BatchDice(ulong seed)
    {
        uint[] keys=seed>uint.MaxValue ? [(uint)seed,(uint)(seed>>32)] : [(uint)seed];
        state[0]=19650218;
        for (int i=1;i<Count;++i) state[i]=1812433253*Mix(state[i-1])+(uint)i;
        int cursor=1;
        void Step()
        {
            if (++cursor==Count) { state[0]=state[^1]; cursor=1; }
        }
        for (int i=0;i<Count;++i)
        {
            int j=i%keys.Length;
            state[cursor]=(state[cursor]^Mix(state[cursor-1])*1664525)+keys[j]+(uint)j;
            Step();
        }
        for (int i=1;i<Count;++i)
        {
            state[cursor]=(state[cursor]^Mix(state[cursor-1])*1566083941)-(uint)cursor;
            Step();
        }
        state[0]=0x80000000;
    }

    static uint Mix(uint x) => x^(x>>30);

    uint Draw()
    {
        if (next==Count)
        {
            for (int i=0;i<Count;++i)
            {
                uint x=(state[i]&0x80000000)|(state[(i+1)%Count]&0x7fffffff);
                state[i]=state[(i+397)%Count]^(x>>1)^((x&1)==0 ? 0 : 0x9908b0df);
            }
            next=0;
        }
        uint y=state[next++];
        y^=y>>11;
        y^=(y<<7)&0x9d2c5680;
        y^=(y<<15)&0xefc60000;
        return y^(y>>18);
    }

    int Below(int n)
    {
        int shift=BitOperations.LeadingZeroCount((uint)n);
        uint x;
        do { x=Draw()>>shift; } while (x>=n);
        return (int)x;
    }

    public void Sample(bool[] chosen,int[] pool,int k)
    {
        int n=chosen.Length;
        int extra=k<=5 ? 0 : 1;
        while (extra!=0 && extra<k*3) extra*=4;
        Array.Clear(chosen);
        if (n<=21+extra)
        {
            for (int i=0;i<n;++i) pool[i]=i;
            for (int i=0;i<k;++i)
            {
                int index=Below(n-i);
                chosen[pool[index]]=true;
                pool[index]=pool[n-i-1];
            }
        }
        else
            for (int i=0;i<k;++i)
            {
                int item;
                do { item=Below(n); } while (chosen[item]);
                chosen[item]=true;
            }
    }
}

public sealed partial class BatchLearn
{
    [LibraryImport("libm.so.6",EntryPoint="erfc")]
    private static partial double Erfc(double x);

    sealed class Permutation(int[] parts,int count)
    {
        public readonly int[] Parts=parts;
        public readonly int Count=count;
        public readonly bool[] Chosen=new bool[parts.Length];
        public readonly int[] Pool=new int[parts.Length];
        public readonly List<(int A,int B,double Win)> Pairs=[];
    }

    /// Shuffle only within posting days, seeding the draws from the eligible pairs.
    public static double Luck(Dictionary<int,BatchReading> entries,Dictionary<int,int> days,int[] yes,int[] no,double won,int pairs,int tries)
    {
        var groups=yes.Concat(no).Distinct().Order().Where(entries.ContainsKey).GroupBy(n=>days[n])
            .Select(g=>new Permutation(g.ToArray(),g.Count(yes.Contains))).Where(g=>g.Count>0 && g.Count<g.Parts.Length).ToArray();
        if (groups.Length==0 || pairs==0) return 1;
        double spread=Math.Sqrt(groups.Sum(g=>(double)g.Count*(g.Parts.Length-g.Count)*(g.Parts.Length+1)/12));
        double rough=Erfc(Math.Abs(won-pairs/2d)/spread/Math.Sqrt(2));
        if (pairs>300 || rough>.4) return rough;
        List<string> text=[];
        foreach (var g in groups)
            for (int i=0;i<g.Parts.Length;++i)
                for (int j=0;j<g.Parts.Length;++j)
                {
                    int a=g.Parts[i],b=g.Parts[j];
                    if (a==b || !BatchResults.Fair(entries[a],entries[b])) continue;
                    double gap=entries[a].Value-entries[b].Value;
                    double win=gap>0 ? 1 : gap==0 ? .5 : 0;
                    g.Pairs.Add((i,j,win));
                    text.Add(FormattableString.Invariant($"\"(({a}, {b}), {win})\""));
                }
        string key="["+string.Join(", ",text.Order(StringComparer.Ordinal))+"]";
        var dice=new BatchDice(Convert.ToUInt64(Files.Digest(key)[..12],16));
        double target=Math.Abs(won/pairs-.5)-1e-9;
        int extreme=0;
        for (int trial=0;trial<tries;++trial)
        {
            int p=0;
            double w=0;
            foreach (var g in groups)
            {
                dice.Sample(g.Chosen,g.Pool,g.Count);
                foreach (var (a,b,win) in g.Pairs)
                    if (g.Chosen[a] && !g.Chosen[b]) { p++; w+=win; }
            }
            if (p==0 || Math.Abs(w/p-.5)>=target) ++extreme;
        }
        return (extreme+1d)/(tries+1);
    }
}
