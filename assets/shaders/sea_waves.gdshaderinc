// The waves of the open sea, exactly as in scripts/world/sea/sea_waves.gd: the ships float on them.
// x, z = direction and wave number, w = speed; the heights are in HIGH.
const vec4 WAVE_A = vec4(0.105, 0.0, 0.050, 0.95);
const vec4 WAVE_B = vec4(-0.062, 0.0, 0.142, 1.18);
const vec4 WAVE_C = vec4(0.225, 0.0, -0.170, 1.62);
const vec3 HIGH = vec3(0.48, 0.33, 0.17);
// The mountains of a storm. SWELL: wave number, speed, height; CROSS: the same of a second wave, turned by CROSS.w.
const vec3 SWELL = vec3(0.076, 0.60, 4.80);
const vec4 CROSS = vec4(0.135, 0.95, 1.20, 0.80);
// height and slopes
uniform sampler2D shore : hint_default_white, filter_linear, repeat_disable; // metres from land / 30
uniform vec4 edge = vec4(-690.0, -360.0, 1380.0, 736.0);
uniform vec4 storm = vec4(0.0, 0.0, 130.0, 0.0); // middle, radius, strength 0..1
uniform vec2 storm_way = vec2(0.0, 1.0);
uniform vec4 whirl = vec4(0.0, 0.0, 27.0, 0.0); // the whirlpool: middle, radius, depth

// 0 outside of the whirlpool, 0.88 in its middle: the bottom is flat
float sea_whirl(vec2 p) {
	return whirl.w > 0.0 ? clamp(1.0 - distance(p, whirl.xy) / whirl.z, 0.0, 0.88) : 0.0;
}

// how much of the storm there is here: nothing outside of it and nothing near land
float sea_storm(vec2 p) {
	if (storm.w <= 0.0) {
		return 0.0;
	}
	float land = textureLod(shore, (p - edge.xy) / edge.zw, 0.0).r * 30.0;
	return storm.w * (1.0 - smoothstep(storm.z * 0.55, storm.z, distance(p, storm.xy))) * smoothstep(14.0, 29.0, land);
}

// height and its slope along x and z
vec3 sea_wave(vec2 p, float t) {
	float a = dot(p, WAVE_A.xz) + t * WAVE_A.w;
	float b = dot(p, WAVE_B.xz) + t * WAVE_B.w;
	float c = dot(p, WAVE_C.xz) + t * WAVE_C.w;
	vec3 s = sin(vec3(a, b, c)) * HIGH;
	vec3 d = cos(vec3(a, b, c)) * HIGH;
	return vec3(s.x + s.y + s.z, d.x * WAVE_A.x + d.y * WAVE_B.x + d.z * WAVE_C.x, d.x * WAVE_A.z + d.y * WAVE_B.z + d.z * WAVE_C.z);
}

// the same for the storm alone, of strength 1
vec3 sea_swell(vec2 p, float t) {
	vec2 one = storm_way * SWELL.x;
	float k = cos(CROSS.w);
	float q = sin(CROSS.w);
	vec2 two = vec2(storm_way.x * k - storm_way.y * q, storm_way.x * q + storm_way.y * k) * CROSS.x;
	float a = dot(p, one) + t * SWELL.y;
	float b = dot(p, two) + t * CROSS.y;
	vec2 slope = one * cos(a) * SWELL.z + two * cos(b) * CROSS.z;
	return vec3(sin(a) * SWELL.z + sin(b) * CROSS.z, slope);
}
