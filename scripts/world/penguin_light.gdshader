shader_type spatial;
// The one material of all light penguins (tools/blender/light.py): colours are painted on the points as sRGB. Alpha below a half:
// roughness; from a half up: how strongly the point glows.

varying flat float glowing;

void vertex() {
	COLOR.rgb = mix(pow((COLOR.rgb + vec3(0.055)) * (1.0 / 1.055), vec3(2.4)), COLOR.rgb * (1.0 / 12.92), lessThan(COLOR.rgb, vec3(0.04045)));
	glowing = step(0.498, COLOR.a);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = mix(min(COLOR.a / 0.49, 1.0), 0.5, glowing);
	EMISSION = COLOR.rgb * max(0.0, COLOR.a - 0.502) * 8.0 * glowing;
}
