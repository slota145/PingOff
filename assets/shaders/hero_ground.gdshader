shader_type spatial;
// Streets, pavements and the park of the city of the heroes, drawn from where a point lies (the same numbers as in hero_city.gd). Hills use the colour of their points.
const float PITCH = 56.0;
uniform vec3 pond = vec3(27.0, -24.0, 13.5);
varying vec3 w;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float soft(float edge, float x, float s) { // 1 where x < edge
	return smoothstep(edge + s, edge - s, x);
}

float bumps(vec2 p) {
	return sin(p.x * 0.9 + sin(p.y * 0.7) * 1.6) * sin(p.y * 1.1 + sin(p.x * 0.5) * 1.3);
}

void fragment() {
	vec3 c = COLOR.rgb;
	float rough = 0.9;
	if (COLOR.a < 0.5) { // the flat city
		vec2 q = (fract(w.xz / PITCH + 0.5) - 0.5) * PITCH; // from the middle of the nearest street
		vec2 a = abs(q);
		vec2 f = fwidth(w.xz);
		float s = max(f.x, f.y) * 0.7 + 0.01;
		float far = smoothstep(0.35, 1.3, s);
		vec3 snow = vec3(0.93, 0.96, 1.0);
		if (COLOR.a > 0.25) { // pavement
			c = vec3(0.86, 0.87, 0.93);
			vec2 t = abs(fract(w.xz / 2.0) - 0.5);
			c = mix(c, vec3(0.76, 0.78, 0.87), smoothstep(0.47 - s * 0.5, 0.49, max(t.x, t.y)) * (1.0 - far) * 0.8);
			c = mix(c, snow, smoothstep(-0.1, 0.5, bumps(w.xz * 0.45)) * 0.85);
			float kerb = max(22.0 - min(a.x < 6.5 ? 0.0 : 28.0 - a.x, 22.0), 0.0);
			c = mix(c, vec3(0.97, 0.94, 0.88), soft(0.45, min(abs(a.x - 6.2), abs(a.y - 6.2)), s) * 0.9);
			if (max(abs(w.x), abs(w.z)) < 50.1) { // the park
				float r = length(w.xz);
				c = mix(vec3(0.80, 0.93, 0.80), snow, smoothstep(-0.55, 0.15, bumps(w.xz * 0.35)));
				float way = min(abs(r - 11.5) - 3.0, min(min(abs(w.x), abs(w.z)) - 2.6, abs(r - 38.0) - 1.8));
				way = min(way, r - 8.0);
				c = mix(c, vec3(0.95, 0.86, 0.72), soft(0.0, way, 0.25 + s));
				c = mix(c, vec3(0.86, 0.74, 0.60), soft(0.16, abs(way), s) * 0.8);
				float ice = length((w.xz - pond.xy) * vec2(1.0, 1.12)) - pond.z + 0.7 * sin(atan(w.z - pond.y, w.x - pond.x) * 3.0);
				c = mix(c, snow, soft(1.3, ice, 0.2 + s));
				float scratch = smoothstep(0.96, 1.0, sin(w.x * 1.3 + w.z * 0.6 + 2.0 * sin(w.z * 0.31))) + smoothstep(0.97, 1.0, sin(w.z * 1.7 - w.x * 0.5));
				float on = soft(0.0, ice, 0.12 + s);
				c = mix(c, mix(vec3(0.58, 0.84, 0.95), vec3(0.88, 0.97, 1.0), scratch * 0.7), on);
				rough = mix(rough, 0.15, on);
			}
		} else { // the road
			c = vec3(0.47, 0.51, 0.62) + 0.02 * bumps(w.xz * 2.0) * (1.0 - far);
			bool along_z = a.x < a.y; // this street runs north and south
			float u = along_z ? a.x : a.y;
			float v = along_z ? a.y : a.x;
			float run = along_z ? w.z : w.x;
			float side = along_z ? q.x : q.y;
			if (v > 6.0) {
				float dash = soft(0.16, u, s) * step(fract(run / 7.0), 0.5) * step(12.0, v);
				float line = soft(0.5, abs(v - 11.2), s) * 0.0;
				float zebra = soft(1.3, abs(v - 8.1), s) * smoothstep(0.28, 0.24, abs(fract(side / 1.3) - 0.5)) * step(u, 5.3);
				c = mix(c, vec3(0.98), max(dash, max(line, zebra)) * (1.0 - 0.5 * far));
			}
			vec2 g = abs(w.xz);
			float rails = 9.0;
			if (g.y < 112.8) { rails = min(rails, abs(abs(g.x - 112.0) - 0.72)); }
			if (g.x < 112.8) { rails = min(rails, abs(abs(g.y - 112.0) - 0.72)); }
			c = mix(c, vec3(0.80, 0.84, 0.90), soft(0.09, rails, s) * (1.0 - 0.6 * far));
			float ridge = 6.0 - min(a.x, a.y) + 0.35 * sin(run * 0.8) + 0.25 * sin(run * 2.1);
			c = mix(c, snow, soft(0.75, v > 6.0 ? ridge : 9.0, 0.25 + s) * 0.9);
		}
	}
	ALBEDO = c;
	ROUGHNESS = rough;
	SPECULAR = 0.3;
}
