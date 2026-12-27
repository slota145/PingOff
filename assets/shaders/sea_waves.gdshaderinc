// The waves of the open sea, exactly as in scripts/world/sea/sea_waves.gd: the ships float on them.
// x, z = direction and wave number, w = speed; the heights are in HIGH.
const vec4 WAVE_A = vec4(0.105, 0.0, 0.050, 0.95);
const vec4 WAVE_B = vec4(-0.062, 0.0, 0.142, 1.18);
const vec4 WAVE_C = vec4(0.225, 0.0, -0.170, 1.62);
const vec3 HIGH = vec3(0.48, 0.33, 0.17);

// height and its slope along x and z
vec3 sea_wave(vec2 p, float t) {
	float a = dot(p, WAVE_A.xz) + t * WAVE_A.w;
	float b = dot(p, WAVE_B.xz) + t * WAVE_B.w;
	float c = dot(p, WAVE_C.xz) + t * WAVE_C.w;
	vec3 s = sin(vec3(a, b, c)) * HIGH;
	vec3 d = cos(vec3(a, b, c)) * HIGH;
	return vec3(s.x + s.y + s.z, d.x * WAVE_A.x + d.y * WAVE_B.x + d.z * WAVE_C.x, d.x * WAVE_A.z + d.y * WAVE_B.z + d.z * WAVE_C.z);
}
