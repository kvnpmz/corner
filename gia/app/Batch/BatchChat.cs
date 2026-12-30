using System.Diagnostics;

namespace Gia;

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
        if (provider=="claude-acp" || text.StartsWith("Describe ")) info.Environment["CLAUDE_CODE_DISABLE_AUTO_MEMORY"]="1";
        return info;
    }
}
