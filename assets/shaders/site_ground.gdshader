shader_type spatial;
// The ground of the building site: heights and looks come from two small pictures the game changes (site_ground.gd). Snow on top, earth below, layers in the walls of holes.
uniform sampler2D high : filter_nearest, repeat_disable;
uniform sampler2D look : filter_linear, repeat_disable; // earth, sand, road, stone
uniform vec2 half_size = vec2(32.0, 26.0);
uniform float step_size = 0.5;
varying vec3 at;

float tall(ivec2 p) {
	return texelFetch(high, clamp(p, ivec2(0), textureSize(high, 0) - 1), 0).r;
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	ivec2 p = ivec2(round((at.xz + half_size) / step_size));
	float h = tall(p);
	VERTEX.y += h;
	at.y = h;
	NORMAL = normalize(vec3(tall(p - ivec2(1, 0)) - tall(p + ivec2(1, 0)), 2.0 * step_size, tall(p - ivec2(0, 1)) - tall(p + ivec2(0, 1))));
}

float dice(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 uv = ((at.xz + half_size) / step_size + 0.5) / vec2(textureSize(look, 0));
	vec4 what = texture(look, uv);
	float big = noise(at.xz * 0.45);
	float fine = noise(at.xz * 2.6);
	float grain = noise(at.xz * 9.0);
	vec3 snow = mix(vec3(0.81, 0.89, 0.97), vec3(0.90, 0.94, 0.98), smoothstep(0.2, 0.8, big * 0.6 + fine * 0.4));
	vec3 earth = mix(vec3(0.60, 0.43, 0.30), vec3(0.76, 0.58, 0.42), fine * 0.55 + big * 0.45);
	earth *= 0.93 + 0.10 * smoothstep(0.35, 0.75, grain);
	// what one sees in the walls of a hole
	float deep = -at.y + (fine - 0.5) * 0.35;
	earth = mix(earth, earth * vec3(1.10, 1.02, 0.90), smoothstep(0.7, 0.85, deep) * (1.0 - smoothstep(1.5, 1.65, deep)));
	earth = mix(earth, earth * vec3(0.82, 0.78, 0.80), smoothstep(1.5, 1.65, deep) * (1.0 - smoothstep(2.4, 2.55, deep)));
	earth = mix(earth, vec3(0.44, 0.40, 0.44) * (0.85 + 0.3 * grain), smoothstep(2.4, 2.55, deep));
	vec3 sand = mix(vec3(0.88, 0.68, 0.36), vec3(0.97, 0.82, 0.52), fine * 0.6 + grain * 0.4);
	vec3 road = vec3(0.27, 0.29, 0.35) * (0.92 + 0.16 * grain);
	vec3 stone = vec3(0.74, 0.75, 0.78) * (0.95 + 0.08 * fine);
	float edge = (fine - 0.5) * 0.34 + (big - 0.5) * 0.3 + (grain - 0.5) * 0.06;
	vec3 c = snow;
	c = mix(c, earth, max(smoothstep(0.38, 0.52, what.r + edge * 0.8), smoothstep(0.18, 0.30, -at.y)));
	c = mix(c, sand, smoothstep(0.38, 0.52, what.g + edge * 0.6));
	c = mix(c, road, smoothstep(0.42, 0.52, what.b + edge * 0.15));
	c = mix(c, stone, smoothstep(0.42, 0.52, what.a + edge * 0.15));
	c *= mix(1.0, 0.72, clamp(-at.y / 3.0, 0.0, 1.0)); // darker down there
	ALBEDO = pow(c, vec3(2.2)); // the colours above are written as on a screen
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}
