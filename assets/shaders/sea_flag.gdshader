shader_type spatial;
render_mode cull_disabled;
// A flag with a picture (sea_look.gd): it waves the more, the further from its pole.
uniform sampler2D art : source_color, filter_linear_mipmap, repeat_disable;
uniform float time = 0.0;

void vertex() {
	float far = UV.x;
	VERTEX.x += sin(far * 7.5 - time * 7.0) * 0.20 * far;
	VERTEX.y += sin(far * 5.0 - time * 4.3) * 0.05 * far;
}

void fragment() {
	vec4 cloth = texture(art, UV);
	if (cloth.a < 0.5) {
		discard;
	}
	float fold = 0.92 + 0.10 * sin(UV.x * 7.5 - time * 7.0 + 1.3);
	ALBEDO = cloth.rgb * fold;
	EMISSION = cloth.rgb * 0.24;
	ROUGHNESS = 0.85;
}
