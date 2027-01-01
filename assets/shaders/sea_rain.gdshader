shader_type spatial;
render_mode unshaded, shadows_disabled, blend_mix, depth_draw_never, cull_disabled, fog_disabled;
// Rain in a box round the camera: one little mesh for all drops. VERTEX = where a drop is in the box (0..1), UV = which corner of it.
uniform float clock = 0.0;
uniform float strong = 0.0;
uniform vec3 lean = vec3(0.22, 0.0, 0.10);
const vec3 BOX = vec3(34.0, 24.0, 34.0);
varying float soft;

void vertex() {
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 way = normalize(vec3(0.0, -1.0, 0.0) + lean);
	vec3 p = VERTEX * BOX + way * clock * 30.0 - eye;
	p = mod(p, BOX) - BOX * 0.5;
	float far = length(p);
	vec3 side = normalize(cross(way, p / max(far, 0.01)));
	float on = step(COLOR.r, strong);
	soft = on * smoothstep(1.5, 5.0, far) * smoothstep(17.0, 11.0, far) * (1.0 - UV.y * 0.8);
	VERTEX = p + eye + (side * (UV.x - 0.5) * 0.048 - way * UV.y * 1.5) * on;
}

void fragment() {
	ALBEDO = vec3(0.85, 0.93, 1.0);
	ALPHA = soft * 0.8;
}
