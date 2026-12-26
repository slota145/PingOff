shader_type spatial;
// Crystals of the cave: the colour of every face is painted on the points, the tips shine more; power = how much light is inside.
uniform float power = 0.4;
varying float up;

void vertex() {
	up = clamp(VERTEX.y / 1.6, 0.0, 1.0);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.35;
	EMISSION = COLOR.rgb * power * (0.6 + 0.8 * up);
}
