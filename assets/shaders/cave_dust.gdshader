shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled, skip_vertex_transform;
// Glittering dust round the camera: every speck stays where it is in the cave and comes back on the other side of the box.
uniform float part = 0.0;
varying float glint;

void vertex() {
	const vec3 box = vec3(18.0, 8.0, 26.0);
	vec3 home = INSTANCE_CUSTOM.xyz * box;
	float own = home.x * 3.1 + home.z * 1.7;
	vec3 at = home + vec3(sin(TIME * 0.5 + own), sin(TIME * 0.37 + own * 2.0) - TIME * 0.10, cos(TIME * 0.4 + own)) * 0.5;
	at = mod(at - CAMERA_POSITION_WORLD, box) - box * 0.5 + CAMERA_POSITION_WORLD;
	vec3 seen = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	glint = pow(0.5 + 0.5 * sin(TIME * 2.4 + own * 5.0), 2.0) * smoothstep(1.5, 4.0, -seen.z) * smoothstep(13.0, 9.0, -seen.z) * part;
	VERTEX = seen + vec3(VERTEX.xy, 0.0) * (0.6 + 0.6 * fract(own));
}

void fragment() {
	vec2 p = abs(UV * 2.0 - 1.0);
	float star = smoothstep(1.0, 0.0, length(p)) * 0.45 + smoothstep(0.12, 0.0, p.x * p.y * 4.0) * smoothstep(1.0, 0.1, length(p));
	ALBEDO = vec3(0.75, 0.96, 1.0);
	ALPHA = clamp(star * glint, 0.0, 1.0);
}
