shader_type spatial;
render_mode specular_disabled;
// The rubber of the belts in the factory: arrows that move the way the things go. UV.x = along, one tile = 1; UV.y = across, -1..1.
uniform float clock = 0.0;
uniform vec3 dark : source_color = vec3(0.16, 0.33, 0.33);
uniform vec3 light : source_color = vec3(0.27, 0.50, 0.48);
uniform vec3 arrow : source_color = vec3(1.0, 0.80, 0.36);

void fragment() {
	float along = UV.x - clock;
	float across = abs(UV.y);
	float slat = fract(along * 4.0);
	vec3 c = mix(dark, light, smoothstep(0.0, 0.14, slat) * smoothstep(1.0, 0.86, slat));
	float tip = fract(along + across * 0.20);
	float on = smoothstep(0.40, 0.43, tip) * smoothstep(0.58, 0.55, tip) * smoothstep(0.66, 0.60, across);
	c = mix(c, arrow, on * 0.85);
	ALBEDO = c * (1.0 - 0.35 * smoothstep(0.80, 1.0, across));
	ROUGHNESS = 0.9;
}
