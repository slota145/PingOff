shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// Light under the belly in a turbo run (scripts/world/slide/slide_moment.gd: light()): UV.x = -1..1 across, UV.y = metres along the way.

/// Where the light has come to, and how long it stays behind the penguin.
uniform float head = -100.0;
uniform float tail = 34.0;
/// 1 = a road of light in the air: bright edges, nothing to see through but a little.
uniform float road = 0.0;

const vec3 COLORS[6] = vec3[6](vec3(1.0, 0.08, 0.08), vec3(1.0, 0.33, 0.03), vec3(1.0, 0.78, 0.05), vec3(0.10, 0.75, 0.13), vec3(0.05, 0.42, 1.0), vec3(0.42, 0.16, 1.0));

void fragment() {
	float far = head - UV.y;
	float across = clamp(UV.x * 0.5 + 0.5, 0.0, 0.9999) * 6.0;
	float next = smoothstep(0.35, 0.65, fract(across - 0.5));
	int one = int(clamp(floor(across - 0.5), 0.0, 5.0));
	vec3 color = mix(COLORS[one], COLORS[min(one + 1, 5)], across < 0.5 ? 0.0 : next);
	float wave = 0.5 + 0.5 * sin(UV.y * 1.1 - TIME * 26.0);
	float front = smoothstep(0.0, 2.5, far);
	float white = 1.0 - smoothstep(1.0, 9.0, far);  // hottest right behind the front
	float rim = smoothstep(0.84, 0.92, abs(UV.x)) * road;
	color = mix(color, vec3(1.0, 0.97, 0.75), clamp(0.55 * white + 0.35 * wave * wave * wave + rim, 0.0, 1.0));
	float soft = mix(1.0 - smoothstep(0.62, 1.0, abs(UV.x)), 1.0, road);
	ALBEDO = color;
	ALPHA = clamp(front * (1.0 - smoothstep(tail * 0.45, tail, far)) * soft * COLOR.a * (0.62 + 0.28 * white + 0.12 * road), 0.0, 1.0);
}
