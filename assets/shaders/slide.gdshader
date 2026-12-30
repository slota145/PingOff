shader_type spatial;
// The track of the belly slide: vertex colours; where alpha is 1 it is ice with thin scratches and a shine, elsewhere snow.
uniform float bands = 0.0;
varying vec3 tint;
varying float ice;
// light of lanterns and so on (SlideTheme.glow)
varying vec3 glow;
// the painted edge of the bobsled track
varying float edge;

void vertex() {
	tint = COLOR.rgb;
	ice = COLOR.a;
	glow = CUSTOM0.rgb;
	edge = CUSTOM0.a;
}

float scratch(vec2 p, float angle, float gap) {
	vec2 q = vec2(p.x * cos(angle) - p.y * sin(angle), p.x * sin(angle) + p.y * cos(angle));
	q.x += 0.10 * sin(q.y * 0.9);
	float row = floor(q.x / gap);
	float line = abs(fract(q.x / gap) - 0.5) * gap;
	float piece = sin(q.y * 0.55 + row * 4.7) * sin(q.y * 0.23 + row * 2.3);
	return smoothstep(0.030, 0.0, line) * smoothstep(0.35, 0.65, piece);
}

void fragment() {
	// UV in metres: across and along the track
	float lines = scratch(UV, 0.12, 0.85) + 0.7 * scratch(UV, -0.5, 1.9);
	float cloudy = 0.5 + 0.5 * sin(UV.x * 1.3 + sin(UV.y * 0.31) * 2.0) * sin(UV.y * 0.42);
	vec3 frozen = tint * (0.95 + 0.09 * cloudy) + lines * 0.16;
	// soft blue bands under the ice: one feels how fast it goes
	float band = abs(fract(UV.y / 12.0) - 0.5) * 12.0;
	frozen = mix(frozen, frozen * vec3(0.70, 0.88, 1.0), smoothstep(0.42, 0.30, band) * bands);
	ALBEDO = mix(tint, frozen, ice);
	float stripe = smoothstep(-0.02, 0.02, abs(fract(UV.y / 3.2) - 0.5) - 0.25);
	ALBEDO = mix(ALBEDO, mix(pow(tint, vec3(2.1)), vec3(0.95), stripe), step(0.5, edge));
	// the light also takes away the blue of the shade
	float strong = max(glow.r, max(glow.g, glow.b));
	ALBEDO *= mix(vec3(1.0), 0.35 + 0.65 * glow / max(strong, 0.01), strong * 0.85);
	EMISSION = glow * tint + ALBEDO * 0.12 * step(0.5, edge);
	ROUGHNESS = mix(0.95, 0.16, ice);
	SPECULAR = mix(0.2, 0.5, ice);
}
