shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// The coloured edge round a penguin (scripts/world/floe/floe_glow.gd): the same mesh a little bigger, only its inside, laid over the usual look.
// Always about as thick on the screen, so that one sees friends and foes also from far away.

uniform vec4 tint : source_color = vec4(1.0, 0.1, 0.1, 1.0);

void vertex() {
	vec3 at = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 way = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	at += way * clamp(0.010 + 0.0052 * length(at), 0.02, 0.26);
	POSITION = PROJECTION_MATRIX * vec4(at, 1.0);
}

void fragment() {
	ALBEDO = tint.rgb;
}
