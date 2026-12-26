shader_type spatial;
render_mode unshaded, cull_disabled;
// Under the ice: the sandy bottom with dancing nets of light, or (roof = 1) the ice seen from below.
uniform float roof = 0.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float net(vec2 p, float t) {
	p += 0.5 * vec2(sin(p.y * 0.9 + t), cos(p.x * 0.8 - t * 0.8));
	float a = abs(sin(p.x * 1.1 + sin(p.y * 0.7 + t * 0.6)));
	float b = abs(sin(p.y * 1.3 + sin(p.x * 0.9 - t * 0.5)));
	return pow(1.0 - min(a, b), 7.0);
}

void fragment() {
	float light = net(world.xz * 0.8, TIME);
	float dunes = 0.5 + 0.5 * sin(world.z * 1.4 + 1.2 * sin(world.x * 0.5));
	vec3 sand = mix(vec3(0.47, 0.70, 0.74), vec3(0.58, 0.79, 0.78), dunes) + light * vec3(0.20, 0.26, 0.22);
	float glow = 0.5 + 0.5 * sin(world.x * 0.35 + 1.7 * sin(world.z * 0.17));
	vec3 ice = mix(vec3(0.42, 0.80, 0.95), vec3(0.80, 0.96, 1.0), glow) + light * 0.25;
	vec3 color = mix(sand, ice, roof);
	ALBEDO = pow(clamp(color, 0.0, 1.0), vec3(2.2));
}
