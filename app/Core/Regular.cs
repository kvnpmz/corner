using System.Runtime.InteropServices;

namespace Gia;

public static partial class Files
{
    [StructLayout(LayoutKind.Explicit, Size = 256)]
    private struct StatxInfo
    {
        [FieldOffset(0)] public uint Mask;
        [FieldOffset(16)] public uint Links;
        [FieldOffset(20)] public uint User;
        [FieldOffset(24)] public uint Group;
        [FieldOffset(28)] public ushort Mode;
    }

    [LibraryImport("libc", EntryPoint = "statx", StringMarshalling = StringMarshalling.Utf8)]
    private static partial int Statx(int directory,string path,int flags,uint mask,out StatxInfo info);

    [LibraryImport("libc", EntryPoint="geteuid")]
    private static partial uint EffectiveUser();

    [LibraryImport("libc", EntryPoint="lchown", StringMarshalling=StringMarshalling.Utf8,SetLastError=true)]
    private static partial int Give(string path,uint user,uint group);

    /// Require a single link for a file that an author can replace.
    public static bool Singular(string path) => Regular(path) && (!OperatingSystem.IsLinux() ||
        Statx(-100,path,0x100,4,out var info) == 0 && (info.Mask&4) == 4 && info.Links == 1);

    /// Hand a new local file back to the owner of the project folder that received it.
    public static void Own(string path,string parent)
    {
        if (!OperatingSystem.IsLinux() || EffectiveUser() != 0) return;
        path = Inside(Gia.Program.Home,Path.GetFullPath(path));
        parent = Inside(Gia.Program.Home,Path.GetFullPath(parent));
        if (Statx(-100,parent,0x100,24,out var info) != 0 || (info.Mask&24) != 24)
            throw new Failure("Unable to find the owner of " + parent);
        if ((info.User != 0 || info.Group != 0) && Give(path,info.User,info.Group) != 0)
            throw new Failure($"Unable to hand back {path} ({Marshal.GetLastPInvokeError()})");
    }

    /// Reject linked parents and special files before opening local evidence or sending it to another program.
    public static bool Regular(string path)
    {
        if (!File.Exists(path) || path.Split(Path.DirectorySeparatorChar,Path.AltDirectorySeparatorChar).Contains(".."))
            return false;
        try
        {
            var file = new FileInfo(path);
            if ((file.Attributes & (FileAttributes.Directory | FileAttributes.ReparsePoint | FileAttributes.Device)) != 0)
                return false;
            for (var dir = file.Directory; dir != null; dir = dir.Parent)
                if ((dir.Attributes & FileAttributes.ReparsePoint) != 0) return false;
            if (!OperatingSystem.IsLinux()) return true;
            const int currentDirectory = -100, noFollow = 0x100, type = 1, typeMask = 0xf000, regularFile = 0x8000;
            return Statx(currentDirectory,file.FullName,noFollow,type,out var result) == 0 &&
                   (result.Mask & type) != 0 && (result.Mode & typeMask) == regularFile;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException) { return false; }
    }
}
