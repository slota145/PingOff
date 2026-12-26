shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// Falling water and the pool under it: streaks run down along UV.y (metres), rings leave the foot of the fall.
uniform bool pool = false;
uniform vec3 deep : source_color = vec3(0.13, 0.66, 0.72);
uniform vec3 light : source_color = vec3(0.45, 0.90, 0.90);
uniform vec3 foam : source_color = vec3(0.95, 1.0, 1.0);
varying float steep;

void vertex() {
	steep = 1.0 - smoothstep(0.35, 0.95, NORMAL.y);
	if (!pool) {
		VERTEX += NORMAL * 0.035 * sin(UV.y * 5.0 + TIME * 9.0 + UV.x * 7.0) * steep;
	}
}

void fragment() {
	vec3 c;
	if (pool) {
		vec2 p = vec2(UV.x, (1.0 - UV.y) * 1.25);
		float far = length(p);
		float bend = 0.5 * sin(p.x * 3.1 + TIME * 0.8) + 0.4 * sin(p.y * 4.0 - TIME * 0.6);
		c = mix(light, deep, smoothstep(0.4, 2.4, far));
		float ring = sin(far * 8.5 - TIME * 3.2 + bend);
		c = mix(c, foam, smoothstep(0.80, 0.97, ring) * (0.75 - 0.25 * far));
		c = mix(c, foam, 0.8 * (1.0 - smoothstep(0.55, 1.15, far + 0.12 * bend)));
	} else {
		float down = UV.y; // grows towards the top
		float x = UV.x * 22.0;
		float wave = sin(x * 0.55 + sin(down * 0.9 + TIME * 1.3) * 0.8);
		float a = sin(x + 1.3 * wave) * 0.5 + 0.5;
		float b = sin(x * 1.7 + 2.0) * sin(down * mix(3.0, 2.2, steep) + TIME * mix(3.0, 8.0, steep) + 5.0 * a);
		c = mix(deep, light, 0.35 + 0.45 * a);
		c = mix(c, foam, smoothstep(0.30, 0.75, b) * mix(0.35, 0.85, steep));
		c = mix(c, foam, smoothstep(0.80, 1.0, a) * 0.55 * steep);
		// white at both edges of the water
		c = mix(c, foam, smoothstep(0.38, 0.5, abs(UV.x - 0.5)) * 0.7);
	}
	ALBEDO = c;
	EMISSION = c * 0.12;
	ROUGHNESS = 0.2;
	SPECULAR = 0.35;
}
