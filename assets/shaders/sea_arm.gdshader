shader_type spatial;
// An arm of the Kraken (scripts/world/sea/sea_arm.gd): the model stands straight up, here it is bent. Towards +z (the suckers) is the front.
// The angle from upright at t = 0..1 of its length is lean + bend * t + curl * t^4; sway moves it to the sides like a snake.

uniform float span = 17.0;
uniform float lean = 0.0;
uniform float bend = 0.0;
uniform float curl = 0.0;
uniform float sway = 0.0;
uniform float beat = 0.0;
uniform float snow : hint_range(0.0, 1.0) = 0.0;
uniform float flash = 0.0;
varying vec3 paint;
varying float white;

vec2 angles(float t) {
	return vec2(lean + bend * t + curl * t * t * t * t, sway * t * sin(t * 3.4 - beat));
}

void vertex() {
	float t = clamp(VERTEX.y / span, 0.0, 1.0);
	vec3 p = vec3(0.0);
	float one = t / 8.0;
	for (int i = 0; i < 8; i++) {
		vec2 a = angles((float(i) + 0.5) * one);
		p += vec3(sin(a.y), cos(a.y) * cos(a.x), cos(a.y) * sin(a.x)) * one * span;
	}
	vec2 a = angles(t);
	mat3 turn = mat3(vec3(cos(a.y), -sin(a.y) * cos(a.x), -sin(a.y) * sin(a.x)), vec3(sin(a.y), cos(a.y) * cos(a.x), cos(a.y) * sin(a.x)), vec3(0.0, -sin(a.x), cos(a.x)));
	NORMAL = normalize(turn * NORMAL);
	float up = (MODEL_NORMAL_MATRIX * NORMAL).y;
	white = snow * 1.55 - 0.78 + up * 0.75 + 0.14 * sin(VERTEX.y * 2.6 + VERTEX.x * 3.0);
	VERTEX = p + turn * vec3(VERTEX.x, 0.0, VERTEX.z) + NORMAL * 0.14 * smoothstep(0.25, 0.5, white) * step(0.01, snow);
	paint = OUTPUT_IS_SRGB ? pow(COLOR.rgb, vec3(2.2)) : COLOR.rgb;
}

void fragment() {
	float w = smoothstep(0.28, 0.36, white) * step(0.01, snow);
	ALBEDO = mix(mix(paint, vec3(1.0), flash), vec3(0.90, 0.96, 1.0), w);
	ROUGHNESS = mix(0.42, 0.95, w);
	EMISSION = ALBEDO * (0.05 + 0.10 * w + 0.5 * flash);
}
