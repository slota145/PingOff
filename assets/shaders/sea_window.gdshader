shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;
// The sea seen through the round windows below the deck: sky, clouds and waves that go up and down with the ship.
uniform vec3 sky : source_color = vec3(0.49, 0.78, 0.95);
uniform vec3 haze : source_color = vec3(0.75, 0.90, 0.97);
uniform vec3 shallow : source_color = vec3(0.25, 0.78, 0.78);
uniform vec3 deep : source_color = vec3(0.08, 0.50, 0.68);
uniform vec3 foam : source_color = vec3(1.0);
uniform float clock = 0.0;
uniform float speed = 0.0;   // way sailed
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hill(float x) {
	return sin(x) * 0.5 + sin(x * 2.3 + 1.7) * 0.3 + sin(x * 0.6 + 4.0) * 0.5;
}

void fragment() {
	float x = at.x * 1.6 + speed;
	float y = at.y + 0.0;
	y = y - round(y / 400.0) * 400.0 - 2.42 + 0.10 * sin(clock * 0.8);
	vec3 c = mix(haze, sky, smoothstep(-0.05, 0.5, y));
	float cloud = smoothstep(0.02, 0.07, 0.10 * hill(x * 1.1 + clock * 0.05) - abs(y - 0.24) * 0.6);
	c = mix(c, vec3(1.0), cloud * 0.85);
	float far = -0.02 + 0.012 * hill(x * 5.0 + clock);
	float middle = -0.15 + 0.035 * hill(x * 2.6 + clock * 1.3);
	float close = -0.31 + 0.05 * hill(x * 1.5 + clock * 1.7);
	c = mix(c, mix(shallow, haze, 0.35), step(y, far));
	c = mix(c, shallow, step(y, middle));
	c = mix(c, foam, step(y, middle) * step(middle - 0.022, y) * 0.8);
	c = mix(c, mix(shallow, deep, 0.6), step(y, close));
	c = mix(c, foam, step(y, close) * step(close - 0.03, y) * 0.9);
	ALBEDO = c;
}
