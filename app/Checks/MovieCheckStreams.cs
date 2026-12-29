using System.Buffers.Binary;
using System.Globalization;
using System.Numerics;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class MovieCheck
{
    /// Walk the MP4 top-level boxes, respecting extended lengths and stopping at the first media packet.
    public static bool Faststart(string path)
    {
        using var file = File.OpenRead(Ratchet.Local(path));
        Span<byte> header = stackalloc byte[8];
        long position = 0;
        while (position <= file.Length-8)
        {
            file.Position = position;
            file.ReadExactly(header);
            ulong length = BinaryPrimitives.ReadUInt32BigEndian(header);
            bool data = header[4..].SequenceEqual("mdat"u8), movie = header[4..].SequenceEqual("moov"u8);
            if (length == 1)
            {
                if (position > file.Length-16) return false;
                file.ReadExactly(header);
                length = BinaryPrimitives.ReadUInt64BigEndian(header);
            }
            if (data || length < 8 || length > (ulong)(file.Length-position)) return false;
            if (movie) return true;
            position += (long)length;
        }
        return false;
    }

    static void Expected(JsonObject stream,object fields)
    {
        foreach (var (key,value) in Data.Object(fields))
            Need(JsonNode.DeepEquals(stream[key],value),$"{key} expected {value}, got {stream[key]?.ToString() ?? "None"}");
    }

    /// Test each presentation timestamp as a rational number, without rounding it to seconds.
    public static void Clock(string timeBase,JsonArray frames,int count)
    {
        Need(frames.Count == count,"Unexpected decoded frame count");
        string[] parts = timeBase.Split('/');
        if (parts.Length != 2 || !int.TryParse(parts[0],out int top) || !int.TryParse(parts[1],out int bottom)
            || top <= 0 || bottom <= 0) throw new Failure("Invalid video time base");
        Int128 worst = 0;
        for (int f = 0; f < count; f++)
        {
            if (!long.TryParse(frames[f]?["pts"]?.ToString(),out long pts)) throw new Failure($"Missing timestamp at frame {f}");
            worst = Int128.Max(worst,Int128.Abs((Int128)pts*top*Sound.Fps-(Int128)f*bottom));
        }
        if (worst == 0) return;
        long denominator = (long)bottom*Sound.Fps;
        long divisor = (long)BigInteger.GreatestCommonDivisor((long)(worst%denominator),denominator);
        string remainder = denominator == divisor ? "" : $"/{denominator/divisor}";
        throw new Failure($"Video presentation clock error {worst/divisor}{remainder} s");
    }

    /// Probe the actual file and bind the result to its size, path and fingerprint.
    internal static JsonObject Streams(MovieCheckInput input)
    {
        JsonObject Probe(params string[] options) => JsonNode.Parse(Encode.Invoke("ffprobe",
            ["-v","error","-of","json","-threads","2","-protocol_whitelist","file",..options,input.Path],input.Cancel)).Obj();
        var info = Probe("-show_format","-show_streams");
        Files.Save(input.Output("streams.json"),info);
        var streams = info.A("streams");
        Need(streams.Count == 2,"Expected one video and one audio stream");
        var video = streams[0].Obj();
        var audio = streams[1].Obj();
        int width = input.Draft ? 360 : 720, height = width*16/9;
        Expected(video,new
        {
            codec_name = "h264",profile = "High",width,height,pix_fmt = "yuv420p",color_range = "tv",
            color_space = "bt709",color_transfer = "bt709",color_primaries = "bt709",
            r_frame_rate = "30/1",avg_frame_rate = "30/1",nb_frames = input.Count.ToString(CultureInfo.InvariantCulture),start_pts = 0
        });
        Expected(audio,new { codec_name = "aac",profile = "LC",sample_rate = "48000",channels = 2,channel_layout = "stereo",start_pts = 0 });
        double seconds = input.Count/(double)Sound.Fps;
        double[] durations = [..new[] { video,audio,info.O("format") }.Select(stream =>
            double.TryParse(stream.S("duration"),NumberStyles.Float,CultureInfo.InvariantCulture,out double value) ? value : double.NaN)];
        Need(durations.All(d => Math.Abs(d-seconds) < .002),$"Durations [{string.Join(", ",durations)}] vs {seconds}");
        Clock(video.S("time_base"),Probe("-select_streams","v:0","-show_entries","frame=pts").A("frames"),input.Count);
        Need(Faststart(input.Path),"moov does not precede mdat");
        Need(int.TryParse(audio.S("bit_rate"),out int bps),"Missing audio bit rate");
        return Data.Object(new
        {
            file = input.Name,sha256 = Files.Sha(input.Path),bytes = new FileInfo(input.Path).Length,faststart = true,
            frames = input.Count,duration_seconds = seconds,
            track_seconds = new { video = durations[0],audio = durations[1],file = durations[2] },
            video = $"{width}x{height} 30/1 H.264 High yuv420p BT.709",video_max_timestamp_error_s = 0.0,
            audio = "AAC-LC stereo 48000",audio_bps = bps
        });
    }

    public static string[] LevelIssues(double loudness,double peak) => [..Mixer.LevelIssues(loudness,peak)];

    /// Hash all decoded full-resolution YUV frames and measure the encoded track in the same pass.
    internal static (string[] Hashes,JsonObject Audio) Decode(MovieCheckInput input)
    {
        string log = "";
        byte[] output = Encode.Invoke("ffmpeg",["-nostdin","-hide_banner","-nostats","-xerror","-threads","3",
            "-filter_threads","1","-protocol_whitelist","file","-i",input.Path,
            "-map","0:v:0","-fps_mode","passthrough","-f","framehash","-hash","murmur3","-",
            "-map","0:a:0","-af","ebur128=peak=true:framelog=verbose","-f","null","-"],input.Cancel,stderr:s => log = s);
        string text = Encoding.UTF8.GetString(output);
        Files.Write(input.Output("framehash.txt"),text);
        var hashes = text.Split('\n',StringSplitOptions.RemoveEmptyEntries).Where(s => s[0] != '#')
            .Select(s => s[(s.LastIndexOf(',')+1)..].Trim()).ToArray();
        Need(hashes.Length == input.Count,"Incomplete full-resolution decode");
        int marker = log.LastIndexOf("Summary:",StringComparison.Ordinal);
        string summary = marker < 0 ? log : log[(marker+8)..];
        Files.Write(input.Output("loudness.txt"),summary);
        Need(marker >= 0,"Missing FFmpeg loudness summary, inspect loudness.txt");
        var (loudness,peak) = Mixer.LoudnessSummary(summary);
        return (hashes,Data.Object(new { full_decode = "pass",integrated_LUFS = loudness,true_peak_dBTP = peak }));
    }
}
