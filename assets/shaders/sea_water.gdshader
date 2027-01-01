shader_type spatial;
render_mode specular_schlick_ggx, shadows_disabled;
// The open sea (docs/references/sea_voyage.jpg): big soft waves, foam on their tops, a net of light, white water along the shores.
#include "sea_waves.gdshaderinc"
uniform float clock = 0.0;
uniform vec3 deep : source_color = vec3(0.07, 0.45, 0.66);
uniform vec3 shallow : source_color = vec3(0.22, 0.76, 0.76);
uniform vec3 foam : source_color = vec3(0.93, 1.0, 1.0);
uniform vec3 haze : source_color = vec3(0.70, 0.88, 0.97);
uniform float glow = 0.0; // the night sea shines by itself
varying vec3 world;
varying float far;
varying float rough;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	far = distance(world.xz, CAMERA_POSITION_WORLD.xz);
	float calm = 1.0 - smoothstep(150.0, 420.0, far);
	rough = sea_storm(world.xz);
	world.y = (sea_wave(world.xz, clock).x + (rough > 0.0 ? sea_swell(world.xz, clock).x * rough : 0.0)) * calm - 1.2 * smoothstep(330.0, 700.0, far);
	float hole = sea_whirl(world.xz);
	world.y -= hole * hole * whirl.w;
	VERTEX.y += world.y;
}

float net(vec2 p, float t) { // outlines of soft cells which flow into each other
	float v = sin(p.x * 0.52 + 1.9 * sin(p.y * 0.27 + t * 0.7)) + sin(p.y * 0.58 + 1.9 * sin(p.x * 0.24 - t * 0.6));
	return abs(v) + 0.10 * sin(p.x * 1.3 - p.y * 1.1);
}

void fragment() {
	vec3 w = sea_wave(world.xz, clock);
	float close = 1.0 - smoothstep(30.0, 170.0, far);
	vec2 p = world.xz;
	// small ripples only bend the light
	vec2 small = vec2(cos(p.x * 1.3 + p.y * 0.7 + clock * 1.9) + cos(p.x * 0.7 - p.y * 1.9 + clock * 1.4), cos(p.y * 1.5 - p.x * 0.5 + clock * 1.7) - cos(p.x * 1.1 + p.y * 1.2 - clock * 1.2)) * 0.045 * close;
	vec3 swell = rough > 0.0 ? sea_swell(world.xz, clock) * rough : vec3(0.0);
	vec3 n = normalize(vec3(-w.y * 1.7 - small.x - swell.y * 1.25, 1.0, -w.z * 1.7 - small.y - swell.z * 1.25));
	float hole = sea_whirl(p);
	vec2 off = p - whirl.xy;
	if (hole > 0.0) {
		vec2 slope = 2.0 * hole * whirl.w / whirl.z * off / max(length(off), 0.1);
		n = normalize(n - vec3(slope.x, 0.0, slope.y));
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float land = texture(shore, (p - edge.xy) / edge.zw).r * 30.0;
	float high = w.x / 0.98;
	float hill = swell.x / 6.0; // -1 in the valleys of a storm, 1 on its tops
	vec3 c = mix(deep, shallow, clamp(0.36 + 0.42 * high * (1.0 - 0.5 * rough) + 1.3 * small.x + 0.55 * hill, 0.0, 1.0));
	c = mix(shallow * 1.12, c, smoothstep(1.0, 17.0, land));
	float wander = sin(p.x * 0.13 + clock * 0.21) * sin(p.y * 0.11 - clock * 0.17);
	float mesh = net(p, clock);
	float lines = smoothstep(0.17, 0.04, mesh) * close;
	c = mix(c, foam, lines * (0.12 + 0.40 * smoothstep(-0.1, 0.7, high + wander * 0.6)));
	// foam on the tops, torn like lace
	float torn = 0.20 * sin(p.x * 0.9 + sin(p.y * 0.7) * 1.7) + 0.16 * sin(p.y * 1.4 - p.x * 0.5);
	float lace = smoothstep(1.25, 0.15, mesh);
	float top = smoothstep(0.62, 0.90, high + (torn + wander * 0.4) * 0.5 - 0.40 * (1.0 - lace)) * (1.0 - smoothstep(60.0, 240.0, far));
	c = mix(c, foam, top * 0.85 * (1.0 - 0.6 * rough));
	// white crests of a storm and streaks that run down from them
	float crest = smoothstep(0.66, 0.90, hill + torn * 0.55 + 0.06 * wander - 0.34 * (1.0 - lace));
	float streak = smoothstep(0.72, 0.98, sin(p.x * 0.55 + 2.0 * sin(p.y * 0.21) + torn * 3.0) * 0.5 + 0.5) * smoothstep(-0.35, 0.55, hill) * 0.38;
	c = mix(c, foam, clamp(crest * 0.92 + streak, 0.0, 0.95) * step(0.001, rough) * (1.0 - smoothstep(90.0, 260.0, far)));
	// arms of foam that run down into the whirlpool
	if (hole > 0.0) {
		float r = length(off);
		float turn = atan(off.y, off.x) * 3.0 + 9.0 * log(r + 2.0) + clock * (2.2 + 2.4 * hole);
		float arm = smoothstep(0.15, 0.85, sin(turn) + torn * 1.4 + 0.25 * (lace - 0.5));
		float thin = smoothstep(0.55, 0.95, sin(turn * 2.0 + 1.3) + torn);
		float much = smoothstep(0.0, 0.16, hole) * clamp(whirl.w / 4.0, 0.0, 1.0);
		c = mix(c, mix(shallow, deep * 0.45, smoothstep(0.10, 0.85, hole)), much);
		c = mix(c, foam, max(arm * 0.88, thin * 0.45) * much * (1.0 - 0.45 * smoothstep(0.75, 1.0, hole)));
		c = mix(c, foam, smoothstep(6.5, 3.6, r + 0.9 * torn + 0.5 * sin(turn)) * much); // it boils in the middle
	}
	// rings that come to the shore
	float ring = sin(land * 1.15 + clock * 1.1 + torn * 2.4);
	float beach = (smoothstep(0.55, 0.85, ring) * smoothstep(9.0, 2.5, land) * 0.7 + smoothstep(2.6 + torn * 2.0, 1.0, land)) * (1.0 - smoothstep(180.0, 420.0, far));
	c = mix(c, foam, clamp(beach, 0.0, 0.92));
	// glitter on the sides that look to the sun
	vec2 g = p * 1.1;
	vec2 k = floor(g);
	float r = fract(sin(dot(k, vec2(12.9898, 78.233))) * 43758.5453);
	float spark = smoothstep(0.20, 0.0, length(fract(g) - 0.5)) * step(0.90, r) * smoothstep(0.6, 1.0, sin(clock * 3.0 + r * 900.0)) * (1.0 - smoothstep(20.0, 70.0, far));
	c += spark * 0.55;
	c = mix(c, haze, smoothstep(90.0, 560.0, far));
	ALBEDO = c * 0.80;
	EMISSION = c * (0.20 + glow * (0.25 + 0.9 * max(top, lines * 0.6) + 0.5 * clamp(beach, 0.0, 1.0)));
	ROUGHNESS = 0.32;
	SPECULAR = 0.35 * close;
}
