shader_type spatial;
render_mode specular_schlick_ggx;
// The sea round the enclosure: light turquoise by the ice, darker further away, soft moving ripples.
uniform sampler2D shore : hint_default_black, filter_linear, repeat_disable;
uniform vec2 size = vec2(24.0); // metres covered by the shore map
uniform vec3 deep : source_color = vec3(0.18, 0.63, 0.75);
uniform vec3 shallow : source_color = vec3(0.36, 0.82, 0.86);
uniform vec3 foam : source_color = vec3(0.86, 0.98, 1.0);
uniform float night = 0.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float ripples(vec2 p, float t) {
	p += 0.35 * vec2(sin(p.y * 1.3 + t * 0.5), cos(p.x * 1.1 - t * 0.4));
	float a = sin(p.x * 1.7 + t * 0.7) * sin(p.y * 2.3 - t * 0.5);
	float b = sin(p.x * 3.1 - p.y * 1.9 + t * 0.9);
	return a * 0.6 + b * 0.4;
}

void fragment() {
	float near = texture(shore, world.xz / size + 0.5).r;
	float r = ripples(world.xz, TIME);
	vec3 c = mix(deep, shallow, smoothstep(0.25, 1.0, near));
	c = mix(c, foam, (smoothstep(0.50, 0.60, r) - smoothstep(0.60, 0.72, r)) * 0.20);
	// rings that slowly leave the shore
	float ring = sin((1.0 - near) * 26.0 - TIME * 1.1 + r * 0.8);
	c = mix(c, foam, smoothstep(0.80, 0.95, ring) * smoothstep(0.62, 0.98, near) * 0.55);
	ALBEDO = c * mix(vec3(1.0), vec3(0.30, 0.36, 0.62), night);
	ROUGHNESS = 0.25;
	SPECULAR = 0.3;
}
