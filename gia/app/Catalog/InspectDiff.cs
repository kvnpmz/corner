namespace Gia;

internal static class InspectDiff
{
    static string Range(int start,int length) => length switch
    {
        0=>start+",0",
        1=>(start+1).ToString(),
        _=>(start+1)+","+length
    };

    /// Show each changed group with two unchanged lines on either side.
    public static string[] Lines(string oldName,string[] before,string newName,string[] after)
    {
        if(before.SequenceEqual(after)) return ["No line changes"];
        var result=new List<string> { "--- "+oldName,"+++ "+newName };
        var hunk=new List<string>();
        int row=0,col=0,first=0,second=0;
        void Finish()
        {
            if(hunk.Count==0) return;
            result.Add($"@@ -{Range(first,row-first)} +{Range(second,col-second)} @@");
            result.AddRange(hunk);
            hunk.Clear();
        }
        foreach(var (a,b,length) in Similarity.Blocks(before,after).Append((before.Length,after.Length,0)))
        {
            while(row<a) hunk.Add("-"+before[row++]);
            while(col<b) hunk.Add("+"+after[col++]);
            bool end=a+length==before.Length && b+length==after.Length;
            if(hunk.Count>0)
            {
                int keep=length>4 || end ? Math.Min(2,length) : length;
                for(int i=0;i<keep;i++) hunk.Add(" "+before[row++]);
                col+=keep;
                if(length>4 || end) Finish();
            }
            if(hunk.Count==0 && !end)
            {
                int keep=Math.Min(2,length);
                first=a+length-keep;
                second=b+length-keep;
                for(int i=0;i<keep;i++) hunk.Add(" "+before[first+i]);
            }
            row=a+length;
            col=b+length;
        }
        Finish();
        return result.ToArray();
    }
}
