using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// A ten-film run owns its model choice, including retries and owner revisions.
internal sealed record ProductionChat(string Provider,string Model)
{
    // Keep the original choice for batches saved before the budget carried a profile.
    static readonly ProductionChat Legacy=new("codex-acp","gpt-6.3-astra");

    public static ProductionChat Current(Context ctx) => Checked(
        ctx.Settings.Text("batch.production_provider",Legacy.Provider),
        ctx.Settings.Text("batch.production_model",Legacy.Model));

    public static ProductionChat Saved(JsonObject budget)
    {
        if (!budget.ContainsKey("provider") && !budget.ContainsKey("model")) return Legacy;
        if (!budget["provider"].IsString() || !budget["model"].IsString())
            throw Failure.Refuse("Incomplete saved production provider and model. Restore the batch budget.");
        return Checked(budget.S("provider"),budget.S("model"));
    }

    static ProductionChat Checked(string provider,string model)
    {
        static bool Valid(string text)=>text.Length>0 && !text.StartsWith('-') &&
            !text.Any(c=>char.IsWhiteSpace(c) || char.IsControl(c));
        if (!Valid(provider) || !Valid(model)) throw Failure.Refuse("Invalid production provider or model.");
        return new(provider,model);
    }

    public ProcessStartInfo Start(BatchServices services,string title,string text) =>
        services.Chat.Start(services.Context,Provider,Model,title,text);
}

/// Choose the unattended chat client separately from its writing and planning prompts.
public interface IBatchChat
{
    string Program(Context ctx);
    ProcessStartInfo Start(Context ctx,string provider,string model,string title,string text);
}

public sealed class GooseChat : IBatchChat
{
    public string Program(Context ctx) => ctx.Settings.Text("batch.goose","goose");

    public ProcessStartInfo Start(Context ctx,string provider,string model,string title,string text)
    {
        var info=ProcessTool.Info(Program(ctx),["run","--provider",provider,"--model",model,"--name",title,"-q","-t",text],ctx.Root);
        BatchServices.ServiceContext(ctx,info);
        info.Environment[ReleaseAuthority.Worker]="1";
        if (provider=="claude-acp") info.Environment["CLAUDE_CODE_DISABLE_AUTO_MEMORY"]="1";
        return info;
    }
}
