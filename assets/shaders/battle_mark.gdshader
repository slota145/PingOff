shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// A red place on the snow: something will come here. A dashed edge runs round it, the inside fills up until the time has come.
// shape 0: disc, 1: wedge (from the middle along +z, half angle), 2: lane (along +z from the middle). The sheet is two metres wide and scaled.

uniform float shape = 0.0;
uniform float size = 1.0;
uniform float angle = 0.5;
uniform float far = 5.0;
uniform float fill = 0.0;
uniform float clock = 0.0;
uniform float strong = 1.0;
varying vec2 at;

void vertex() {
	at = VERTEX.xz * (shape < 0.5 ? size * 1.1 : far * 1.05);
}

void fragment() {
	float inside;
	float along;
	float full;
	if (shape < 0.5) {
		inside = size - length(at);
		along = atan(at.y, at.x) * size;
		full = step(length(at), size * fill);
	} else if (shape < 1.5) {
		float turn = abs(atan(at.x, at.y));
		inside = min(far - length(at), (angle - turn) * length(at));
		inside = min(inside, length(at) - 0.9);
		along = (angle - turn) * length(at) < far - length(at) ? length(at) : at.x;
		full = step(length(at), far * fill);
	} else {
		inside = min(size - abs(at.x), min(at.y + 0.05, far - at.y));
		along = size - abs(at.x) < min(at.y, far - at.y) ? at.y : at.x;
		full = step(at.y, far * fill);
	}
	if (inside < 0.0) {
		discard;
	}
	float edge = 1.0 - smoothstep(0.15, 0.19, inside);
	float dash = smoothstep(-0.25, -0.05, sin(along * 7.0 - clock * 7.0));
	float beat = 0.5 + 0.5 * sin(clock * 11.0);
	vec3 red = mix(vec3(0.93, 0.08, 0.08), vec3(1.0, 0.30, 0.20), beat * 0.6);
	float arrow = shape > 0.5 ? step(0.62, fract((shape < 1.5 ? length(at) : at.y - 0.5 * abs(at.x)) * 0.55 - clock * 0.9)) * 0.14 : 0.0;
	ALBEDO = pow(mix(red, vec3(0.80, 0.0, 0.05), edge * dash), vec3(2.2));
	ALPHA = strong * max(edge * dash * 0.95, 0.36 + 0.26 * full + arrow);
}
