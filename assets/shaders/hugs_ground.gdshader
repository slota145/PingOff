shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// The endless ground of the hug game: colours by the place in the world, no pictures. One plane goes along with the player.
// kind: 0 snow, 1 icing with sprinkles, 2 sand, 3 carpet, 4 the moon.

uniform vec3 base : source_color = vec3(0.95);
uniform vec3 patch_color : source_color = vec3(0.85); // big soft patches
uniform vec3 grain : source_color = vec3(1.0); // little dots, sparkles, threads
uniform vec3 mark : source_color = vec3(0.8); // small marks here and there
uniform int kind = 0;

varying highp vec2 at;

float hash(highp vec2 p) {
	p = fract(p * vec2(0.1031, 0.1130));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.0);
}

float noise(highp vec2 p) {
	highp vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float big = noise(at * vec2(0.17, 0.26) + 7.0) * 0.65 + noise(at * vec2(0.45, 0.72)) * 0.35;
	vec3 c = mix(base, patch_color, smoothstep(0.42, 0.72, big));
	// one small thing in some squares: a dimple, a sprinkle, a tuft, a pock
	highp vec2 g = at * (kind == 4 ? 0.9 : kind == 1 ? 1.3 : 0.62);
	highp vec2 cell = floor(g);
	float luck = hash(cell + 11.0);
	vec2 q = fract(g) - vec2(0.3 + 0.4 * luck, 0.3 + 0.4 * hash(cell + 3.0));
	if (kind == 1) {
		float a = luck * 40.0;
		vec2 d = vec2(cos(a), sin(a));
		float bar = max(abs(dot(q, d)) - 0.075, abs(dot(q, vec2(-d.y, d.x))) - 0.018);
		vec3 sweet = 0.62 + 0.38 * cos(vec3(0.0, 2.1, 4.2) + luck * 60.0);
		c = mix(c, sweet, (1.0 - smoothstep(0.0, 0.02, bar)) * step(0.62, luck) * 0.8);
	} else if (kind == 2) {
		float wave = sin((at.y + noise(at * 0.35) * 4.0) * 5.2);
		c = mix(c, mark, smoothstep(0.55, 1.0, wave) * smoothstep(0.35, 0.65, noise(at * 0.12 + 31.0)) * 0.35);
	} else {
		float r = length(q * vec2(1.0, kind == 4 ? 1.0 : 2.4));
		float size = 0.05 + 0.13 * fract(luck * 7.0);
		float in_ = 1.0 - smoothstep(size * 0.75, size, r);
		c = mix(c, mark, in_ * step(kind == 4 ? 0.45 : 0.66, luck) * 0.75);
		if (kind == 4) {
			c = mix(c, base * 1.12, (1.0 - smoothstep(size, size * 1.35, length(q - vec2(0.0, 0.03)))) * (1.0 - in_) * step(0.45, luck) * 0.7);
		}
	}
	// fine grain
	if (kind == 3) {
		vec2 t = at * 9.0;
		c = mix(c, grain, 0.16 * abs(sin(t.x * 3.1416) * sin(t.y * 3.1416)) + 0.22 * hash(floor(at * 18.0)));
	} else {
		highp vec2 fine = at * 9.0;
		float dot_ = hash(floor(fine) + 5.0);
		c = mix(c, grain, step(0.955, dot_) * (1.0 - smoothstep(0.10, 0.30, length(fract(fine) - 0.5))) * 0.8);
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
