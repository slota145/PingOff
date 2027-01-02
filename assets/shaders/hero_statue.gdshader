shader_type spatial;
render_mode unshaded;
// The statue of the hero: snow, bronze, silver, gold, crystal or rainbow. The light is painted here, so the face keeps its shape in every stuff.

uniform vec3 dark : source_color = vec3(0.5);
uniform vec3 light : source_color = vec3(1.0);
uniform float shine = 0.5;
uniform float rainbow = 0.0;
uniform vec3 sun = vec3(0.50, 0.66, 0.56);

varying vec3 world;
varying vec3 normal_;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_ = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	vec3 n = normalize(normal_);
	vec3 see = normalize(CAMERA_POSITION_WORLD - world);
	vec3 s = normalize(sun);
	float lit = dot(n, s) * 0.5 + 0.5;
	vec3 color = mix(dark, light, smoothstep(0.15, 0.95, lit));
	if (rainbow > 0.5) {
		vec3 wave = 0.5 + 0.5 * cos(6.2832 * (world.y * 0.13 - TIME * 0.12 + vec3(0.0, 0.33, 0.67)));
		color = mix(vec3(0.35, 0.22, 0.5), vec3(1.0), 0.35 + 0.35 * lit) * (0.45 + 0.75 * wave);
	}
	// the sky and the snow mirrored in it
	vec3 r = reflect(-see, n);
	float band = smoothstep(0.05, 0.25, r.y) * (1.0 - smoothstep(0.45, 0.75, r.y));
	color += shine * 0.35 * band * light;
	color += shine * pow(max(dot(r, s), 0.0), 24.0) * vec3(1.0, 0.97, 0.88);
	color += shine * 0.45 * pow(1.0 - max(dot(n, see), 0.0), 3.0) * mix(light, vec3(1.0), 0.5);
	ALBEDO = color;
}
