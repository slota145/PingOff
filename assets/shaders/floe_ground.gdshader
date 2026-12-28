shader_type spatial;
render_mode specular_disabled;
// The island of "the last one on the floe": painted snow. Every piece of ice knows its cell (UV2), and a small picture says how far each cell has
// sunk (r) and how much it shakes (g). The part outside the ring of safe ice turns bluish, so one can see what breaks next.
uniform sampler2D cells : filter_nearest, repeat_disable;
uniform vec2 heart = vec2(0.0);
uniform float ring = 200.0;
varying vec3 tint;
varying float shakes;
varying vec2 flat_at;
varying float firm;

void vertex() {
	vec4 cell = texelFetch(cells, ivec2(UV2), 0);
	float own = UV2.x * 1.7 + UV2.y * 2.9;
	flat_at = VERTEX.xz;
	firm = COLOR.a;
	tint = COLOR.rgb;
	shakes = cell.g;
	VERTEX.y += cell.g * 0.05 * sin(TIME * 38.0 + own);
	// an ice floe tips over a little and goes under
	VERTEX.y -= (max(VERTEX.y, 0.0) + 2.6) * cell.r;
	VERTEX.y += cell.r * (1.0 - cell.r) * 1.6 * sin(own + VERTEX.x * 0.9 + VERTEX.z * 0.7);
}

vec2 cell_at(vec2 at) {
	vec2 p = at + vec2(1.1 * sin(at.y * 0.9 + 0.3 * at.x) + 0.6 * sin(at.y * 2.1), 1.1 * sin(at.x * 0.8 - 0.35 * at.y) + 0.6 * sin(at.x * 1.9));
	p = (p - vec2(-124.0, -72.0)) / 5.0;
	float row = floor(p.y);
	p.x += 0.5 * mod(row, 2.0);
	return p;
}

void fragment() {
	vec3 c = tint;
	float out_ = smoothstep(ring - 0.6, ring + 0.6, distance(flat_at, heart));
	c = mix(c, c * vec3(0.62, 0.80, 1.0), out_ * 0.75);
	c += smoothstep(0.7, 0.2, abs(distance(flat_at, heart) - ring)) * vec3(0.0, 0.35, 0.55) * firm;
	if (shakes > 0.0) {
		vec2 p = fract(cell_at(flat_at)) - 0.5;
		float edge = 0.5 - max(abs(p.x), abs(p.y));
		float crack = smoothstep(0.05, 0.0, edge) + smoothstep(0.03, 0.0, abs(p.x + 0.25 * sin(p.y * 9.0))) * step(0.35, shakes) + smoothstep(0.03, 0.0, abs(p.y - 0.2 * sin(p.x * 11.0))) * step(0.65, shakes);
		c = mix(c, vec3(0.10, 0.42, 0.72), clamp(crack, 0.0, 1.0));
		c = mix(c, vec3(1.0, 0.45, 0.40), 0.28 * shakes * (0.5 + 0.5 * sin(TIME * 11.0)));
	}
	ALBEDO = c;
	ROUGHNESS = 0.9;
}
