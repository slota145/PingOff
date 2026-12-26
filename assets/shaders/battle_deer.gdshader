shader_type spatial;
// The herd of the star show: painted points; the legs swing in a gallop, the front ones against the back ones.

void vertex() {
	float low = clamp((0.31 - VERTEX.y) / 0.31, 0.0, 1.0);
	float phase = (VERTEX.z > -0.02 ? 0.0 : 2.6) + (VERTEX.x > 0.0 ? 0.0 : 0.7) + INSTANCE_CUSTOM.x;
	float swing = sin(TIME * 17.0 + phase);
	VERTEX.z += low * 0.24 * swing;
	VERTEX.y += low * 0.06 * max(0.0, cos(TIME * 17.0 + phase));
}


void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.8;
}
