shader_type spatial;
render_mode cull_back;
// Sails full of wind: soft waves run through the belly of the cloth (the further it stands out, the more), and the sun shines through.
uniform float time = 0.0;
uniform float gale = 0.0; // 0..1: a storm shakes it
uniform sampler2D art : source_color, filter_linear_mipmap, repeat_disable, hint_default_white; // a picture from the shipyard (sea_look.gd)
uniform float printed = 0.0;
uniform float shine = 0.26; // how much of the sun comes through
uniform float calm = 0.0; // 1 = no wind in it (the balloon)

void vertex() {
	float run = time * (2.6 + 5.0 * gale);
	float wave = (sin(run + VERTEX.y * 1.1 + VERTEX.x * 0.7) * 0.6 + sin(run * 1.7 - VERTEX.y * 1.9 + VERTEX.x * 1.3) * 0.4) * (1.0 - calm);
	VERTEX.z += VERTEX.z * wave * (0.09 + 0.14 * gale);
	NORMAL = normalize(NORMAL + vec3(0.0, wave * 0.10, 0.0));
}

void fragment() {
	vec3 cloth = mix(COLOR.rgb, texture(art, UV).rgb, printed);
	ALBEDO = cloth;
	EMISSION = cloth * mix(shine, 0.10, calm);
	ROUGHNESS = mix(0.85, 0.5, calm);
}
