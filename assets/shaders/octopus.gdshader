shader_type spatial;
render_mode specular_schlick_ggx;
// The skin of the octopus: turns its colours round the rainbow, all at once (hue) or in stripes running up (rainbow).
uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform float hue = 0.0;
uniform float rainbow : hint_range(0.0, 1.0) = 0.0;
varying float up;

void vertex() {
	up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

vec3 turned(vec3 c, float by) {
	vec4 k = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, k.wz), vec4(c.gb, k.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	vec3 hsv = vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-5)) + by, d / (q.x + 1e-5), q.x);
	vec3 w = abs(fract(hsv.xxx + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0);
	return hsv.z * mix(vec3(1.0), clamp(w - 1.0, 0.0, 1.0), hsv.y);
}

void fragment() {
	ALBEDO = turned(texture(skin, UV).rgb, hue + rainbow * (up * 1.3 - TIME * 0.9));
	ROUGHNESS = 0.6;
	SPECULAR = 0.4;
}
