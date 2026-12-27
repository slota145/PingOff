shader_type spatial;
render_mode cull_disabled;
// The net of a football goal: it bulges where the ball hits it and swings. The origin of the mesh is the middle of the goal line on the ground.
uniform sampler2D picture : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color = vec4(1.0);
uniform float cut = 0.0; // alpha scissor for nets with a picture
uniform float light = 0.12;
uniform vec3 at = vec3(0.0, 0.8, 0.0);
uniform float push = 0.0; // metres outwards at the place of the hit; goes below zero while it swings back
uniform float shiver = 0.0;

void vertex() {
	vec3 away = VERTEX - vec3(0.0, 0.7, 0.0);
	float far = distance(VERTEX, at);
	float hold = smoothstep(0.0, 0.35, abs(VERTEX.x)) * (0.35 + 0.65 * smoothstep(0.0, 0.5, VERTEX.y)); // tied to the posts and to the ground
	float much = push * exp(-far * far * 0.75) + shiver * 0.05 * sin(far * 7.0 - TIME * 22.0);
	VERTEX += normalize(away) * much * hold;
}

void fragment() {
	vec4 c = texture(picture, UV) * tint * vec4(COLOR.rgb, 1.0);
	if (c.a < cut) {
		discard;
	}
	ALBEDO = c.rgb;
	EMISSION = c.rgb * light;
	ROUGHNESS = 0.9;
}
