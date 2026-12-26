shader_type spatial;
render_mode specular_schlick_ggx, cull_disabled;
// The jellyfish: soft light at the edges, a glow from inside, all the colours of the rainbow, and arms that sway below their joints.
uniform sampler2D skin : source_color, filter_linear_mipmap, hint_default_white;
uniform vec3 tint : source_color = vec3(1.0);
uniform float glow : hint_range(0.0, 1.0) = 0.0;
uniform float rainbow : hint_range(0.0, 1.0) = 0.0;
uniform float sway = 0.0;
varying float up;

void vertex() {
	float down = max(0.0, -VERTEX.y);
	float side = VERTEX.x * 9.0 + VERTEX.z * 7.0;
	VERTEX.x += sin(TIME * 2.3 + VERTEX.y * 11.0 + side) * down * 0.24 * sway;
	VERTEX.z += cos(TIME * 1.9 + VERTEX.y * 10.0 + side * 1.3) * down * 0.24 * sway;
	up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

vec3 turned(vec3 c, float by) {
	vec4 k = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, k.wz), vec4(c.gb, k.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	vec3 hsv = vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-5)) + by, clamp(d / (q.x + 1e-5) * (1.0 + 0.15 * rainbow), 0.0, 1.0), q.x);
	vec3 w = abs(fract(hsv.xxx + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0);
	return hsv.z * mix(vec3(1.0), clamp(w - 1.0, 0.0, 1.0), hsv.y);
}

void fragment() {
	vec3 c = texture(skin, UV).rgb * tint;
	if (rainbow > 0.001) {
		c = mix(c, turned(c, up * 1.1 - TIME * 0.7), rainbow);
	}
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	ALBEDO = mix(c, vec3(1.0, 0.93, 0.97), edge * 0.35);
	EMISSION = c * glow * (0.35 + 0.5 * edge);
	ROUGHNESS = 0.25;
	SPECULAR = 0.45;
}
