shader_type spatial;
render_mode cull_disabled;
// The wave that carries the captain of the waves, and his stream of water (stream = 1). UV.x runs across, UV.y along the way the water goes (0..1), COLOR is the water.
uniform float stream = 0.0;
uniform float fade = 0.0;
varying float high;

void vertex() {
	high = UV2.x;
	float w = sin(TIME * 5.0 + UV.y * 9.0 + UV.x * 7.0) * 0.5 + sin(TIME * 8.3 - UV.x * 15.0) * 0.3;
	VERTEX += NORMAL * w * (stream > 0.5 ? 0.10 : 0.07) * (0.3 + high);
}

void fragment() {
	float t = TIME * (stream > 0.5 ? 3.2 : 1.1);
	float bend = sin(UV.x * 21.0 + sin(UV.y * 11.0 - t * 2.0) * 1.3);
	float thread = smoothstep(0.55, 0.95, bend * sin(UV.x * 9.0 + UV.y * 24.0 - t * 9.0) + 0.25 * sin(UV.y * 50.0 - t * 14.0));
	// long white fingers run down from the crest, as on a real breaker
	float finger = 0.5 + 0.5 * sin(UV.x * 44.0 + 1.4 * sin(UV.x * 13.0 + t));
	float lip = smoothstep(0.97 - 0.24 * finger, 1.0 - 0.12 * finger, high + 0.03 * sin(UV.x * 71.0 - t * 7.0));
	// the foam on top has holes the water looks through
	lip *= 0.45 + 0.55 * smoothstep(-0.35, 0.25, sin(UV.x * 37.0 + 2.0 * sin(UV.y * 41.0 - t * 6.0)) * sin(UV.y * 63.0 - t * 9.0 + UV.x * 8.0));
	float streak = smoothstep(0.80, 0.98, sin(UV.x * 58.0 + 2.0 * sin(high * 5.0 + t))) * smoothstep(0.1, 0.5, high) * 0.45;
	float root = 1.0 - smoothstep(0.03, 0.16, high + 0.05 * sin(UV.x * 27.0 + t * 5.0) * sin(UV.y * 31.0));
	float foam = stream > 0.5 ? thread * 0.8 : clamp(max(max(lip, root * 0.8), max(thread * 0.5, streak)), 0.0, 1.0);
	vec3 c = mix(COLOR.rgb, vec3(0.90, 0.99, 1.0), foam);
	ALBEDO = c;
	// light shines through the thin crest
	c = mix(c, vec3(0.45, 0.95, 0.92), 0.35 * smoothstep(0.5, 1.0, high) * (1.0 - foam));
	ROUGHNESS = mix(0.12, 0.7, foam);
	SPECULAR = 0.6;
	float rim = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	EMISSION = c * (0.24 + 0.25 * rim);
	if (fade > 0.001 && fract(sin(dot(floor(FRAGCOORD.xy / 3.0), vec2(12.99, 78.23))) * 43758.5) < fade) {
		discard;
	}
}
