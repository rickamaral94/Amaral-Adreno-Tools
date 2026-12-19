#version 450
layout(location=0) out vec4 o0;
layout(location=2) out vec4 o2;
layout(depth_unchanged) out float gl_FragDepth;
void main() { o0 = vec4(1.0, 0.0, 0.0, 1.0); o2 = vec4(0.0, 1.0, 0.0, 1.0); gl_FragDepth = gl_FragCoord.z; }
