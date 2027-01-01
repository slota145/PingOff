shader_type spatial;
render_mode cull_disabled;
// Blades of the fans on the roofs: they turn by themselves.
void vertex() {
	float a = TIME * 9.0;
	VERTEX.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xz;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.6;
}
