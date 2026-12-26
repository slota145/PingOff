shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// The night sky of the legendary eggs: stars and waving curtains of light.
uniform float strength = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 4758.5);
}

void fragment() {
	vec2 uv = vec2(UV.x * 1.64, (1.0 - UV.y) * 3.53);  // one unit: 110 m wide, 34 m high
	vec3 light = vec3(0.0);
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float x = uv.x * (5.0 + k * 1.7) + k * 2.1;
		float foot = 0.24 + 0.10 * k + 0.07 * sin(x + TIME * (0.35 + 0.1 * k)) + 0.035 * sin(x * 2.7 - TIME * 0.5);
		float up = uv.y - foot;
		float curtain = smoothstep(0.0, 0.03, up) * exp(-up * 6.0);
		curtain *= 0.65 + 0.35 * sin(x * 9.0 + 3.0 * sin(x * 1.3 + TIME * 0.4));
		light += curtain * mix(vec3(0.15, 1.0, 0.55), vec3(0.65, 0.3, 1.0), clamp(up * 4.0 + 0.25 * k, 0.0, 1.0));
	}
	vec2 cell = floor(uv * vec2(90.0, 30.0));
	vec2 at = fract(uv * vec2(90.0, 30.0)) - 0.5;
	float star = step(0.90, hash(cell)) * smoothstep(0.16, 0.0, length(at * vec2(1.0, 1.0)));
	light += star * (0.6 + 0.4 * sin(TIME * 3.0 + hash(cell + 7.0) * 40.0));
	ALBEDO = light;
	ALPHA = strength * smoothstep(0.02, 0.12, uv.y) * smoothstep(0.0, 0.05, UV.x) * smoothstep(1.0, 0.95, UV.x);
}
