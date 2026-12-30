shader_type spatial;
// The flying carpet of the belly slide: waves run from its front to its back.
render_mode cull_disabled;

void vertex() {
	float wave = sin(VERTEX.z * 4.2 - TIME * 7.0);
	VERTEX.y += wave * 0.055 * (0.35 + abs(VERTEX.z)) + 0.05 * abs(VERTEX.x) * sin(TIME * 5.0 + VERTEX.z * 2.0);
	NORMAL = normalize(vec3(NORMAL.x, NORMAL.y, -cos(VERTEX.z * 4.2 - TIME * 7.0) * 0.25));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.9;
}
