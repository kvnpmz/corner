using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// One production client and the model passed to it for a single attempt.
internal sealed record ProductionChat(string Provider,string Model)
{
    internal static readonly ProductionChat Astra=new("codex-acp","gpt-6.3-astra");

    public static ProductionChat Current(Context ctx) => Checked(
        ctx.Settings.Text("batch.production_provider",Astra.Provider),
        ctx.Settings.Text("batch.production_model",Astra.Model));

    public static ProductionChat? Read(JsonObject record)
    {
        if (!record.ContainsKey("provider") && !record.ContainsKey("model")) return null;
        if (!record["provider"].IsString() || !record["model"].IsString())
            throw Failure.Refuse("Incomplete saved production provider and model. Restore the batch budget.");
        return Checked(record.S("provider"),record.S("model"));
    }

    public static ProductionChat Checked(string provider,string model)
    {
        static bool Valid(string text)=>text.Length>0 && !text.StartsWith('-') &&
            !text.Any(c=>char.IsWhiteSpace(c) || char.IsControl(c));
        if (!Valid(provider) || !Valid(model)) throw Failure.Refuse("Invalid production provider or model.");
        return new(provider,model);
    }

    public void Stamp(JsonObject attempt)
    {
        attempt["provider"]=Provider;
        attempt["model"]=Model;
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
