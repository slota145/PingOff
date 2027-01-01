shader_type spatial;
// Houses of the city of the heroes (tools/blender/city_kit.py). The alpha of a point is the kind of window: 1 plain, 0.9 square ones with frames, 0.8 with round tops,
// 0.7 tall strips, 0.6 all of glass, 0.5 shop windows; UV counts the windows. Far away they melt into their mean colour, so nothing flickers.
uniform float night = 0.0;
uniform vec3 warm : source_color = vec3(1.0, 0.76, 0.36);
varying float kind;
varying vec2 at;
varying float high;

void vertex() {
	kind = COLOR.a;
	at = UV;
	high = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

float box(vec2 p, vec2 half_size, float round_) {
	vec2 q = abs(p) - half_size + round_;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - round_;
}

void fragment() {
	vec3 wall = COLOR.rgb;
	vec3 c = wall;
	float shine = 0.82;
	float glow = 0.0;
	if (kind < 0.4) { // a lamp
		glow = 1.0;
		shine = 0.5;
	} else if (kind < 0.95) {
		vec2 cell = floor(at);
		vec2 p = fract(at) - 0.5;
		vec2 w = fwidth(at);
		float soft = max(w.x, w.y);
		float seed = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
		float d; // < 0 = glass
		float rim; // the frame
		float part; // how much of the wall is glass
		float bars = 1.0;
		if (kind > 0.85) { // square
			vec2 q = p - vec2(0.0, 0.03);
			d = box(q, vec2(0.235, 0.29), 0.02);
			rim = box(q, vec2(0.30, 0.35), 0.03);
			bars = min(abs(q.x), abs(q.y - 0.04));
			part = 0.28;
		} else if (kind > 0.75) { // round tops
			vec2 q = p - vec2(0.0, -0.04);
			vec2 e = q - vec2(0.0, min(max(q.y, -0.30), 0.13));
			d = q.y > 0.13 ? length(vec2(q.x, (q.y - 0.13) * 1.15)) - 0.215 : max(abs(q.x) - 0.215, -q.y - 0.29);
			rim = q.y > 0.13 ? length(vec2(q.x, (q.y - 0.13) * 1.15)) - 0.285 : max(abs(q.x) - 0.285, -q.y - 0.35);
			bars = min(abs(q.x), abs(q.y - 0.08));
			part = 0.27;
		} else if (kind > 0.65) { // tall strips between ribs
			d = max(abs(p.x) - 0.21, abs(p.y) - 0.46);
			rim = abs(p.x) - 0.28;
			bars = abs(fract(p.y * 2.0) - 0.5) * 0.5;
			part = 0.40;
		} else if (kind > 0.55) { // all of glass
			d = box(p, vec2(0.47, 0.44), 0.01);
			rim = 1.0;
			part = 0.86;
		} else { // shop windows
			vec2 q = p - vec2(0.0, -0.06);
			d = box(q, vec2(0.40, 0.30), 0.02);
			rim = box(q, vec2(0.44, 0.34), 0.02);
			bars = abs(q.x);
			part = 0.48;
		}
		vec3 glass = mix(vec3(0.10, 0.34, 0.52), vec3(0.30, 0.66, 0.83), clamp(p.y + 0.5 + 0.25 * (seed - 0.5), 0.0, 1.0));
		if (kind < 0.65 && kind > 0.55) {
			glass = mix(wall * 0.72, wall * 1.12, fract(seed * 7.0) * 0.5 + 0.5 * clamp(p.y + 0.5, 0.0, 1.0));
		}
		// a bright slanting stripe: the sky in the glass
		float stripe = fract((p.x + p.y * 0.6) * 1.1 + seed * 2.0);
		glass = mix(glass, glass + vec3(0.20, 0.24, 0.24), smoothstep(0.30, 0.34, stripe) * smoothstep(0.58, 0.54, stripe) * 0.8);
		vec3 frame = mix(wall, vec3(1.0, 0.97, 0.90), 0.62);
		vec3 near = mix(wall, frame, smoothstep(soft, -soft, rim));
		// a little shadow under the upper edge
		vec3 pane = glass * (1.0 - 0.35 * smoothstep(0.06, 0.0, -d));
		if (kind > 0.55) {
			pane = mix(pane, frame, smoothstep(0.016 + soft, 0.016, bars) * (kind < 0.65 ? 0.0 : 1.0));
		}
		float in_ = smoothstep(soft * 0.7, -soft * 0.7, d);
		near = mix(near, pane, in_);
		vec3 far = mix(wall, mix(vec3(0.20, 0.50, 0.68), wall, kind < 0.65 && kind > 0.55 ? 0.8 : 0.0), part);
		float away = smoothstep(0.28, 0.75, soft);
		c = mix(near, far, away);
		shine = mix(0.82, 0.22, in_ * (1.0 - away));
		float lit = step(0.45, fract(seed * 13.7)) * night;
		glow = mix(in_, part, away) * lit;
	}
	ALBEDO = c * (1.0 - 0.8 * glow);
	EMISSION = (kind < 0.4 ? wall : warm) * glow * 0.95;
	ROUGHNESS = shine;
	SPECULAR = 0.35;
}
