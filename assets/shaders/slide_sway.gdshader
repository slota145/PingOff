shader_type spatial;
render_mode cull_disabled;
// Painted plants that wave to and fro under the sea: the higher, the more.
uniform float much = 0.10;
uniform float quick = 1.3;
varying vec3 tint;

void vertex() {
	tint = COLOR.rgb;
	vec3 root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float up = max(VERTEX.y, 0.0);
	float t = TIME * quick + root.x * 0.7 + root.z * 0.45 - up * 0.55;
	VERTEX.x += much * up * sin(t);
	VERTEX.z += much * 0.6 * up * cos(t * 0.8);
}

void fragment() {
	ALBEDO = tint;
	NORMAL = mix(NORMAL, normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz), 0.5);
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
