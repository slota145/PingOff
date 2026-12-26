shader_type spatial;
// A picture that is painted row by row, there and back (scripts/world/house/easel.gd). The colours are on the points.
uniform float done = 1.0;
uniform float rows = 7.0;
uniform vec2 size = vec2(0.86, 0.96);
varying vec2 at;

void vertex() {
	at = VERTEX.xy / size + 0.5;
}

void fragment() {
	float down = (1.0 - at.y) * rows + 0.12 * sin(at.x * 40.0);
	float row = clamp(floor(down), 0.0, rows - 1.0);
	float along = mod(row, 2.0) < 0.5 ? at.x : 1.0 - at.x;
	if ((row + along) / rows > done && done < 1.0) {
		discard;
	}
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.85;
}
