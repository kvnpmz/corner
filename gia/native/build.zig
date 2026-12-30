const std = @import("std");

pub fn build(b: *std.Build) void {
    const lib = b.addLibrary(.{
        .name = "gia_native",
        .linkage = .dynamic,
        .root_module = b.createModule(.{
            .root_source_file = b.path("packed.zig"),
            .target = b.standardTargetOptions(.{}),
            .optimize = b.standardOptimizeOption(.{}),
        }),
    });
    b.installArtifact(lib);
}
