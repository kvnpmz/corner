namespace Gia;

/// A group of triangles sharing bindings and per-draw uniforms.
public sealed record Layer(Dictionary<string,float[]>? Mesh = null, Dictionary<string,string>? Bind = null,
                           Dictionary<string,object>? Uniforms = null);
