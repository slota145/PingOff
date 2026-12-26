shader_type spatial;
render_mode unshaded;
// Slow friendly lava: UV.y runs down the stream (metres), UV.x across it from -1 to 1 (the edge is darker). hot = 1 while it bursts.
uniform float hot = 0.0;
uniform float speed = 0.5;

float blobs(vec2 p, float t) {
	p += 0.35 * vec2(sin(p.y * 2.1 + t), sin(p.x * 2.7 - t * 0.7));
	return 0.5 + 0.25 * (sin(p.x * 3.1 + 1.3 * sin(p.y * 1.7)) + sin(p.y * 3.7 + 1.1 * sin(p.x * 2.3 + t * 0.5)));
}

void fragment() {
	float n = blobs(vec2(UV.x * 0.9, UV.y - TIME * speed) * 1.5, TIME * 0.6);
	float middle = 1.0 - UV.x * UV.x;
	float light = smoothstep(0.05, 0.95, n * 0.75 + middle * 0.45 - 0.1 + hot * 0.25);
	vec3 color = mix(vec3(0.86, 0.20, 0.06), vec3(1.0, 0.50, 0.08), smoothstep(0.0, 0.45, light));
	color = mix(color, vec3(1.0, 0.80, 0.22), smoothstep(0.55, 0.85, light));
	color = mix(color, vec3(1.0, 0.95, 0.60), smoothstep(0.88, 1.0, light) * 0.8);
	color *= 1.0 + 0.05 * sin(TIME * 2.0);
	ALBEDO = pow(clamp(color, 0.0, 1.0), vec3(2.2));
}
