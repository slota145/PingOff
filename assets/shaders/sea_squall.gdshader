shader_type spatial;
render_mode unshaded, shadows_disabled, blend_mix, depth_draw_never, cull_back, fog_disabled;
// A storm seen from afar: a dark puffy cloud on a curtain of rain, painted on a tube. UV.x = round it, UV.y = 0 at the water, 1 at the top.
uniform float clock = 0.0;
uniform float strong = 0.0;
uniform float flash = 0.0;
uniform vec3 dark : source_color = vec3(0.27, 0.34, 0.44);
uniform vec3 light : source_color = vec3(0.55, 0.65, 0.74);

float dots(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float soft(vec2 p) { // closes after 24 in x
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mod(i.x, 24.0);
	float b = mod(i.x + 1.0, 24.0);
	return mix(mix(dots(vec2(a, i.y)), dots(vec2(b, i.y)), f.x), mix(dots(vec2(a, i.y + 1.0)), dots(vec2(b, i.y + 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = vec2(UV.x * 24.0, UV.y * 5.0 - clock * 0.05);
	float puff = soft(p) * 0.65 + soft(p * vec2(2.0, 2.3)) * 0.35;
	float cloud = smoothstep(0.40, 0.56, UV.y + (puff - 0.5) * 0.25) * (1.0 - smoothstep(0.74, 0.80, UV.y + (puff - 0.5) * 0.55));
	float lines = soft(vec2(UV.x * 24.0 * 12.0, UV.y * 1.5 + clock * 1.6)) * 0.5 + soft(vec2(UV.x * 24.0 * 5.0, UV.y + clock * 0.9)) * 0.5;
	float rain = (1.0 - smoothstep(0.50, 0.62, UV.y)) * (0.30 + 0.45 * lines) * smoothstep(0.0, 0.10, UV.y);
	float edge = smoothstep(0.12, 0.65, abs(dot(normalize(NORMAL), normalize(VIEW))));
	vec3 c = mix(dark, light, smoothstep(0.35, 0.75, puff) * 0.55 + smoothstep(0.6, 0.85, UV.y) * 0.35);
	ALBEDO = mix(c, vec3(0.90, 0.94, 1.0), flash * (0.25 + 0.5 * puff) * cloud);
	ALPHA = clamp(max(cloud * 0.96, rain), 0.0, 1.0) * edge * strong;
}
