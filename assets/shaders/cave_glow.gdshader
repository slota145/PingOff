shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_never;
// The coloured light of crystals on the snow round them.
uniform vec3 color : source_color = vec3(0.3, 0.9, 1.0);
uniform float strength = 0.5;

void fragment() {
	float light = smoothstep(1.0, 0.1, length(UV * 2.0 - 1.0));
	ALBEDO = color * (1.0 + 0.25 * light);
	ALPHA = light * strength * smoothstep(100.0, 50.0, -VERTEX.z);
}
