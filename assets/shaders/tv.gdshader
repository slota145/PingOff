shader_type spatial;
render_mode unshaded, shadows_disabled;
// The television of the ice house. channel: 0 off, 1 the sea, 2 a dancing penguin, 3 a rocket, 4 a party, 5 the sun; fuzz = snow between two channels.

uniform int channel = 0;
uniform float fuzz = 0.0;
uniform float clock = 0.0;

float dice(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 9176.37);
}

float egg(vec2 p, vec2 size) {
	return smoothstep(1.06, 0.98, length(p / size));
}

mat2 turned(float a) {
	return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
}

vec3 fish(vec3 color, vec2 p, vec3 skin) {  // looks to the right
	float tail = step(p.x, -0.07) * step(-0.17, p.x) * smoothstep(0.0, 0.01, -(p.x + 0.07) * 0.9 + 0.01 - abs(p.y));
	color = mix(color, skin * 0.78, tail);
	color = mix(color, skin, egg(p, vec2(0.115, 0.07)));
	color = mix(color, vec3(1.0), egg(p - vec2(0.055, 0.018), vec2(0.020)));
	return mix(color, vec3(0.1), egg(p - vec2(0.060, 0.018), vec2(0.011)));
}

vec3 sea(vec2 p) {
	vec3 color = mix(vec3(0.08, 0.36, 0.62), vec3(0.42, 0.82, 0.92), p.y + 0.5);
	color += 0.05 * sin(p.x * 14.0 + p.y * 9.0 + clock * 1.4);
	color = mix(color, vec3(0.93, 0.82, 0.58), smoothstep(0.012, 0.0, p.y + 0.38 + 0.03 * sin(p.x * 8.0)));
	for (int i = 0; i < 3; i++) {
		float x = -0.42 + 0.38 * float(i);
		float bend = 0.03 * sin(p.y * 14.0 + clock * 2.0 + float(i));
		float high = 0.04 + 0.10 * float(i % 2);
		color = mix(color, vec3(0.20, 0.62, 0.40), step(p.y, high - 0.1) * step(-0.42, p.y) * smoothstep(0.026, 0.018, abs(p.x - x - bend)));
	}
	for (int i = 0; i < 4; i++) {
		float n = float(i);
		float way = i % 2 == 0 ? 1.0 : -1.0;
		float x = mod(clock * (0.16 + 0.05 * n) + n * 0.47, 1.7) - 0.85;
		vec2 at = p - vec2(x * way, 0.30 - 0.18 * n + 0.03 * sin(clock * 2.0 + n * 2.0));
		vec3 skin = i == 0 ? vec3(1.0, 0.50, 0.32) : i == 1 ? vec3(1.0, 0.82, 0.30) : i == 2 ? vec3(0.95, 0.50, 0.70) : vec3(0.62, 0.86, 0.42);
		color = fish(color, vec2(at.x * way, at.y) / (1.0 + 0.25 * n), skin);
	}
	for (int i = 0; i < 5; i++) {
		float n = float(i);
		vec2 at = vec2(-0.45 + 0.21 * n + 0.02 * sin(clock * 3.0 + n), mod(clock * 0.18 + n * 0.27, 1.1) - 0.55);
		float d = length(p - at) / (0.014 + 0.006 * mod(n, 3.0));
		color = mix(color, vec3(0.92, 1.0, 1.0), smoothstep(1.15, 1.0, d) * (0.35 + 0.5 * smoothstep(0.6, 0.95, d)));
	}
	return color;
}

vec3 penguin(vec2 p) {
	vec3 color = mix(vec3(0.99, 0.90, 0.72), vec3(0.56, 0.82, 0.95), smoothstep(-0.2, 0.4, p.y));
	color = mix(color, vec3(0.96, 0.99, 1.0), smoothstep(0.01, 0.0, p.y + 0.24 - 0.05 * sin(p.x * 5.0 + 1.0)));
	float beat = clock * 5.2;
	float up = abs(sin(beat)) * 0.07;
	p.y -= up - 0.03;
	p = turned(0.16 * sin(beat)) * (p + vec2(0.0, 0.3)) - vec2(0.0, 0.3);
	vec3 dark = vec3(0.20, 0.23, 0.32);
	for (int i = 0; i < 2; i++) {
		float side = i == 0 ? -1.0 : 1.0;
		color = mix(color, vec3(1.0, 0.62, 0.18), egg(p - vec2(0.085 * side, -0.33 - up * 0.5), vec2(0.075, 0.03)));
		vec2 wing = turned(side * (0.9 + 0.7 * sin(beat * 2.0 + float(i)))) * (p - vec2(0.17 * side, -0.02));
		color = mix(color, dark, egg(wing - vec2(0.0, -0.10), vec2(0.045, 0.125)));
	}
	color = mix(color, dark, egg(p - vec2(0.0, -0.13), vec2(0.21, 0.21)));
	color = mix(color, vec3(0.99, 0.95, 0.87), egg(p - vec2(0.0, -0.16), vec2(0.155, 0.17)));
	color = mix(color, dark, egg(p - vec2(0.0, 0.16), vec2(0.18, 0.165)));
	for (int i = 0; i < 2; i++) {
		float side = i == 0 ? -1.0 : 1.0;
		color = mix(color, vec3(0.99, 0.95, 0.87), egg(p - vec2(0.070 * side, 0.135), vec2(0.082, 0.105)));
		float blink = step(0.06, fract(clock * 0.37));
		color = mix(color, vec3(0.08), egg(p - vec2(0.075 * side, 0.155), vec2(0.026, 0.004 + 0.032 * blink)));
		color = mix(color, vec3(1.0), egg(p - vec2(0.075 * side + 0.009, 0.170), vec2(0.009)) * blink);
	}
	color = mix(color, vec3(1.0, 0.62, 0.18), egg(p - vec2(0.0, 0.10), vec2(0.045, 0.026)));
	color = mix(color, vec3(0.89, 0.25, 0.22), egg(p - vec2(0.0, 0.005), vec2(0.165, 0.040)));
	return mix(color, vec3(0.80, 0.20, 0.18), egg(p - vec2(0.09, -0.07), vec2(0.035, 0.085)));
}

vec3 rocket(vec2 p) {
	vec3 color = mix(vec3(0.10, 0.09, 0.28), vec3(0.30, 0.16, 0.45), p.x + 0.5);
	for (int i = 0; i < 2; i++) {  // stars that fly past
		vec2 q = p * (6.0 + 4.0 * float(i)) + vec2(clock * (1.6 - 0.6 * float(i)), float(i) * 3.3);
		float r = dice(floor(q));
		color += step(0.62, r) * smoothstep(0.10, 0.03, length(fract(q) - 0.3 - 0.4 * vec2(r, fract(r * 7.0)))) * vec3(1.0, 0.95, 0.8);
	}
	vec2 moon = p - vec2(0.95 - mod(clock * 0.09, 1.9), 0.24);
	color = mix(color, vec3(0.98, 0.72, 0.42) - 0.14 * step(0.0, sin(moon.y * 60.0 + moon.x * 12.0)), egg(moon, vec2(0.13)));
	color = mix(color, vec3(0.65, 0.88, 0.95), egg(moon * turned(0.3), vec2(0.23, 0.045)) * (1.0 - egg(moon * turned(0.3), vec2(0.17, 0.025))) * step(moon.y, 0.03 + 0.3 * moon.x));
	p -= vec2(0.03 * sin(clock * 1.7), -0.08 + 0.05 * sin(clock * 2.3));
	p = turned(-0.18) * p;
	float fire = 0.13 + 0.04 * sin(clock * 31.0);
	color = mix(color, vec3(1.0, 0.55, 0.15), egg(p + vec2(0.24, 0.0), vec2(fire, 0.055)));
	color = mix(color, vec3(1.0, 0.93, 0.50), egg(p + vec2(0.22, 0.0), vec2(fire * 0.6, 0.030)));
	color = mix(color, vec3(0.90, 0.32, 0.30), step(-0.21, p.x) * step(p.x, -0.06) * smoothstep(0.01, 0.0, abs(p.y) - 0.10 + 0.55 * (p.x + 0.21)));
	color = mix(color, vec3(0.96, 0.97, 0.99) - 0.18 * step(p.y, -0.03), egg(p, vec2(0.24, 0.085)));
	color = mix(color, vec3(0.90, 0.32, 0.30), egg(p, vec2(0.24, 0.085)) * step(0.13, p.x));
	color = mix(color, vec3(0.36, 0.42, 0.55), egg(p - vec2(0.04, 0.0), vec2(0.055)));
	return mix(color, vec3(0.62, 0.90, 1.0), egg(p - vec2(0.04, 0.0), vec2(0.040)));
}

vec3 party(vec2 p) {
	float a = atan(p.y, p.x);
	float far = length(p);
	float ray = floor((a / 6.2831 + 0.5) * 10.0 + clock * 0.6);
	vec3 color = 0.62 + 0.38 * cos(vec3(0.0, 2.1, 4.2) + mod(ray, 10.0) * 0.628 * 2.0 + clock);
	color *= 0.86 + 0.14 * sin(far * 24.0 - clock * 7.0);
	float beat = 1.0 + 0.14 * abs(sin(clock * 5.2));
	vec2 q = turned(0.25 * sin(clock * 2.6)) * p / beat;
	float star = far == 0.0 ? 0.0 : cos(floor(0.5 + atan(q.x, q.y) / 1.2566) * 1.2566 - atan(q.x, q.y)) * length(q);
	float shape = smoothstep(0.168, 0.155, mix(star, length(q), 0.35));
	color = mix(color, vec3(1.0, 0.86, 0.30), shape);
	color = mix(color, vec3(0.2), max(egg(q - vec2(-0.05, 0.03), vec2(0.018, 0.028)), egg(q - vec2(0.05, 0.03), vec2(0.018, 0.028))));
	float smile = smoothstep(0.012, 0.004, abs(length(q - vec2(0.0, 0.01)) - 0.075)) * step(q.y, -0.025);
	return mix(color, vec3(0.2), smile);
}

vec3 sun(vec2 p) {
	vec3 color = mix(vec3(1.0, 0.80, 0.55), vec3(0.45, 0.78, 0.96), smoothstep(-0.25, 0.4, p.y));
	vec2 q = p - vec2(0.0, 0.10 + 0.03 * sin(clock * 1.5));
	float a = atan(q.y, q.x) + clock * 0.5;
	color = mix(color, vec3(1.0, 0.76, 0.26), smoothstep(0.02, 0.0, length(q) - 0.25 - 0.05 * sin(a * 9.0)));
	color = mix(color, vec3(1.0, 0.88, 0.36), egg(q, vec2(0.19)));
	float wink = step(0.12, fract(clock * 0.23));
	color = mix(color, vec3(0.25, 0.16, 0.10), max(egg(q - vec2(-0.065, 0.035), vec2(0.022, 0.032)), egg(q - vec2(0.065, 0.035), vec2(0.022, 0.006 + 0.026 * wink))));
	color = mix(color, vec3(1.0, 0.55, 0.42), 0.6 * max(egg(q - vec2(-0.12, -0.03), vec2(0.032, 0.024)), egg(q - vec2(0.12, -0.03), vec2(0.032, 0.024))));
	color = mix(color, vec3(0.62, 0.20, 0.14), egg(q - vec2(0.0, -0.05), vec2(0.062, 0.045)) * step(q.y, -0.045));
	for (int i = 0; i < 3; i++) {
		float n = float(i);
		float top = -0.20 - 0.09 * n + 0.025 * sin(p.x * (9.0 + n) + clock * (1.6 + 0.5 * n) + n * 2.0);
		color = mix(color, vec3(0.32, 0.72, 0.86) - 0.09 * n * vec3(1.6, 1.0, 0.5) + 0.35 * smoothstep(0.018, 0.0, abs(p.y - top)), smoothstep(0.006, 0.0, p.y - top));
	}
	return color;
}

void fragment() {
	vec2 uv = vec2(UV.x, 1.0 - UV.y);
	vec2 p = (uv - 0.5) * vec2(1.19, 1.0);
	vec3 color = mix(vec3(0.50, 0.66, 0.65), vec3(0.74, 0.86, 0.83), smoothstep(-0.7, 0.7, p.y - p.x));
	if (channel == 1) {
		color = sea(p);
	} else if (channel == 2) {
		color = penguin(p);
	} else if (channel == 3) {
		color = rocket(p);
	} else if (channel == 4) {
		color = party(p);
	} else if (channel == 5) {
		color = sun(p);
	}
	color = mix(color, vec3(0.30 + 0.65 * dice(floor(uv * vec2(46.0, 38.0)) + floor(clock * 24.0))), fuzz);
	vec2 edge = abs(uv - 0.5) * 2.0;
	color *= 1.0 - 0.45 * pow(max(edge.x, edge.y), 9.0);
	color += 0.40 * exp(-(pow(p.x + 0.44, 2.0) * 180.0 + pow(p.y - 0.26, 2.0) * 45.0));
	ALBEDO = pow(clamp(color, 0.0, 1.0), vec3(2.2));
}
