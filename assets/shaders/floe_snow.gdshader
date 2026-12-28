shader_type spatial;
render_mode specular_disabled;
// Snow that sticks to a penguin that has been hit (scripts/world/floe/floe_actor.gd): round dabs like squashed snowballs, laid over the usual look;
// the more, the more and the bigger, and a cap of snow on everything that looks up.

uniform float much : hint_range(0.0, 1.0) = 0.0;
varying vec3 spot;
varying float top;

vec3 dice(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

void vertex() {
	spot = VERTEX * 5.2;
	top = normalize(mat3(MODEL_MATRIX) * NORMAL).y;
	VERTEX += NORMAL * (0.014 + 0.022 * much);
}

void fragment() {
	// the dabs of the eight nearest cells
	vec3 cell = floor(spot - 0.5);
	float edge = -1.0;
	for (int i = 0; i < 8; i++) {
		vec3 one = cell + vec3(float(i & 1), float((i >> 1) & 1), float(i >> 2));
		vec3 chance = dice(one);
		float big = (0.30 + 0.42 * chance.y) * smoothstep(chance.x * 0.9, chance.x * 0.9 + 0.22, much);
		edge = max(edge, big - distance(spot, one + 0.28 + 0.44 * chance.zxy));
	}
	edge = max(edge, (top - 1.12 + 0.75 * much) * 0.7 + 0.06 * sin(spot.x * 5.0) * sin(spot.z * 5.0 + 1.0));
	if (edge < 0.0) {
		discard;
	}
	ALBEDO = mix(vec3(0.50, 0.70, 0.93), vec3(0.93, 0.97, 1.0), smoothstep(0.0, 0.16, edge));
	EMISSION = ALBEDO * 0.10;
	ROUGHNESS = 1.0;
}
