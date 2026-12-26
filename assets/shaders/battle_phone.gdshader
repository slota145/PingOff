shader_type spatial;
render_mode unshaded;
// The screen of the big phone: blocks of snow fall into place, then a golden star.
uniform float age = 0.0;

float block(vec2 cell) {
	return fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 uv = UV;
	vec2 grid = vec2(8.0, 14.0);
	vec2 at = uv * grid;
	vec2 cell = floor(at);
	vec2 in_cell = fract(at);
	float top = grid.y - age * 6.5; // the pile grows
	float on = step(top + block(vec2(cell.x, 3.0)) * 3.0, cell.y);
	float fall = floor(mod(age * 26.0 + block(vec2(cell.x, 9.0)) * 14.0, 14.0));
	on = max(on, step(abs(cell.y - fall), 0.5) * step(0.55, block(vec2(cell.x, floor(age * 1.8)))));
	float hue = block(cell + 4.0);
	vec3 c = mix(vec3(0.25, 0.85, 1.0), vec3(1.0, 0.45, 0.75), step(0.35, hue));
	c = mix(c, vec3(1.0, 0.85, 0.25), step(0.7, hue));
	float line = step(0.1, in_cell.x) * step(0.1, in_cell.y);
	vec3 back = mix(vec3(0.07, 0.10, 0.32), vec3(0.16, 0.30, 0.62), uv.y);
	vec3 color = mix(back, c, on * line);
	// the star of the winner
	vec2 p = (uv - vec2(0.5, 0.42)) * vec2(1.0, 1.75);
	float a = atan(p.x, -p.y);
	float r = length(p) * (1.0 + 0.32 * cos(a * 5.0 + 3.14159));
	float star = smoothstep(0.30, 0.28, r / max(0.01, smoothstep(1.2, 1.5, age)));
	color = mix(color, vec3(1.0, 0.86, 0.22), star);
	ALBEDO = color;
}
