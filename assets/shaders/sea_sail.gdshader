shader_type spatial;
render_mode cull_back;
// Sails full of wind: soft waves run through the belly of the cloth (the further it stands out, the more), and the sun shines through.
uniform float time = 0.0;
uniform float gale = 0.0; // 0..1: a storm shakes it

void vertex() {
	float run = time * (2.6 + 5.0 * gale);
	float wave = sin(run + VERTEX.y * 1.1 + VERTEX.x * 0.7) * 0.6 + sin(run * 1.7 - VERTEX.y * 1.9 + VERTEX.x * 1.3) * 0.4;
	VERTEX.z += VERTEX.z * wave * (0.09 + 0.14 * gale);
	NORMAL = normalize(NORMAL + vec3(0.0, wave * 0.10, 0.0));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	EMISSION = COLOR.rgb * 0.26;
	ROUGHNESS = 0.85;
}
