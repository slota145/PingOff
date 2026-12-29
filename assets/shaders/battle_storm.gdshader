shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// The snowstorm around the calm place of the last penguin game: a sheet over the whole map that is open in the middle, clouds and streaks of snow
// run round it. The wall (wall = 1) is a ring of the same snow standing on the edge.

uniform vec2 middle = vec2(0.0);
uniform float radius = 20.0;
uniform float clock = 0.0;
uniform float strong = 0.8;
uniform float wall = 0.0;
varying vec3 place;

float lump(vec2 p) {
	return 0.5 + 0.25 * (sin(p.x * 1.3 + p.y * 0.7) + sin(p.y * 1.7 - p.x * 0.6 + 1.7));
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 to = place.xz - middle;
	float far = length(to);
	float turn = atan(to.y, to.x);
	vec3 snow = vec3(0.93, 0.97, 1.0);
	if (wall > 0.5) {
		float wave = lump(vec2(turn * 9.0 + clock * 1.6, UV.y * 3.0 - clock));
		float streak = smoothstep(0.72, 1.0, sin(turn * 60.0 + UV.y * 9.0 + clock * 9.0));
		ALBEDO = pow(mix(vec3(0.55, 0.78, 1.0), snow, 0.4 + 0.6 * wave), vec3(2.2));
		ALPHA = strong * pow(UV.y, 1.5) * (0.45 + 0.4 * wave + 0.35 * streak);
	} else {
		float edge = far - radius + 0.35 * min(1.0, radius / 7.0) * sin(turn * 11.0 + clock * 2.0);
		float cloud = lump(to * 0.55 + vec2(clock * 1.1, -clock * 0.8)) * 0.6 + lump(to.yx * 1.1 + vec2(-clock * 1.7, clock)) * 0.4;
		vec2 wind = vec2(to.x * 0.8 + to.y * 0.35 + clock * 7.0, to.y * 2.6 - to.x * 0.7);
		vec2 cell = floor(wind);
		float pick = fract(sin(dot(cell, vec2(12.99, 78.23))) * 437.5);
		vec2 in_ = fract(wind) - 0.5;
		float flake = step(0.55, pick) * smoothstep(0.5, 0.1, abs(in_.x)) * smoothstep(0.16, 0.03, abs(in_.y + (pick - 0.75) * 1.2));
		float line = smoothstep(0.45, 0.0, abs(edge - 0.1));
		ALBEDO = pow(mix(mix(vec3(0.55, 0.72, 0.95), snow, cloud), vec3(1.0), max(flake, line)), vec3(2.2));
		ALPHA = max(smoothstep(-0.05, 1.8, edge) * strong * (0.55 + 0.3 * cloud + 0.4 * flake), line * 0.9 * step(0.5, strong));
	}
}
