shader_type spatial;
render_mode specular_disabled;
// Things beside the slide painted with vertex colours (tools/blender/slide_kit.py). Alpha says how much a point moves (penguins hop,
// flags wave): 0 to 0.5, and 0.8 to 1 for what shines by itself (lanterns, windows).
uniform float hop = 0.0;
uniform float sway = 0.0;

varying float shines;

void vertex() {
	shines = step(0.7, COLOR.a);
	float move = mix(COLOR.a * 2.0, COLOR.a * 5.0 - 4.0, shines);
	float own = MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 2.3;
	VERTEX.y += move * hop * abs(sin(TIME * 4.6 + own));
	VERTEX.x += move * sway * (sin(TIME * 3.4 + own + VERTEX.z * 1.3) + 0.4);
}

void fragment() {
	ALBEDO = COLOR.rgb * (1.0 - shines);
	EMISSION = COLOR.rgb * shines;
	ROUGHNESS = 0.9;
}
