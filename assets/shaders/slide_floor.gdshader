shader_type spatial;
render_mode cull_disabled;
// What lies under and beside the belly slide where there is no sea (scripts/world/slide/slide_painted.gd: ground_floor()):
// kind 0 = the sand at the bottom of the sea with dancing nets of light, 1 = the planks of a room with sunshine from the windows,
// 2 = a meadow by night with thin mist that creeps over it.
uniform int kind = 0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float net(vec2 p, float t) {
	p += 0.5 * vec2(sin(p.y * 0.9 + t), cos(p.x * 0.8 - t * 0.8));
	float a = abs(sin(p.x * 1.1 + sin(p.y * 0.7 + t * 0.6)));
	float b = abs(sin(p.y * 1.3 + sin(p.x * 0.9 - t * 0.5)));
	return pow(1.0 - min(a, b), 6.0);
}

void fragment() {
	vec2 p = world.xz;
	vec3 color;
	float shine = 0.0;
	if (kind == 0) {
		float dunes = 0.5 + 0.5 * sin(p.y * 1.1 + 1.4 * sin(p.x * 0.35) + 0.6 * sin(p.x * 0.9));
		float spots = sin(p.x * 0.21 + 1.3) * sin(p.y * 0.17);
		color = mix(vec3(0.72, 0.60, 0.40), vec3(0.88, 0.77, 0.54), dunes) * (0.94 + 0.08 * spots);
		shine = net(p * 0.55, TIME * 0.9);
	} else if (kind == 2) {
		float soft = 0.5 + 0.5 * sin(p.x * 0.23 + 1.7 * sin(p.y * 0.11)) * sin(p.y * 0.19 + 1.3 * sin(p.x * 0.14));
		float tuft = sin(p.x * 3.1 + 2.0 * sin(p.y * 1.3)) * sin(p.y * 2.7 + 1.5 * sin(p.x * 1.1));
		color = mix(vec3(0.33, 0.27, 0.47), vec3(0.27, 0.38, 0.42), soft) * (1.0 + 0.10 * tuft);
		float mist = sin(p.x * 0.09 + TIME * 0.35 + 1.4 * sin(p.y * 0.06 - TIME * 0.2)) * sin(p.y * 0.12 - TIME * 0.25 + p.x * 0.03);
		color = mix(color, vec3(0.66, 0.60, 0.88), 0.55 * smoothstep(0.15, 0.95, mist));
	} else {
		float row = floor(p.x / 2.6);
		float along = p.y / 17.0 + fract(row * 0.37) ;
		float board = floor(along);
		float tone = fract(sin(row * 12.99 + board * 78.2) * 437.5);
		float grain = 0.5 + 0.5 * sin(p.x * 7.0 + 1.6 * sin(p.y * 0.35 + row) + tone * 9.0);
		color = mix(vec3(0.78, 0.52, 0.28), vec3(0.90, 0.67, 0.40), 0.55 * tone + 0.35 * grain);
		float far = clamp(length(fwidth(p)) * 1.5, 0.0, 1.0);
		float gap = min(abs(fract(p.x / 2.6) - 0.0), abs(1.0 - fract(p.x / 2.6))) * 2.6;
		float end = min(fract(along), 1.0 - fract(along)) * 17.0;
		color *= mix(mix(0.62, 1.0, smoothstep(0.02, 0.09, min(gap, end))), 0.97, far);
		// the light of a window with a cross in it, again and again
		vec2 q = vec2(p.x + p.y * 0.35, p.y);
		q = vec2(mod(q.x + 30.0, 60.0) - 30.0, mod(q.y, 48.0) - 24.0);
		float pane = smoothstep(9.0, 8.4, abs(q.x)) * smoothstep(13.0, 12.4, abs(q.y)) * smoothstep(0.35, 0.75, abs(q.x)) * smoothstep(0.35, 0.75, abs(q.y));
		color *= 1.0 + vec3(0.22, 0.19, 0.10) * pane;
	}
	ALBEDO = pow(clamp(color, 0.0, 1.0), vec3(2.2));
	EMISSION = ALBEDO * shine * vec3(0.50, 0.62, 0.58);
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}
