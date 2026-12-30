using System.Diagnostics;
using System.Text.RegularExpressions;

namespace Gia.Tests;

/// Run only the named tests from the original stand-alone utilities in a disposable local copy.
internal sealed class Workspace : IDisposable
{
    private readonly string root = Directory.CreateTempSubdirectory("gia-utility-").FullName;
    private static readonly string Tools = "/workspace/tools";
    private static readonly string Python = "/workspace/venv/bin/python3";

    private static readonly IReadOnlyDictionary<string,string> Known = new Dictionary<string,string>
    {
        ["move.py"]="e21b971de6f0dd3713ae37f3ea290cb19b74cce8372ae109ff61434a5c07ef2d",
        ["test_move.py"]="7bcc25f7eef0fa406c716e4f3a9db6b255f1a34ed4eb931907445a726fb0a3c8",
        ["unique_files.py"]="e05bdaeb7e25af6292dd879891398608cb40b4149b2b76247b1911923206ef4d",
        ["test_unique_files.py"]="f900da5cd415ec0aeb6e18c1859603fdefd7a423ec4a22ea03b49b5149a6d815",
        ["dedupe_media.py"]="d36ce24cc3895808e9df2598998fbc22c57f032439cafa6cde2fc971814cfb63",
        ["test_dedupe_media.py"]="0d7c9ea8b0ab6e977ab78202747628913dde9102373c0f87726dfd16f4b17f30",
        ["remove_duplicate_media.py"]="3ed711b2a32d44874a2d79dc0d671cac80d37bd7ca7d780b7c1d337e7a2206a9",
        ["test_remove_duplicate_media.py"]="01ac442b7db2551842058e6dbbd9f308c4a25c21cf0adb7271c2e60f869fb215",
        ["recall/recall.py"]="996f7c5189249e487b4045f5dab905b9ace968ab19d942885759efaf551c5a23",
        ["recall/build_codex_index.py"]="f8563555169bbb29212a9b5e4d7f38d5c49c61be77c8b5e6ae3c180ca6d4d748",
        ["recall/test_recall.py"]="06cf9639d4a030eebf1683604b92fe053e5fe81222a7080b335b33b95b9311cf",
        ["session-monitor/collect.py"]="392e0f11dbebc10bbec6188cce8b8dc0028c6a9be57e0d993f585c6abf8efdc4",
        ["session-monitor/server.py"]="26c037038262be25bdcd95e323d0917f2c935d379b7cf4a95c892c71b496b777",
        ["session-monitor/ticker.py"]="e8bc295478691c4eb4e4314a138b7db2a2f36eba61255753f1bc8b48987375d4",
        ["session-monitor/board.html"]="5af815c0df8a90cd2c22e321f025303d9b18d41cf672362eeb160114ffa372b3",
        ["session-monitor/test_collect.py"]="536e1e1e7f59e16f9619e09783630d460998c2a7c4416399c18281c9aa182418",
        ["session-monitor/test_server.py"]="21d535c8d6b685f523259ac31fd224dd0e52bbf1d0f29a3da829ad056de0e1a0",
        ["sculta-check/tests/test_sculta_check.py"]="73e93e8551e2dc0893a8c025bf9add3237000a6c6b2b1c5b4dbc149db3f13cf4",
        ["sculta-check/tests/run_tests.py"]="3e1fbc72d0d403cb4ee87017385d834d778c8f9cd315c01bee329d6d82d54b3b",
        ["sculta-check/tests/pytest_shim.py"]="eb48ab6be4e6fc18cb5dfe1b9e47aab99df16c305f67f650b5ceb3786655f1ce",
        ["sculta-check/sculta_check.py"]="1386008c130208185b8d0ab2cb5e18888069cc96e671dd17e94c38677205abdb",
        ["sculta/target/release/sculta"]="b3613303a0fc4d1dd7395f762e7522384072b90309050b0721a213a5b8d8a9af",
    };

    private string At(string path) => Files.Inside(root,path);

    public Workspace()
    {
        _ = Files.Inside(Program.Home,root);
        foreach (string dir in new[] { "home","tmp","proc","cache","config","data" }) Directory.CreateDirectory(At(dir));
    }

    public void Copy(params string[] names)
    {
        foreach (string name in names)
        {
            var path = Files.Inside(Tools,name);
            Assert.True(Files.Regular(path));
            string local = At(name);
            Directory.CreateDirectory(Path.GetDirectoryName(local)!);
            File.Copy(path,local);
            Assert.Equal(Known[name],Files.Sha(local));
            if (name is "session-monitor/collect.py" or "session-monitor/server.py" or "remove_duplicate_media.py" or "dedupe_media.py")
            {
                var source = File.ReadAllText(local).Replace("\"/proc","\""+At("proc"),StringComparison.Ordinal);
                if (name == "session-monitor/collect.py")
                {
                    source = Regex.Replace(source,@"(?ms)^def _secret_values\(\):.*?(?=^def redact\()","def _secret_values():\n    return []\n\n");
                    Assert.Contains("def _secret_values():\n    return []",source);
                }
                File.WriteAllText(local,source);
            }
        }
    }

    private string Run(string where,params string[] args)
    {
        var info = ProcessTool.Info(Python,["-B","-s",..args],At(where));
        info.Environment.Clear();
        foreach (var (name,value) in new Dictionary<string,string>
        {
            ["HOME"]=At("home"),["TMPDIR"]=At("tmp"),["PATH"]="/usr/bin:/bin",["LC_ALL"]="C.UTF-8",
            ["XDG_CACHE_HOME"]=At("cache"),["XDG_DATA_HOME"]=At("data"),["XDG_CONFIG_HOME"]=At("config"),
            ["PYTHONDONTWRITEBYTECODE"]="1",["PYTHONNOUSERSITE"]="1",["OPENBLAS_NUM_THREADS"]="1",["OMP_NUM_THREADS"]="1",
            ["GIT_CEILING_DIRECTORIES"]=At("tmp")+":"+root,["GIT_CONFIG_NOSYSTEM"]="1",["GIT_CONFIG_GLOBAL"]="/dev/null",
            ["GIT_ALLOW_PROTOCOL"]="",["GIT_TERMINAL_PROMPT"]="0",["SCULTA_BIN"]=At("sculta/target/release/sculta")
        }) info.Environment[name] = value;
        using var proc = Process.Start(info)!;
        proc.StandardInput.Close();
        var output = proc.StandardOutput.ReadToEndAsync();
        var errors = proc.StandardError.ReadToEndAsync();
        if (!proc.WaitForExit(90000))
        {
            proc.Kill(true);
            proc.WaitForExit();
            throw new TimeoutException("Workspace test timeout");
        }
        string result = output.GetAwaiter().GetResult()+errors.GetAwaiter().GetResult();
        Assert.True(proc.ExitCode == 0,result);
        return result;
    }

    public string Unit(string folder,params string[] tests)
    {
        var result = Run(folder,["-m","unittest","-v",..tests]);
        Assert.Contains($"Ran {tests.Length} test",result);
        Assert.EndsWith("OK",result.TrimEnd());
        foreach (var test in tests) Assert.Contains(test.Split('.')[^1]+" (",result);
        return result;
    }

    public string Geometry(params string[] tests)
    {
        Copy("sculta-check/tests/test_sculta_check.py","sculta-check/tests/run_tests.py","sculta-check/tests/pytest_shim.py",
            "sculta-check/sculta_check.py","sculta/target/release/sculta");
        var path = At("sculta-check/tests/run_tests.py");
        var filtered = Regex.Replace(File.ReadAllText(path),@"(?m)^TESTS = .*$",
            "TESTS = ["+string.Join(", ",tests.Select(test => "suite."+test))+"]");
        File.WriteAllText(path,filtered);
        string output = Run("sculta-check","tests/run_tests.py");
        foreach (var test in tests) Assert.Contains("PASS "+test,output);
        Assert.Contains($"{tests.Length}/{tests.Length} passed",output);
        return output;
    }

    public void Dispose() => Directory.Delete(root,true);
}
