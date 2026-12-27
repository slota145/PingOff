shader_type spatial;
render_mode specular_disabled;
// Tiny penguins in the stands of the football stadium (scripts/world/football/football_stadium.gd), all drawn at once.
// Alpha of the vertex colour: 1 = as painted, 0.6 = the coat, 0.3 = the scarf. INSTANCE_CUSTOM: which coat + 8 * which scarf, own rhythm 0..1,
// place around the pitch 0..1 (for the wave), how keen 0..1.
uniform float beat = 0.0; // grows with the time, faster when they are happy
uniform float joy : hint_range(0.0, 1.0) = 0.0;
uniform float front = -1.0; // where the wave is, 0..1 around the pitch; below zero: none
uniform float light = 0.10; // a little light of their own (more at night)
uniform vec3 coat0 : source_color = vec3(0.20, 0.22, 0.32);
uniform vec3 coat1 : source_color = vec3(0.24, 0.55, 0.90);
uniform vec3 coat2 : source_color = vec3(0.97, 0.52, 0.66);
uniform vec3 coat3 : source_color = vec3(0.22, 0.68, 0.62);
uniform vec3 coat4 : source_color = vec3(0.60, 0.50, 0.88);
uniform vec3 blue : source_color = vec3(0.16, 0.48, 0.95);
uniform vec3 red : source_color = vec3(0.93, 0.20, 0.20);

varying vec3 paint;

void vertex() {
	float which = mod(INSTANCE_CUSTOM.x, 8.0);
	vec3 coat = which < 0.5 ? coat0 : which < 1.5 ? coat1 : which < 2.5 ? coat2 : which < 3.5 ? coat3 : coat4;
	vec3 scarf = INSTANCE_CUSTOM.x > 7.5 ? red : blue;
	paint = COLOR.a > 0.8 ? COLOR.rgb : COLOR.rgb * (COLOR.a > 0.45 ? coat : scarf);
	float own = INSTANCE_CUSTOM.y * 6.2832;
	float keen = 0.6 + 0.4 * INSTANCE_CUSTOM.w;
	float near = abs(INSTANCE_CUSTOM.z - front);
	float wave = front < 0.0 ? 0.0 : 1.0 - smoothstep(0.0, 0.10, near);
	float up = max(wave, joy * keen * abs(sin(beat + own)));
	// wings: hanging a little when calm, high up when happy
	float wing = smoothstep(0.19, 0.26, abs(VERTEX.x)) * step(0.2, VERTEX.y) * step(COLOR.a, 0.8) * step(0.45, COLOR.a);
	float side = sign(VERTEX.x);
	float lift = wing * (0.35 + 0.16 * sin(beat * 0.9 + own) + 1.55 * max(wave, joy * (0.75 + 0.25 * sin(beat * 2.0 + own))));
	vec2 arm = vec2(abs(VERTEX.x) - 0.21, VERTEX.y - 0.47);
	arm = vec2(arm.x * cos(lift) - arm.y * sin(lift), arm.x * sin(lift) + arm.y * cos(lift));
	VERTEX.xy = mix(VERTEX.xy, vec2(side * (0.21 + arm.x), 0.47 + arm.y), wing);
	// swaying, squashing before the jump, jumping
	float sway = (0.07 + 0.08 * joy) * sin(beat * 0.5 + own);
	VERTEX.x += sway * VERTEX.y;
	VERTEX.y *= 1.0 + 0.10 * (up - 0.35 * joy);
	VERTEX.y += 0.34 * up;
}

void fragment() {
	ALBEDO = paint;
	EMISSION = paint * light;
	ROUGHNESS = 0.9;
}
