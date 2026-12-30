using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    /// Pass a live pose, including fitted joints and custom fields, for one check.
    public JsonNode? CallPose(string module, string hook, string key, Pose pose) =>
        Work(null, () => lua.Call(Drawing,"call_pose",module,hook,key,pose.Frame,Register(pose)));
}
