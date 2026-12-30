shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Water in the holes of the building site: light where it is shallow, dark blue where it is deep, foam at the bank, rings that wander.
uniform sampler2D high : filter_nearest, repeat_disable; // the heights of the ground (site_ground_view.gd)
uniform vec2 half_size = vec2(32.0, 26.0);
uniform float step_size = 0.5;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	at.y += 0.035 * sin(at.x * 1.9 + TIME * 1.7) * cos(at.z * 1.6 - TIME * 1.3);
}

float tall(vec2 p) {
	vec2 c = (p + half_size) / step_size;
	ivec2 i = ivec2(floor(c));
	vec2 f = c - vec2(i);
	return mix(mix(texelFetch(high, i, 0).r, texelFetch(high, i + ivec2(1, 0), 0).r, f.x), mix(texelFetch(high, i + ivec2(0, 1), 0).r, texelFetch(high, i + ivec2(1, 1), 0).r, f.x), f.y);
}

void fragment() {
	vec2 p = at.xz;
	float deep = at.y - tall(p);
	vec2 q = p + 0.3 * vec2(sin(p.y * 1.9 + TIME * 0.7), cos(p.x * 1.7 - TIME * 0.6));
	float r = sin(q.x * 2.6 + TIME * 1.1) * sin(q.y * 3.1 - TIME * 0.8) * 0.6 + sin(q.x * 4.3 - q.y * 2.7 + TIME * 1.3) * 0.4;
	vec3 c = mix(vec3(0.50, 0.90, 0.96), vec3(0.10, 0.58, 0.88), smoothstep(0.05, 1.1, deep));
	c = mix(c, vec3(0.05, 0.40, 0.76), smoothstep(1.1, 2.6, deep));
	c = mix(c, vec3(0.92, 1.0, 1.0), (smoothstep(0.42, 0.54, r) - smoothstep(0.56, 0.70, r)) * 0.45);
	float edge = 0.10 + 0.05 * r;
	float foam = 1.0 - smoothstep(edge, edge + 0.07, deep);
	c = mix(c, vec3(1.0), foam * 0.9);
	ALBEDO = pow(c, vec3(2.2));
	ALPHA = mix(0.80, 0.93, smoothstep(0.1, 1.2, deep));
	ROUGHNESS = 0.18;
	SPECULAR = 0.45;
}
