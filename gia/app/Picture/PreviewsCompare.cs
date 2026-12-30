using System.Security.Cryptography;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Previews
{
    public static Dictionary<string,JsonObject> Shots(JsonObject board)
    {
        int end = 0;
        var table = new Dictionary<string,JsonObject>();
        if (board["shots"] is JsonArray shots)
            foreach (var row in shots)
            {
                if (row is not JsonObject shot || !shot["id"].IsString() || shot.S("id").Length == 0
                    || !table.TryAdd(shot.S("id"),shot) || !shot["start"].IsInt() || shot.I("start") != end
                    || !shot["end"].IsInt() || shot.I("end") <= end)
                    throw Failure.Refuse("expected unique shot IDs and contiguous [start,end) frames");
                end = shot.I("end");
            }
        if (table.Count == 0 || !board["frames"].IsInt() || board.I("frames") != end)
            throw Failure.Refuse("board must cover the entire movie");
        return table;
    }

    /// Publish a sheet atomically. An existing file is accepted only if the bytes match.
    public static bool SaveReview(string path, byte[] data)
    {
        string folder = Path.GetDirectoryName(Path.GetFullPath(path))!;
        Directory.CreateDirectory(folder);
        string temp = Path.Combine(folder,"."+Guid.NewGuid().ToString("N"));
        try
        {
            File.WriteAllBytes(temp,data);
            try { File.Move(temp,path,false); }
            catch (IOException) when (File.Exists(path) || new FileInfo(path).LinkTarget != null)
            {
                if (new FileInfo(path).LinkTarget != null || !File.ReadAllBytes(path).AsSpan().SequenceEqual(data))
                    throw Failure.Refuse($"different file at {path}, preserving it");
                return true;
            }
            return false;
        }
        finally { File.Delete(temp); }
    }

    /// Find the latest archived version with different movie bytes.
    public static string? Earlier(string output, string sha, string? skip = null)
    {
        string folder = Files.Inside(output,"versions");
        if (!Directory.Exists(folder)) return null;
        return Directory.EnumerateFiles(folder,"*.mp4").Where(p => p != skip)
            .Select(p => Files.Inside(folder,p)).OrderByDescending(File.GetLastWriteTimeUtc)
            .ThenByDescending(p => p,StringComparer.Ordinal).FirstOrDefault(p => Files.Sha(p) != sha);
    }

    private static (string Raw, bool Reused) FrameHash(string path, string sha, string cache)
    {
        string[] options = ["-map","0:v:0","-map","0:a:0?","-fps_mode:v","passthrough","-threads:v","1",
            "-c:v","rawvideo","-c:a","pcm_s32le","-f","framehash","-hash","murmur3","-"];
        var tool = (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator)
            .Select(folder => Path.Combine(folder,"ffmpeg")).FirstOrDefault(File.Exists)
            ?? throw new Failure("movie comparison requires ffmpeg");
        byte[] key = SHA256.HashData(Directed.Encode(new object[] { sha,Files.Sha(tool),options }));
        var dest = Files.Inside(cache,Convert.ToHexStringLower(key)+".hashes");
        try
        {
            if (File.Exists(dest))
            {
                byte[] data = File.ReadAllBytes(dest);
                if (data.Length >= 32)
                {
                    byte[] saved = data[..32];
                    key.CopyTo(data,0);
                    if (SHA256.HashData(data).AsSpan().SequenceEqual(saved)) return (Encoding.UTF8.GetString(data,32,data.Length-32),true);
                }
            }
        }
        catch (IOException) { }
        var result = ProcessTool.Run(tool,["-v","error","-nostdin","-xerror","-threads","2","-filter_threads","1",
            "-protocol_whitelist","file","-i",path,..options],seconds:220);
        if (result.Code != 0)
        {
            string error = result.Stderr.Trim();
            throw new Failure("ffmpeg: "+error[Math.Max(0,error.Length-250)..]);
        }
        if (Files.Sha(path) != sha) throw Failure.Refuse("movie changed during decode, retry");
        try
        {
            Directory.CreateDirectory(cache);
            string temp = Path.Combine(cache,"."+Guid.NewGuid().ToString("N"));
            try
            {
                byte[] bytes = [..key,..Encoding.UTF8.GetBytes(result.Stdout)];
                SHA256.HashData(bytes).CopyTo(bytes,0);
                File.WriteAllBytes(temp,bytes);
                File.Move(temp,dest,true);
            }
            finally { File.Delete(temp); }
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
        return (result.Stdout,false);
    }

    private static (List<string> Info, List<string> Video, string? Audio) DecodeHashes(string raw)
    {
        var info = new List<string>();
        var video = new List<string>();
        using var audio = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        bool found = false;
        foreach (var line in raw.Split('\n',StringSplitOptions.RemoveEmptyEntries))
        {
            bool Starts(string prefix) => line.StartsWith(prefix,StringComparison.Ordinal);
            if (Starts("0,")) video.Add(line);
            else if (Starts("#tb 0:") || Starts("#dimensions 0:") || Starts("#sar 0:")) info.Add(line);
            else if (Starts("1,") || Starts("#tb 1:") || Starts("#sample_rate 1:") || Starts("#channel_layout_name 1:"))
            {
                found |= Starts("1,");
                audio.AppendData(Encoding.UTF8.GetBytes(line));
            }
        }
        if (video.Count == 0) throw new Failure("no decoded video frames");
        return (info,video,found ? Convert.ToHexStringLower(audio.GetHashAndReset()) : null);
    }

    /// Compare decoded streams and map adjacent changed ranges to the current edit.
    public static JsonObject Compare(string currentHashes, string previousHashes, IReadOnlyDictionary<string,JsonObject> table, int count)
    {
        var (oldInfo,old,oldAudio) = DecodeHashes(previousHashes);
        var (info,current,audio) = DecodeHashes(currentHashes);
        if (current.Count != count) throw new Failure("decoded frame count differs from the board");
        var ranges = new List<int[]>();
        bool all = !info.SequenceEqual(oldInfo);
        int changed = 0;
        for (int i = 0; i < count; i++)
        {
            if (!all && i < old.Count && current[i] == old[i]) continue;
            changed++;
            if (ranges.Count != 0 && ranges[^1][1] == i) ranges[^1][1]++;
            else ranges.Add([i,i+1]);
        }
        string[] ids = [..table.Where(t => ranges.Any(r => t.Value.I("start") < r[1] && t.Value.I("end") > r[0])).Select(t => t.Key)];
        return Data.Object(new { previous_frames = old.Count, removed_tail = Math.Max(0,old.Count-count),
            changed_frames = changed,ranges,changed_shots = ids,audio_changed = audio != oldAudio });
    }

    public static JsonObject Changes(string path, string sha, string previous, string previousSha,
                                     IReadOnlyDictionary<string,JsonObject> table, int count, string cache)
    {
        var (old,oldHit) = FrameHash(previous,previousSha,cache);
        var (now,nowHit) = FrameHash(path,sha,cache);
        var answer = Compare(now,old,table,count);
        answer["hash_lists_reused"] = (oldHit ? 1 : 0)+(nowHit ? 1 : 0);
        return answer;
    }
}
