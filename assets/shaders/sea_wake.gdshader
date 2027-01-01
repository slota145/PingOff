shader_type spatial;
render_mode unshaded, shadows_disabled, blend_mix, depth_draw_never, cull_disabled;
// White water behind a ship: a ribbon that lies on the waves. UV.x = across (-1..1), UV.y = age 0..1.
#include "sea_waves.gdshaderinc"
uniform float clock = 0.0;
uniform vec3 foam : source_color = vec3(0.93, 1.0, 1.0);
varying vec3 world;
varying float strong;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float rough = sea_storm(world.xz);
	VERTEX.y += sea_wave(world.xz, clock).x + (rough > 0.0 ? sea_swell(world.xz, clock).x * rough : 0.0) + 0.14 + 0.12 * rough;
	float hole = sea_whirl(world.xz);
	VERTEX.y -= hole * hole * whirl.w;
	strong = COLOR.a;
}

void fragment() {
	float across = abs(UV.x);
	float bend = sin(world.x * 0.52 + 1.9 * sin(world.z * 0.27 + clock * 0.7)) + sin(world.z * 0.58 + 1.9 * sin(world.x * 0.24 - clock * 0.6));
	float torn = clamp(1.0 - abs(bend) * 0.9 + 0.35 * sin(world.x * 2.1 + 1.3 * sin(world.z * 1.7)), 0.0, 1.0);
	float rims = smoothstep(0.55, 0.86, across + 0.22 * (torn - 0.5)) * smoothstep(1.0, 0.86, across + 0.12 * torn);
	float middle = smoothstep(0.75, 0.0, across) * (1.0 - UV.y) * 0.75;
	float a = max(rims * (0.45 + 0.5 * torn), middle * smoothstep(0.25 + UV.y * 0.6, 0.55 + UV.y * 0.5, torn));
	ALBEDO = foam;
	ALPHA = clamp(a * strong, 0.0, 0.92) * (1.0 - UV.y) * smoothstep(0.0, 0.03, UV.y + 0.02);
}
