shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
// The wall of water before the bottom of the sea on the belly slide: one rides right through it.
varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float x = place.x;
	float y = place.y;
	float fall = sin(x * 1.1 + 0.6 * sin(y * 0.5 + TIME * 2.0)) * sin(x * 0.37 + 2.0);
	float drops = smoothstep(0.55, 1.0, sin(y * 1.3 + TIME * 4.0 + 2.0 * sin(x * 2.3)) * sin(x * 3.1 + 1.0));
	float top = 27.0 + 0.9 * sin(x * 0.22 + TIME * 0.8) + 0.4 * sin(x * 0.61 - TIME * 1.3);
	float foam = smoothstep(1.4, 0.0, top - y);
	vec3 color = mix(vec3(0.05, 0.42, 0.62), vec3(0.20, 0.72, 0.84), clamp(y / 27.0, 0.0, 1.0)) + 0.10 * fall + 0.16 * drops;
	ALBEDO = mix(pow(max(color, vec3(0.0)), vec3(1.6)), vec3(0.92, 1.0, 1.0), foam);
	ALPHA = step(y, top) * clamp(0.52 + 0.10 * fall + 0.20 * drops + 0.4 * foam, 0.0, 0.95);
}
