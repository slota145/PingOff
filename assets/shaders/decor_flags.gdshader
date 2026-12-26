shader_type spatial;
// The flags of the bay: UV.y = how free the cloth is (0 at the rope, 1 at the point), UV.x = which flag.
uniform float time = 0.0;
uniform float wind = 0.0; // 0 = a breeze, 1 = after a tap

void vertex() {
	float turn = time + UV.x * 5.0 - UV.y * 2.2;
	float much = UV.y * mix(0.07, 0.17, wind);
	VERTEX.z += sin(turn) * much + UV.y * UV.y * wind * 0.16;
	VERTEX.x += sin(turn * 0.6 + 1.0) * much * 0.35;
	VERTEX.y += UV.y * UV.y * wind * 0.10;
	NORMAL = normalize(NORMAL + vec3(0.0, cos(turn) * much * 5.0 * sign(NORMAL.z), 0.0));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	EMISSION = COLOR.rgb * 0.18; // the light comes through
	ROUGHNESS = 0.8;
}
