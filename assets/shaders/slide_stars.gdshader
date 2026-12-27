shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// Stars that twinkle; UV.x = when.
uniform float strength = 1.0;

void vertex() {
	COLOR.a = strength * (0.72 + 0.28 * sin(TIME * 2.2 + UV.x * 40.0));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a;
}
