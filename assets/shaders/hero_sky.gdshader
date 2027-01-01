shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, fog_disabled, shadows_disabled;
// The morning sky over the city of the heroes, on a big ball round the camera.
uniform vec3 top : source_color = vec3(0.27, 0.58, 0.93);
uniform vec3 middle : source_color = vec3(0.62, 0.84, 0.98);
uniform vec3 low : source_color = vec3(1.0, 0.90, 0.86);
uniform vec3 sun = vec3(0.45, 0.5, -0.74);
varying vec3 d;

void vertex() {
	d = VERTEX;
}

void fragment() {
	vec3 n = normalize(d);
	float h = n.y;
	vec3 c = mix(low, middle, smoothstep(-0.02, 0.20, h));
	c = mix(c, top, smoothstep(0.15, 0.75, h));
	float s = dot(n, normalize(sun));
	c += vec3(1.0, 0.85, 0.55) * (0.30 * pow(max(s, 0.0), 14.0) + smoothstep(0.9975, 0.9985, s) * 0.9);
	// thin high clouds
	vec2 p = n.xz / max(h + 0.12, 0.05);
	float cloud = sin(p.x * 2.1 + sin(p.y * 1.7) * 1.2) * sin(p.y * 2.9 + sin(p.x * 1.3) * 1.4) + 0.5 * sin(p.x * 5.3 + p.y * 3.1);
	c = mix(c, vec3(1.0, 0.985, 0.97), smoothstep(0.35, 1.2, cloud) * smoothstep(0.03, 0.3, h) * 0.45);
	ALBEDO = c;
}
