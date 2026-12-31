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
        [FieldOffset(32)] public ulong Inode;
        [FieldOffset(40)] public long Bytes;
        [FieldOffset(48)] public long Blocks;
        [FieldOffset(112)] public long Seconds;
        [FieldOffset(120)] public uint Nanoseconds;
        [FieldOffset(128)] public uint Major;
        [FieldOffset(132)] public uint Minor;
        [FieldOffset(136)] public ulong Device;
    }

    [LibraryImport("libc", EntryPoint = "statx", StringMarshalling = StringMarshalling.Utf8)]
    private static partial int Statx(int directory,string path,int flags,uint mask,out StatxInfo info);

    [LibraryImport("libc", EntryPoint="geteuid")]
    private static partial uint EffectiveUser();

    [LibraryImport("libc", EntryPoint="lchown", StringMarshalling=StringMarshalling.Utf8,SetLastError=true)]
    private static partial int Give(string path,uint user,uint group);

    static bool Identity(string path,out StatxInfo info) =>
        Statx(-100,path,0x100,0x100,out info) == 0 && (info.Mask&0x100) != 0;

    internal static (ulong device,ulong inode,long bytes,long allocated,uint links,int type)? Space(string path) =>
        OperatingSystem.IsLinux() && Statx(-100,path,0x100,0x705,out var i)==0 && (i.Mask&0x705)==0x705
            ? (i.Device,i.Inode,i.Bytes,512*i.Blocks,i.Links,i.Mode&0xf000) : null;

    internal static bool OpenElsewhere(string path)
    {
        if (!Identity(path,out var file)) return true;
        foreach (var dir in Directory.EnumerateDirectories("/proc"))
        {
            if (!int.TryParse(Path.GetFileName(dir),out _)) continue;
            try
            {
                foreach (string fd in Directory.EnumerateFileSystemEntries(dir+"/fd"))
                    if (Statx(-100,fd,0,0x100,out var target)==0 && target.Device==file.Device && target.Inode==file.Inode)
                        return true;
            }
            catch (DirectoryNotFoundException) { }
            catch (UnauthorizedAccessException) { return true; }
        }
        return false;
    }

    internal static bool NullDevice(string path) => OperatingSystem.IsLinux() &&
        Statx(-100,path,0x100,1,out var info)==0 && (info.Mask&1)!=0 &&
        (info.Mode&0xf000)==0x2000 && info.Major==1 && info.Minor==3;

    /// Measure changes to a rehearsal output at the resolution of the filesystem.
    public static long Modified(string path)
    {
        if (!OperatingSystem.IsLinux()) return checked((File.GetLastWriteTimeUtc(path).Ticks-DateTime.UnixEpoch.Ticks)*100);
        if (Statx(-100,path,0x100,0x40,out var info)!=0 || (info.Mask&0x40)==0)
            throw Failure.Missing("Cannot measure the modification time of "+path);
        return checked(info.Seconds*1_000_000_000+info.Nanoseconds);
    }

    /// Check that both names are on a common filesystem before creating a hard link.
    public static bool SameDevice(string first,string second) => OperatingSystem.IsLinux() &&
        Identity(first,out var a) && Identity(second,out var b) && a.Device == b.Device;

    /// Distinguish a partially moved file from a different file with identical contents.
    public static bool SameFile(string first,string second) => OperatingSystem.IsLinux() &&
        Identity(first,out var a) && Identity(second,out var b) && a.Device == b.Device && a.Inode == b.Inode;

    /// Retain an inherited lock only when its open descriptor still identifies the expected local file.
    public static bool SameDescriptor(int fd,string path) => OperatingSystem.IsLinux() && fd >= 0 &&
        Statx(fd,"",0x1000,0x100,out var a) == 0 && (a.Mask&0x100) != 0 && Identity(path,out var b) &&
        a.Device == b.Device && a.Inode == b.Inode;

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
