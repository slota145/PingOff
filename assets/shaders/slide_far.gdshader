shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Mountains and clouds on the horizon: vertex colours in the light of the climate; where alpha is small the haze covers them.
uniform vec3 haze : source_color = vec3(0.74, 0.9, 1.0);
uniform vec3 light : source_color = vec3(1.0, 0.95, 0.86);
uniform vec3 shade : source_color = vec3(0.62, 0.78, 1.0);
uniform vec3 way = vec3(-0.75, 0.55, 0.35);
varying vec3 seen;

void vertex() {
	float bright = smoothstep(-0.15, 0.75, dot(normalize(NORMAL), normalize(way)));
	seen = mix(haze, COLOR.rgb * mix(shade * 0.92, light, bright), COLOR.a);
}

void fragment() {
	ALBEDO = seen;
}
