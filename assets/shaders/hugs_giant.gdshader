shader_type spatial;
// The skin of a giant snowman (scripts/world/hugs/hugs_giant.gd): painted points with a bluish edge, so that it stays clear on white snow. flash: a snowball has hit it.

uniform float flash = 0.0;

void fragment() {
	float rim = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	vec3 color = COLOR.rgb * mix(vec3(1.0), vec3(0.34, 0.56, 0.88), pow(rim, 1.7) * 0.9);
	ALBEDO = mix(color, vec3(1.0), flash * 0.7);
	ROUGHNESS = 0.6;
	SPECULAR = 0.3;
	EMISSION = vec3(0.45, 0.42, 0.36) * flash;
}
