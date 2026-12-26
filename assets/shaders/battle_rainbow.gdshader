shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The rainbow of the unicorn: grows from its foot (0) to its end (1), then goes out from the foot on. UV.x = along, UV.y = across.

uniform float grown = 1.0;
uniform float gone = 0.0;

void fragment() {
	if (UV.x > grown || UV.x < gone) {
		discard;
	}
	vec3 bands[5] = { vec3(1.0, 0.45, 0.60), vec3(1.0, 0.80, 0.35), vec3(0.42, 0.86, 0.60), vec3(0.40, 0.68, 1.0), vec3(0.68, 0.50, 0.96) };
	vec3 c = bands[int(clamp(UV.y * 5.0, 0.0, 4.0))];
	float edge = smoothstep(0.10, 0.0, grown - UV.x) * step(grown, 0.999) + smoothstep(0.08, 0.0, UV.x - gone) * step(0.001, gone);
	ALBEDO = pow(mix(c, vec3(1.0), clamp(edge, 0.0, 1.0) * 0.8), vec3(2.2));
	ALPHA = 0.92;
}
