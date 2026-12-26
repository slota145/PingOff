shader_type spatial;
// Little pictures left on the snow; each one fades away with its age.
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform sampler2D pictures : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 cells = vec2(6.0, 6.0);
uniform float now = 0.0;
uniform float life = 14.0;

varying flat float left;

void vertex() {
	// INSTANCE_CUSTOM: which picture, when it was made
	float age = now - INSTANCE_CUSTOM.y;
	left = smoothstep(life, life * 0.6, age) * step(0.0, age);
	VERTEX *= smoothstep(0.0, 0.25, age) * step(age, life);
	float which = floor(INSTANCE_CUSTOM.x + 0.5);
	UV = (vec2(mod(which, cells.x), floor(which / cells.x)) + UV) / cells;
}

void fragment() {
	vec4 dot = texture(pictures, UV);
	ALBEDO = dot.rgb;
	ALPHA = dot.a * left * 0.9;
}
