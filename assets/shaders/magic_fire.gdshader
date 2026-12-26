shader_type spatial;
render_mode unshaded, shadows_disabled;
// Flames painted on the points of the model that can turn blue, green or pink (fireplace.gd).

uniform int kind = 0;
uniform float much = 0.0;

void fragment() {
	vec3 magic = kind == 0 ? COLOR.bgr : kind == 1 ? COLOR.grb : COLOR.rbg;
	ALBEDO = mix(COLOR.rgb, magic + 0.10 * COLOR.ggg, much);
}
