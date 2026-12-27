shader_type spatial;
render_mode specular_disabled;
// Things on the island painted with vertex colours (tools/blender/floe_kit.py). Alpha: 0 plain, 0..0.5 moves in the wind, 0.55..0.75 takes the custom
// colour of the instance (containers, sweets), 0.8 to 1 shines by itself (windows, crystals).
// Gliders (scripts/world/floe/floe_glider.gd): what moves in the wind goes up and down, as far as the paint says.
uniform float flaps = 0.0;
uniform float flap_speed = 6.0;
uniform float flap_waves = 0.0;
varying float shines;
varying vec3 paint;

void vertex() {
	float a = COLOR.a;
	shines = step(0.78, a);
	paint = COLOR.rgb * (a > 0.52 && a < 0.76 ? INSTANCE_CUSTOM.rgb : vec3(1.0));
	float wind = a < 0.5 ? a * 2.0 : 0.0;
	float own = MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 2.3;
	VERTEX.y += wind * flaps * sin(TIME * flap_speed + VERTEX.z * flap_waves);
	wind *= step(flaps, 0.0);
	VERTEX.x += wind * 0.10 * sin(TIME * 2.4 + own + VERTEX.y);
}

void fragment() {
	ALBEDO = paint * (1.0 - 0.75 * shines);
	EMISSION = paint * shines * 0.75;
	ROUGHNESS = 0.85;
}
