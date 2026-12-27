shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// One curtain of the aurora over the slide: UV.x along it, UV.y from its lower edge up; COLOR.a fades it where it turns back. It waves slowly.
uniform float strength = 1.0;
uniform float own = 0.0;
uniform vec3 low : source_color = vec3(0.25, 1.0, 0.55);
uniform vec3 high : source_color = vec3(0.85, 0.30, 0.95);

void vertex() {
	float wave = sin(UV.x * 9.0 + own + TIME * 0.32) + 0.6 * sin(UV.x * 21.0 - own - TIME * 0.45);
	VERTEX.y += wave * 3.2;
	VERTEX.x += cos(UV.x * 7.0 + own + TIME * 0.25) * 5.0;
}

void fragment() {
	float x = UV.x * 60.0 + own * 3.0;
	float rays = 0.62 + 0.38 * sin(x * 2.3 + 2.0 * sin(x * 0.37 + TIME * 0.35)) * sin(x * 0.83 - TIME * 0.22);
	float up = UV.y;
	float body = smoothstep(0.0, 0.10, up) * exp(-up * (2.1 + 1.1 * rays)) * (1.0 - smoothstep(0.7, 1.0, up));
	body *= smoothstep(0.0, 0.12, UV.x) * smoothstep(1.0, 0.88, UV.x) * COLOR.a;
	ALBEDO = mix(low, high, smoothstep(0.12, 0.62, up + 0.10 * sin(x * 0.21)));
	ALPHA = clamp(body * rays * strength, 0.0, 1.0);
}
