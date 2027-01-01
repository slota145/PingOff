shader_type spatial;
render_mode unshaded, shadows_disabled, cull_front, depth_draw_never, fog_disabled;
// The sky of the open sea on a big ball round the camera: colours, puffy clouds, a sun or a moon, stars and an aurora.
uniform vec3 top : source_color = vec3(0.22, 0.60, 0.90);
uniform vec3 middle : source_color = vec3(0.50, 0.80, 0.97);
uniform vec3 horizon : source_color = vec3(0.70, 0.88, 0.97);
uniform vec3 cloud : source_color = vec3(1.0);
uniform vec3 shade : source_color = vec3(0.80, 0.89, 0.97);
uniform vec3 light_way = vec3(0.35, 0.22, 0.9);
uniform vec3 light : source_color = vec3(1.0, 0.95, 0.75);
uniform float disc = 0.0;   // how clearly the sun or moon is seen
uniform float stars = 0.0;
uniform float aurora = 0.0;
uniform float clock = 0.0;
uniform float flash = 0.0;  // lightning: the clouds light up for a moment
varying vec3 way;

void vertex() {
	way = VERTEX;
}

float dots(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float soft(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dots(i), dots(i + vec2(1.0, 0.0)), f.x), mix(dots(i + vec2(0.0, 1.0)), dots(i + vec2(1.0, 1.0)), f.x), f.y);
}

float puffs(vec2 p) {
	return soft(p) * 0.58 + soft(p * 2.3 + 7.0) * 0.28 + soft(p * 5.1 + 3.0) * 0.14;
}

// how thick the clouds are here, and how dark
vec2 heap(float a, float y) {
	float x = a * 3.2 + clock * 0.004;
	float body = puffs(vec2(x * 2.0, y * 13.0)) + puffs(vec2(x, 2.0) * 1.3) * 0.55 - y * 3.1 - 0.34;
	return vec2(body, body - puffs(vec2(x * 2.0 + 0.10, y * 13.0 + 0.7)) * 0.42 + 0.22);
}

void fragment() {
	vec3 d = normalize(way);
	float y = max(d.y, 0.0);
	vec3 c = mix(horizon, middle, smoothstep(0.0, 0.16, y));
	c = mix(c, top, smoothstep(0.14, 0.75, y));
	vec3 sun = normalize(light_way);
	float near = max(dot(d, sun), 0.0);
	c = mix(c, light, pow(near, 7.0) * 0.40 * disc);
	if (stars > 0.01) {
		vec2 g = vec2(atan(d.x, d.z) * 26.0, d.y * 34.0);
		vec2 k = floor(g);
		float r = dots(k);
		float s = smoothstep(0.20 * r + 0.03, 0.0, length(fract(g) - 0.5)) * step(0.80, dots(k + 9.0));
		c += s * stars * smoothstep(0.03, 0.2, y) * (0.7 + 0.3 * sin(clock * 2.0 + r * 40.0));
	}
	if (aurora > 0.01) {
		float a = atan(d.x, d.z);
		float band = sin(a * 3.0 + clock * 0.10) * 0.07 + sin(a * 7.0 - clock * 0.17) * 0.03 + 0.26;
		float curtain = smoothstep(band - 0.015, band + 0.02, y) * smoothstep(band + 0.36, band, y) * (0.60 + 0.40 * sin(a * 46.0 + sin(a * 9.0 + clock * 0.4) * 3.0));
		c += mix(vec3(0.10, 0.85, 0.50), vec3(0.45, 0.30, 0.85), smoothstep(0.0, 0.3, y - band)) * curtain * aurora * 0.55;
	}
	c = mix(c, light, smoothstep(0.9962, 0.9970, near) * smoothstep(0.4, 0.9, disc));
	// big puffy clouds stand low over the sea; where the circle closes two pictures melt into each other
	float round_ = atan(d.x, d.z);
	vec2 one = heap(round_, y);
	if (round_ > 2.4) {
		one = mix(one, heap(round_ - TAU, y), smoothstep(2.4, PI, round_));
	}
	float there = smoothstep(0.10, 0.16, one.x) * smoothstep(-0.01, 0.02, d.y);
	c = mix(c, mix(cloud, shade, smoothstep(0.10, 0.52, one.y)), there * 0.92);
	c = mix(horizon, c, smoothstep(-0.01, 0.07, d.y));
	ALBEDO = mix(c, vec3(0.86, 0.90, 1.0), flash * (0.30 + 0.35 * there));
}
