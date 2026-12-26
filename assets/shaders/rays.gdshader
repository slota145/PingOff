shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// Turning rays of light behind the egg and the penguin.
uniform vec4 color : source_color = vec4(1.0);
uniform float strength = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float ray = smoothstep(-0.1, 0.5, sin(a * 11.0 + TIME * 0.9)) * 0.6 + smoothstep(0.0, 0.7, sin(a * 7.0 - TIME * 0.6)) * 0.4;
	float glow = smoothstep(1.0, 0.0, r);
	ALBEDO = mix(color.rgb, vec3(1.0), glow * glow * 0.4);
	ALPHA = clamp((ray * 0.75 + 0.35 * glow) * glow * strength, 0.0, 1.0);
}
