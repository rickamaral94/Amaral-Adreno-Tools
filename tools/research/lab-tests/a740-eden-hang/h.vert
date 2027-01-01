#version 450
layout(set=0, binding=0) uniform U { vec4 off; } u;
void main() {
  vec4 a[128];
  for (int i = 0; i < 128; i++) a[i] = u.off * float(i + gl_VertexIndex);
  vec4 s = vec4(0);
  for (int i = 0; i < 128; i++) s += a[(i * 7 + int(u.off.z * 100.0)) & 127];
  vec2 p = vec2((gl_VertexIndex & 1) * 2.0 - 1.0, (gl_VertexIndex >> 1) * 2.0 - 1.0);
  gl_Position = vec4(p * 0.1 + u.off.xy + s.xy * 1e-9, 0.0, 1.0);
}
