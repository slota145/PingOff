shader_type spatial;
render_mode unshaded, shadows_disabled;
// Glowing crystals and icicles of the cave: one colour below, one above, every facet a bit different, and the light inside breathes.
uniform vec3 low : source_color = vec3(0.2, 0.5, 0.9);
uniform vec3 high : source_color = vec3(0.7, 1.0, 1.0);
uniform float from = 0.0;
uniform float to = 1.8;
uniform float breath = 0.10;
varying float up;
varying float phase;

void vertex() {
	up = smoothstep(from, to, VERTEX.y);
	phase = MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 0.9;
}

void fragment() {
	float facet = dot(NORMAL, normalize(vec3(-0.55, 0.45, 0.70)));
	vec3 color = mix(low, high, up);
	color *= 0.72 + 0.50 * max(facet, 0.0) + breath * sin(TIME * 1.6 + phase);
	color += vec3(0.30) * smoothstep(0.86, 0.98, facet);
	ALBEDO = color;
}
