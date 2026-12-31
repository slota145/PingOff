shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// Fire round the penguin when it is really fast (scripts/world/slide/slide_rush.gd): UV.x = round it, UV.y = from the front to the end of the tail.

uniform float strong = 1.0;
uniform vec3 hot : source_color = vec3(1.0, 0.93, 0.45);
uniform vec3 warm : source_color = vec3(1.0, 0.55, 0.12);
uniform vec3 far : source_color = vec3(1.0, 0.32, 0.06);

void vertex() {
	float tail = UV.y * UV.y;
	VERTEX.x += tail * 0.22 * sin(TIME * 23.0 + UV.y * 7.0);
	VERTEX.y += tail * 0.18 * cos(TIME * 19.0 + UV.y * 6.0);
	VERTEX.xy *= 1.0 + 0.10 * sin(UV.x * 31.4159 + TIME * 26.0) * UV.y;
}

void fragment() {
	float edge = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	float a = 0.5 + 0.5 * sin(UV.x * 37.699 + 1.4 * sin(UV.y * 9.0 - TIME * 24.0));
	float b = 0.5 + 0.5 * sin(UV.x * 62.832 - UV.y * 11.0 + TIME * 31.0);
	float tongue = 0.6 * a + 0.4 * b;
	float there = smoothstep(0.22, 0.80, edge * 0.95 + 0.62 * tongue - 0.50 * UV.y) * (0.35 + 0.65 * edge);
	ALBEDO = mix(mix(hot, warm, smoothstep(0.05, 0.45, UV.y + 0.25 * a)), far, smoothstep(0.4, 0.95, UV.y + 0.2 * b));
	ALPHA = clamp(there * strong * (1.0 - smoothstep(0.75, 1.0, UV.y)), 0.0, 1.0);
}
