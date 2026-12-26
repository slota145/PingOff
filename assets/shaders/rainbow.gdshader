shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A rainbow on a flat arc whose pivot is the middle of the circle: colours by the radius, fading at both edges and ends.
uniform float inner = 1.35;
uniform float outer = 2.05;
uniform float strength = 0.5;
varying vec2 at;

void vertex() {
	at = VERTEX.xy;
}

void fragment() {
	float t = (length(at) - inner) / (outer - inner); // 0 = violet inside, 1 = red outside
	float hue = mix(0.80, 0.0, clamp(t, 0.0, 1.0));
	vec3 c = clamp(abs(mod(hue * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
	ALBEDO = mix(c, vec3(1.0), 0.22);
	float ends = smoothstep(0.0, 0.7, at.y) * (1.0 - smoothstep(0.9, 1.75, at.x));
	ALPHA = smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(0.82, 1.0, t)) * ends * strength;
}
