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
	VERTEX.y += sea_wave(world.xz, clock).x + 0.14;
	strong = COLOR.a;
}

void fragment() {
	float across = abs(UV.x);
	float torn = 0.5 + 0.5 * sin(world.x * 1.7 + sin(world.z * 1.3 + clock) * 1.4) * sin(world.z * 1.9 - world.x * 0.6);
	float rims = smoothstep(0.55, 0.86, across + 0.22 * (torn - 0.5)) * smoothstep(1.0, 0.86, across + 0.12 * torn);
	float middle = smoothstep(0.75, 0.0, across) * (1.0 - UV.y) * 0.75;
	float a = max(rims * (0.45 + 0.5 * torn), middle * smoothstep(0.25 + UV.y * 0.6, 0.55 + UV.y * 0.5, torn));
	ALBEDO = foam;
	ALPHA = clamp(a * strong, 0.0, 0.92) * (1.0 - UV.y) * smoothstep(0.0, 0.03, UV.y + 0.02);
}
