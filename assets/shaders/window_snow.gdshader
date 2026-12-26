shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Behind the round window of the ice house: a winter sky, two hills and falling snow. flow = how far the snow has come (house.gd moves it).

uniform float flow = 0.0;
uniform float dark = 0.0;

float dice(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 9176.37);
}

float flakes(vec2 uv, float cells, float speed, float size, float seed) {
	vec2 p = uv * cells + vec2(sin(flow * 0.5 + seed) * 0.35, flow * speed);
	vec2 cell = floor(p);
	float r = dice(cell + seed);
	vec2 at = vec2(0.25 + 0.5 * r, 0.25 + 0.5 * dice(cell + seed + 7.7));
	return step(0.35, r) * smoothstep(size, size * 0.55, length(fract(p) - at));
}

void fragment() {
	vec2 uv = UV;
	uv.y = 1.0 - uv.y;
	vec3 color = mix(vec3(0.49, 0.67, 0.84), vec3(0.76, 0.87, 0.94), smoothstep(0.95, 0.25, uv.y));
	float far = 0.36 + 0.05 * sin(uv.x * 6.0 + 1.0);
	float near = 0.24 + 0.07 * sin(uv.x * 7.0 + 3.6);
	color = mix(color, vec3(0.87, 0.93, 0.98), smoothstep(far + 0.012, far, uv.y));
	color = mix(color, vec3(0.97, 0.985, 1.0) - 0.12 * smoothstep(near, near - 0.3, uv.y), smoothstep(near + 0.012, near, uv.y));
	float snow = flakes(uv, 4.0, 0.55, 0.15, 1.0) + flakes(uv, 6.0, 0.62, 0.13, 5.0) * 0.9 + flakes(uv, 9.0, 0.7, 0.12, 9.0) * 0.7;
	color = mix(color, vec3(1.0), clamp(snow, 0.0, 1.0) * 0.95);
	// the edge lies in the shade of the ice ring
	color *= 1.0 - 0.18 * smoothstep(0.40, 0.5, length(UV - 0.5));
	ALBEDO = mix(pow(color, vec3(2.2)), pow(color * vec3(0.30, 0.38, 0.62), vec3(2.2)), dark);
}
