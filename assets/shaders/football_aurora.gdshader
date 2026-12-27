shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// The aurora over the football stadium. floor = 0: a curtain in the sky, UV.x along it, UV.y from its lower edge up. floor = 1: its light wandering over the
// ice, because the camera of the match looks down and never sees the sky; there UV is the place in metres and COLOR fades the edge.
uniform float floor_light = 0.0;
uniform float strength = 1.0;
uniform float own = 0.0;
uniform vec3 low : source_color = vec3(0.25, 1.0, 0.55);
uniform vec3 high : source_color = vec3(0.85, 0.30, 0.95);

void vertex() {
	if (floor_light < 0.5) {
		float wave = sin(UV.x * 9.0 + own + TIME * 0.32) + 0.6 * sin(UV.x * 21.0 - own - TIME * 0.45);
		VERTEX.y += wave * 0.9;
	}
}

void fragment() {
	if (floor_light > 0.5) {
		vec2 p = UV;
		float bend = p.y + 1.6 * sin(p.x * 0.33 + TIME * 0.30) + 0.8 * sin(p.x * 0.71 - TIME * 0.23);
		float one = exp(-pow((bend + 1.6) * 0.62, 2.0));
		float two = exp(-pow((bend - 2.6) * 0.55, 2.0));
		float rays = 0.72 + 0.28 * sin(p.x * 2.1 + 1.5 * sin(p.x * 0.4 + TIME * 0.4));
		ALBEDO = low * one + high * two;
		ALPHA = clamp(rays * strength * COLOR.a, 0.0, 1.0);
	} else {
		float x = UV.x * 60.0 + own * 3.0;
		float rays = 0.62 + 0.38 * sin(x * 2.3 + 2.0 * sin(x * 0.37 + TIME * 0.35)) * sin(x * 0.83 - TIME * 0.22);
		float body = smoothstep(0.0, 0.10, UV.y) * exp(-UV.y * (1.7 + 1.1 * rays)) * (1.0 - smoothstep(0.7, 1.0, UV.y));
		body *= smoothstep(0.0, 0.12, UV.x) * smoothstep(1.0, 0.88, UV.x);
		ALBEDO = mix(low, high, smoothstep(0.12, 0.62, UV.y + 0.10 * sin(x * 0.21)));
		ALPHA = clamp(body * rays * strength, 0.0, 1.0);
	}
}
