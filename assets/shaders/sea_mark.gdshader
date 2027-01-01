shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// A red place on the waves: the Kraken will slap here or its ink comes down. A dashed edge runs round it, the inside fills up until the time has come.
// shape 0: disc, 2: lane along +z. The sheet is two metres wide and lies on the same waves as the water.
#include "sea_waves.gdshaderinc"
uniform float clock = 0.0;
uniform float shape = 0.0;
uniform float size = 1.0;
uniform float far = 5.0;
uniform float fill = 0.0;
varying vec2 at;

void vertex() {
	at = VERTEX.xz * (shape < 0.5 ? size * 1.1 : far * 1.05);
	vec3 world = (MODEL_MATRIX * vec4(at.x, 0.0, at.y, 1.0)).xyz;
	float rough = sea_storm(world.xz);
	VERTEX = vec3(at.x, sea_wave(world.xz, clock).x + (rough > 0.0 ? sea_swell(world.xz, clock).x * rough : 0.0) + 0.45, at.y);
}

void fragment() {
	float inside = size - length(at);
	float along = atan(at.y, at.x) * size;
	float full = step(length(at), size * fill);
	float arrow = 0.0;
	if (shape > 0.5) {
		inside = min(size - abs(at.x), min(at.y + 0.05, far - at.y));
		along = size - abs(at.x) < min(at.y, far - at.y) ? at.y : at.x;
		full = step(at.y, far * fill);
		arrow = step(0.62, fract((at.y - 0.5 * abs(at.x)) * 0.3 - clock * 0.9)) * 0.16;
	}
	if (inside < 0.0) {
		discard;
	}
	float rim = 1.0 - smoothstep(0.42, 0.50, inside);
	float dash = smoothstep(-0.25, -0.05, sin(along * 2.6 - clock * 7.0));
	float beat = 0.5 + 0.5 * sin(clock * 11.0);
	vec3 red = mix(vec3(0.98, 0.10, 0.08), vec3(1.0, 0.36, 0.22), beat * 0.6);
	vec3 paint = mix(red, vec3(1.0, 0.95, 0.9), rim * dash);
	ALBEDO = pow(paint, vec3(2.2));
	ALPHA = max(rim * dash * 0.95, 0.42 + 0.26 * full + arrow);
}
