shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A rainbow drawn in the air: UV.x along it, UV.y across; it appears from its beginning.
uniform float drawn : hint_range(0.0, 1.1) = 0.0;
uniform float strength : hint_range(0.0, 1.0) = 0.85;

void fragment() {
	float hue = mix(0.0, 0.80, UV.y);
	vec3 c = clamp(abs(mod(hue * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
	float spark = pow(max(0.0, sin(UV.x * 90.0 + UV.y * 17.0 + TIME * 9.0) * sin(UV.x * 37.0 - UV.y * 31.0 - TIME * 5.0)), 6.0);
	ALBEDO = mix(c, vec3(1.0), 0.18 + 0.6 * spark);
	float ends = smoothstep(0.0, 0.10, UV.x) * (1.0 - smoothstep(0.92, 1.0, UV.x));
	ALPHA = smoothstep(0.0, 0.12, UV.y) * (1.0 - smoothstep(0.88, 1.0, UV.y)) * ends * (1.0 - smoothstep(drawn - 0.03, drawn, UV.x)) * strength;
}
