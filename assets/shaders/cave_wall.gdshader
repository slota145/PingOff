shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Walls of the ice cave: the light is painted on every facet (slide/cave.gd). UV.y and alpha say how far the edges of the facet are:
// they shine (UV.x) like in broken ice. From outside it is only a snowy hill.
void fragment() {
	float away = min(COLOR.a, UV.y);
	float thin = fwidth(away) + 0.010;
	float edge = smoothstep(thin + 0.012, 0.010, away) * smoothstep(60.0, 15.0, -VERTEX.z);
	float shine = smoothstep(0.75, 0.0, away * 3.0) * 0.10;
	vec3 ice = COLOR.rgb * (0.97 + shine) + vec3(0.07, 0.15, 0.17) * edge * UV.x;
	ALBEDO = FRONT_FACING ? ice : vec3(0.20, 0.32, 0.62);
}
