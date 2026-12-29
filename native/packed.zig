const Vec = extern struct {
    x: f64,
    y: f64,
    z: f64,

    fn unit(a: Vec) Vec {
        const d = @sqrt(a.x * a.x + a.y * a.y + a.z * a.z) + 1.0e-12;
        return .{ .x = a.x / d, .y = a.y / d, .z = a.z / d };
    }

    fn sub(a: Vec, b: Vec) Vec {
        return .{ .x = a.x - b.x, .y = a.y - b.y, .z = a.z - b.z };
    }

    fn cross(a: Vec, b: Vec) Vec {
        return .{
            .x = a.y * b.z - a.z * b.y,
            .y = a.z * b.x - a.x * b.z,
            .z = a.x * b.y - a.y * b.x,
        };
    }

    fn dot(a: Vec, b: Vec) f64 {
        return @mulAdd(f64, a.z, b.z, @mulAdd(f64, a.y, b.y, a.x * b.x));
    }
};

/// Expand indexed triangles into twelve floats per corner, in drawing order.
export fn triangles(
    n: usize,
    count: usize,
    points: [*]const Vec,
    indices: [*]const u64,
    uv: [*]const [2]f64,
    rgb: [*]const Vec,
    tags: ?[*]const f64,
    tag: f64,
    corner_uv: c_int,
    corner_rgb: c_int,
    soft: f64,
    rot: *const [3]Vec,
    pos: *const Vec,
    scratch: [*]Vec,
    noalias dst: [*][12]f32,
) c_int {
    const face = scratch[0..count];
    const vertex = scratch[count..][0..n];
    for (face, 0..) |*normal, i| {
        const a = indices[3 * i];
        const b = indices[3 * i + 1];
        const c = indices[3 * i + 2];
        if (a >= n or b >= n or c >= n) return 0;
        const u = points[b].sub(points[a]);
        const v = points[c].sub(points[a]);
        normal.* = u.cross(v).unit();
    }
    @memset(vertex, .{ .x = 0, .y = 0, .z = 0 });
    for (0..3) |corner| {
        for (face, 0..) |normal, i| {
            const v = &vertex[indices[3 * i + corner]];
            v.x += normal.x;
            v.y += normal.y;
            v.z += normal.z;
        }
    }
    for (vertex) |*v| v.* = v.unit();
    for (indices[0 .. 3 * count], 0..) |j, i| {
        const a = face[i / 3];
        const b = vertex[j];
        const m: Vec = .{
            .x = a.x * (1 - soft) + b.x * soft,
            .y = a.y * (1 - soft) + b.y * soft,
            .z = a.z * (1 - soft) + b.z * soft,
        };
        const p = points[j];
        const map = uv[if (corner_uv != 0) i else j];
        const color = rgb[if (corner_rgb != 0) i else j];
        dst[i] = .{
            @floatCast(p.dot(rot[0]) + pos.x),
            @floatCast(p.dot(rot[1]) + pos.y),
            @floatCast(p.dot(rot[2]) + pos.z),
            @floatCast(m.dot(rot[0])),
            @floatCast(m.dot(rot[1])),
            @floatCast(m.dot(rot[2])),
            @floatCast(map[0]),
            @floatCast(map[1]),
            @floatCast(color.x),
            @floatCast(color.y),
            @floatCast(color.z),
            @floatCast(if (tags) |t| t[j] else tag),
        };
    }
    return 1;
}

/// Flip bottom-up RGBA to top-down RGB and return the darkest luminance.
export fn rgb24(width: usize, height: usize, src: [*]const [4]u8, noalias dst: [*][3]u8) c_int {
    var minimum: u32 = 255 * 65536;
    for (0..height) |y| {
        const row = src[width * (height - 1 - y) ..][0..width];
        for (row, 0..) |pixel, x| {
            dst[width * y + x] = pixel[0..3].*;
            const light = 19595 * @as(u32, pixel[0]) + 38470 * @as(u32, pixel[1]) + 7471 * @as(u32, pixel[2]);
            minimum = @min(minimum, light);
        }
    }
    return @intCast((minimum + 32768) >> 16);
}
