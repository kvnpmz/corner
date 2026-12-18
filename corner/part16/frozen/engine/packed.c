#include <math.h>
#include <stdint.h>
#include <stddef.h>

typedef struct { double x, y, z; } Vec;

static inline Vec unit(Vec v) {
    double d = sqrt(v.x*v.x + v.y*v.y + v.z*v.z) + 1.e-12;
    return (Vec){v.x/d, v.y/d, v.z/d};
}

static inline Vec sub(Vec a, Vec b) {
    return (Vec){a.x-b.x, a.y-b.y, a.z-b.z};
}

static inline double dot(Vec a, Vec b) {
    return fma(a.z, b.z, fma(a.y, b.y, a.x*b.x));
}

int triangles(size_t n, size_t count, const Vec *points, const uint64_t *indices,
              const double *uv, const Vec *rgb, const double *tags, double tag,
              int corner_uv, int corner_rgb, double soft, const Vec *rot, const Vec *pos,
              Vec *scratch, float *restrict dst) {
    Vec *face = scratch, *vertex = scratch+count;
    for (size_t i = 0; i < count; ++i) {
        size_t a = indices[3*i], b = indices[3*i+1], c = indices[3*i+2];
        if (a >= n || b >= n || c >= n) return 0;
        Vec u = sub(points[b], points[a]), v = sub(points[c], points[a]);
        face[i] = unit((Vec){u.y*v.z-u.z*v.y, u.z*v.x-u.x*v.z, u.x*v.y-u.y*v.x});
    }
    for (size_t i = 0; i < n; ++i) vertex[i] = (Vec){0,0,0};
    for (int j = 0; j < 3; ++j) {
        for (size_t i = 0; i < count; ++i) {
            Vec *v = vertex + indices[3*i+j];
            v->x += face[i].x;
            v->y += face[i].y;
            v->z += face[i].z;
        }
    }
    for (size_t i = 0; i < n; ++i) vertex[i] = unit(vertex[i]);
    for (size_t i = 0; i < 3*count; ++i, dst+=12) {
        size_t j = indices[i], k = corner_uv ? i : j;
        Vec a = face[i/3], b = vertex[j];
        Vec m = {a.x*(1-soft)+b.x*soft, a.y*(1-soft)+b.y*soft, a.z*(1-soft)+b.z*soft};
        Vec p = points[j], color = rgb[corner_rgb ? i : j];
        dst[0] = dot(p, rot[0])+pos->x;
        dst[1] = dot(p, rot[1])+pos->y;
        dst[2] = dot(p, rot[2])+pos->z;
        dst[3] = dot(m, rot[0]);
        dst[4] = dot(m, rot[1]);
        dst[5] = dot(m, rot[2]);
        dst[6] = uv[2*k];
        dst[7] = uv[2*k+1];
        dst[8] = color.x;
        dst[9] = color.y;
        dst[10] = color.z;
        dst[11] = tags ? tags[j] : tag;
    }
    return 1;
}

int rgb24(size_t width, size_t height, const uint8_t *src, uint8_t *restrict dst) {
    unsigned minimum = 255 * 65536;
    for (size_t y=0; y<height; ++y) {
        const uint8_t *row = src + 4*width*(height-1-y);
        for (size_t x=0; x<width; ++x) {
            unsigned r=row[4*x], g=row[4*x+1], b=row[4*x+2];
            dst[3*x]=r;
            dst[3*x+1]=g;
            dst[3*x+2]=b;
            unsigned light=19595*r+38470*g+7471*b;
            if (light < minimum) minimum=light;
        }
        dst += 3*width;
    }
    return (minimum+32768)>>16;
}
