shader_type spatial;
// Painted houses of the building site. Points without alpha are glass (tools/blender/site_clay.py, kind "lit"): at night there is light behind it, one house after another.
uniform float night = 0.0;
uniform vec3 warm : source_color = vec3(1.0, 0.74, 0.30);
varying float lit;

void vertex() {
	vec2 p = MODEL_MATRIX[3].xz;
	float late = fract(sin(dot(floor(p * 2.0), vec2(12.9898, 78.233))) * 43758.5453);
	lit = (1.0 - COLOR.a) * smoothstep(late * 0.5 + 0.35, late * 0.5 + 0.45, night);
}

void fragment() {
	float bright = dot(COLOR.rgb, vec3(0.3, 0.5, 0.2));
	ALBEDO = COLOR.rgb * (1.0 - 0.85 * lit);
	EMISSION = warm * lit * (0.75 + 0.6 * bright);
	ROUGHNESS = 0.82;
}
