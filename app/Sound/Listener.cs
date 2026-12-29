namespace Gia;

public sealed record HeardWord(string Text, double Start, double End);
public sealed record Transcript(string Text, HeardWord[] Words);

public interface IListener : IDisposable
{
    string Backend { get; }
    string Identity => Backend;
    Transcript Hear(float[] mono48000);
}
