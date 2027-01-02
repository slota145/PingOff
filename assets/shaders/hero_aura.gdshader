shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A bubble, a dome or a cone of power: bright at its edge, nearly clear in the middle, with light running over it.
uniform vec4 color : source_color = vec4(1.0);
uniform float strong = 0.6;
uniform float run = 1.0;

void fragment() {
	float rim = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 2.2);
	float wave = 0.5 + 0.5 * sin(UV.y * 26.0 - TIME * 15.0 * run + 2.0 * sin(UV.x * 12.566 + TIME * 3.0));
	ALBEDO = mix(color.rgb, vec3(1.0), 0.55 * rim);
	ALPHA = clamp(strong * (0.10 + 0.95 * rim + 0.16 * wave * (1.0 - rim)), 0.0, 1.0);
}
