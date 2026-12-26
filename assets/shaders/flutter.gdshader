shader_type spatial;
render_mode cull_disabled;
// Cloth in the wind (flags, a sail): stays still at the pivot of the mesh and waves more and more in the direction "grow".
uniform vec3 grow = vec3(1.0, 0.0, 0.0);
uniform vec3 way = vec3(0.0, 0.0, 1.0); // where the waves go
uniform float high = 0.16;
uniform float waves = 6.0;
uniform float time = 0.0;
uniform float wind = 0.0; // stronger after a tap

void vertex() {
	float far = max(0.0, dot(VERTEX, grow));
	float wave = sin(far * waves - time * 7.0 + dot(VERTEX, vec3(1.3, 1.7, 0.6)));
	float slope = cos(far * waves - time * 7.0 + dot(VERTEX, vec3(1.3, 1.7, 0.6)));
	float much = min(far, 1.4) * high * (1.0 + wind);
	VERTEX += way * wave * much;
	NORMAL = normalize(NORMAL - grow * slope * much * waves * sign(dot(NORMAL, way) + 0.0001));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	EMISSION = COLOR.rgb * 0.22; // the light comes through
	ROUGHNESS = 0.8;
}
