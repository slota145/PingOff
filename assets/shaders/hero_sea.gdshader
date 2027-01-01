shader_type spatial;
// The bay of the city of the heroes: light by the shore, soft moving patterns, white rims.
uniform vec3 deep : source_color = vec3(0.16, 0.58, 0.80);
uniform vec3 shallow : source_color = vec3(0.42, 0.85, 0.92);
varying vec3 w;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float waves(vec2 p, float t) {
	p += 0.6 * vec2(sin(p.y * 0.9 + t * 0.6), cos(p.x * 0.8 - t * 0.5));
	return sin(p.x * 1.1 + t * 0.7) * sin(p.y * 1.4 - t * 0.5) * 0.6 + 0.4 * sin(p.x * 2.1 - p.y * 1.3 + t);
}

void fragment() {
	float far = smoothstep(60.0, 320.0, length(w - CAMERA_POSITION_WORLD));
	float near = smoothstep(60.0, 0.0, w.z - 292.0);
	float r = waves(w.xz * 0.45, TIME);
	float big = waves(w.xz * 0.07, TIME * 0.3);
	vec3 c = mix(deep, shallow, clamp(near * 0.7 + 0.22 + big * 0.22, 0.0, 1.0));
	c = mix(c, vec3(0.93, 1.0, 1.0), smoothstep(0.50, 0.60, r) * smoothstep(0.74, 0.62, r) * 0.45 * (1.0 - far));
	float rim = sin((w.z - 292.0) * 1.1 - TIME * 1.3 + r);
	c = mix(c, vec3(1.0), smoothstep(0.6, 0.9, rim) * smoothstep(9.0, 1.0, w.z - 292.0) * 0.6);
	ALBEDO = c;
	ROUGHNESS = 0.2;
	SPECULAR = 0.4;
}
