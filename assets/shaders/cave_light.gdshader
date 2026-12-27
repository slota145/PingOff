shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// Soft light in the cave. shape 0: a beam (soft sides, weaker at the bottom), 1: a round pool, 2: the way out, which opens when the penguin is near.
uniform vec3 color : source_color = vec3(0.7, 1.0, 1.0);
uniform float strength = 0.3;
uniform int shape = 0;

void fragment() {
	float far = -VERTEX.z;
	vec2 p = UV * 2.0 - 1.0;
	float light = 0.0;
	if (shape == 0) {
		light = smoothstep(1.0, 0.1, abs(p.x)) * smoothstep(1.0, 0.55, UV.y) * (0.45 + 0.55 * (1.0 - UV.y)) * smoothstep(3.0, 12.0, far);
	} else if (shape == 1) {
		light = smoothstep(1.0, 0.0, length(p)) * smoothstep(110.0, 60.0, far);
	} else {
		light = smoothstep(1.0, 0.25, length(p)) * smoothstep(7.0, 24.0, far);
	}
	ALBEDO = color;
	ALPHA = light * strength;
}
