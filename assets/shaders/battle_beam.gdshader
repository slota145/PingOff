shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The rainbow beam: grows from its foot (0) to its end (1), then goes out from the foot on. UV.x = along, UV.y = across; long = metres.

uniform float gone = 0.0;
uniform float long = 4.0;

void fragment() {
	if (UV.x < gone) {
		discard;
	}
	vec3 bands[6] = { vec3(1.0, 0.33, 0.38), vec3(1.0, 0.62, 0.22), vec3(1.0, 0.88, 0.30), vec3(0.40, 0.84, 0.42), vec3(0.30, 0.66, 1.0), vec3(0.68, 0.42, 0.95) };
	vec3 c = bands[int(clamp(UV.y * 6.0, 0.0, 5.0))];
	float light = smoothstep(0.86, 1.0, sin(UV.x * long * 5.0 - TIME * 26.0)) * 0.55;
	light = max(light, smoothstep(0.12, 0.0, UV.x - gone) * step(0.001, gone));
	ALBEDO = pow(mix(c, vec3(1.0), clamp(light, 0.0, 1.0)), vec3(2.2));
	ALPHA = 0.95 * smoothstep(0.0, 0.06, UV.y) * smoothstep(1.0, 0.94, UV.y);
}
