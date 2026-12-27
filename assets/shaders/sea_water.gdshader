shader_type spatial;
render_mode specular_schlick_ggx, shadows_disabled;
// The open sea (docs/references/sea_voyage.jpg): big soft waves, foam on their tops, a net of light, white water along the shores.
#include "sea_waves.gdshaderinc"
uniform sampler2D shore : hint_default_white, filter_linear, repeat_disable; // metres from land / 30
uniform vec4 edge = vec4(-690.0, -360.0, 1380.0, 736.0);
uniform float clock = 0.0;
uniform vec3 deep : source_color = vec3(0.07, 0.45, 0.66);
uniform vec3 shallow : source_color = vec3(0.22, 0.76, 0.76);
uniform vec3 foam : source_color = vec3(0.93, 1.0, 1.0);
uniform vec3 haze : source_color = vec3(0.70, 0.88, 0.97);
uniform float glow = 0.0; // the night sea shines by itself
varying vec3 world;
varying float far;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	far = distance(world.xz, CAMERA_POSITION_WORLD.xz);
	float calm = 1.0 - smoothstep(150.0, 420.0, far);
	world.y = sea_wave(world.xz, clock).x * calm - 1.2 * smoothstep(330.0, 700.0, far);
	VERTEX.y += world.y;
}

float cell(vec2 p, float t) { // thin moving net of light
	p += 0.55 * vec2(sin(p.y * 0.71 + t * 0.6), cos(p.x * 0.83 - t * 0.5));
	vec2 a = abs(fract(p) - 0.5);
	vec2 b = abs(fract(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p * 0.77 + 0.3) - 0.5);
	return min(max(a.x, a.y), max(b.x, b.y));
}

void fragment() {
	vec3 w = sea_wave(world.xz, clock);
	float close = 1.0 - smoothstep(30.0, 170.0, far);
	vec2 p = world.xz;
	// small ripples only bend the light
	vec2 small = vec2(cos(p.x * 1.3 + p.y * 0.7 + clock * 1.9) + cos(p.x * 0.7 - p.y * 1.9 + clock * 1.4), cos(p.y * 1.5 - p.x * 0.5 + clock * 1.7) - cos(p.x * 1.1 + p.y * 1.2 - clock * 1.2)) * 0.045 * close;
	vec3 n = normalize(vec3(-w.y * 1.7 - small.x, 1.0, -w.z * 1.7 - small.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float land = texture(shore, (p - edge.xy) / edge.zw).r * 30.0;
	float high = w.x / 0.74;
	vec3 c = mix(deep, shallow, clamp(0.36 + 0.42 * high + 1.3 * small.x, 0.0, 1.0));
	c = mix(shallow * 1.12, c, smoothstep(1.0, 17.0, land));
	float net = cell(p * 0.17, clock * 0.5);
	float lines = smoothstep(0.40, 0.445, net) * close;
	float wander = sin(p.x * 0.13 + clock * 0.21) * sin(p.y * 0.11 - clock * 0.17);
	c = mix(c, foam, lines * (0.10 + 0.22 * smoothstep(0.0, 0.7, high + wander * 0.5)));
	// foam on the tops
	float torn = 0.20 * sin(p.x * 0.9 + sin(p.y * 0.7) * 1.7) + 0.16 * sin(p.y * 1.4 - p.x * 0.5);
	float top = smoothstep(0.60, 0.80, high + (torn + wander * 0.35) * 0.55) * (1.0 - smoothstep(60.0, 240.0, far));
	c = mix(c, foam, top * 0.80);
	// rings that come to the shore
	float ring = sin(land * 1.15 + clock * 1.1 + torn * 2.4);
	float beach = (smoothstep(0.55, 0.85, ring) * smoothstep(9.0, 2.5, land) * 0.7 + smoothstep(2.6 + torn * 2.0, 1.0, land)) * (1.0 - smoothstep(180.0, 420.0, far));
	c = mix(c, foam, clamp(beach, 0.0, 0.92));
	// glitter
	float spark = smoothstep(0.985, 1.0, sin(p.x * 2.3 + clock * 1.3) * sin(p.y * 2.9 - clock * 1.7)) * close;
	c += spark * 0.35;
	c = mix(c, haze, smoothstep(90.0, 560.0, far));
	ALBEDO = c * 0.80;
	EMISSION = c * (0.20 + glow * (0.25 + 0.9 * max(top, lines * 0.6) + 0.5 * clamp(beach, 0.0, 1.0)));
	ROUGHNESS = 0.32;
	SPECULAR = 0.35 * close;
}
