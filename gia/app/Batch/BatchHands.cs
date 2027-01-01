using static Gia.BatchPlans;

namespace Gia;

/// Run the one chat that takes a film of a ten-film batch to review. Keep its log private.
public sealed partial class BatchHands(BatchStore store,int part)
{
    public const int Busy=75;
    readonly BatchServices services=new(store);
    readonly BatchPlans plans=new(store);
    readonly string number=part>0 ? part.ToString() : throw Failure.Usage("Give a positive film number.");
    string Title => $"{store.Name} Part {part}";
    string Home => store.PathAt("hands_off","part"+number);
    string At(string name) => store.PathAt(Home,name);

    void HandBack()
    {
        string folder=store.Context.PathTo("films",number);
        if (Directory.Exists(folder)) Files.Own(folder,store.Root);
        foreach (var path in new[]{plans.Script(part),plans.Brief(part)})
            if (BatchStore.Existing(path)!=null) Files.Own(path,store.Root);
    }

    void CheckRelease()
    {
        if (BatchFilm.Master(store.Context,part)!=null || new BatchRecords(store).Load(part)?.O("film").S("state")=="released")
            throw new Failure($"Part {part} has already been released. No batch chat started.");
    }
}
