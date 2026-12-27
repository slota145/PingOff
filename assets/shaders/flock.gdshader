shader_type spatial;
// A tiny penguin of the crowd (tools/blender/tiny.py), many drawn at once. Every point knows its part and joint (UV, UV2).
// Data of one penguin: x = where in its step it is, y = how much it runs, z = wings up (joy, falling), w = how white (new ones flash).
// Colours are sRGB; alpha below a half: roughness, from a half up: glow (as in penguin_light.gdshader).

varying flat float glowing;
varying flat float white;

vec3 around_x(vec3 p, vec2 joint, float a) { // joint = y, z
	float c = cos(a), s = sin(a);
	p.yz -= joint;
	p.yz = vec2(c * p.y - s * p.z, s * p.y + c * p.z);
	p.yz += joint;
	return p;
}

vec3 around_z(vec3 p, vec2 joint, float a) { // joint = x, y
	float c = cos(a), s = sin(a);
	p.xy -= joint;
	p.xy = vec2(c * p.x - s * p.y, s * p.x + c * p.y);
	p.xy += joint;
	return p;
}

void vertex() {
	float part = floor(UV.x + 0.5);
	float t = INSTANCE_CUSTOM.x;
	float run = INSTANCE_CUSTOM.y;
	float joy = INSTANCE_CUSTOM.z;
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	float step_ = sin(t);
	if (part > 0.5 && part < 2.5) {
		float side = part < 1.5 ? 1.0 : -1.0;
		float a = step_ * side * 0.95 * run;
		p = around_x(p, vec2(0.42, 0.0), a);
		p.y += max(0.0, -cos(t) * side) * 0.10 * run;
		n = around_x(n, vec2(0.0), a);
	} else {
		if (part > 2.5 && part < 4.5) {
			float side = part < 3.5 ? -1.0 : 1.0;
			float a = side * (run * (0.62 + 0.30 * sin(t * 2.0)) + joy * (1.75 + 0.45 * sin(t * 2.6 + side)));
			p = around_z(p, vec2(UV2.x, UV.y), a);
			n = around_z(n, vec2(0.0), a);
		} else if (part > 4.5) {
			float a = 0.05 * sin(t * 2.0) * run;
			p = around_x(p, vec2(UV.y, 0.0), a);
		}
		// the whole body waddles over the feet
		float a = step_ * 0.13 * run;
		p = around_z(p, vec2(0.0, 0.05), a);
		n = around_z(n, vec2(0.0), a);
		p = around_x(p, vec2(0.05, 0.0), 0.12 * run);
		p.y += abs(cos(t)) * 0.07 * run;
	}
	VERTEX = p;
	NORMAL = n;
	COLOR.rgb = mix(pow((COLOR.rgb + vec3(0.055)) * (1.0 / 1.055), vec3(2.4)), COLOR.rgb * (1.0 / 12.92), lessThan(COLOR.rgb, vec3(0.04045)));
	glowing = step(0.498, COLOR.a);
	white = INSTANCE_CUSTOM.w;
}

void fragment() {
	ALBEDO = mix(COLOR.rgb, vec3(1.0), white * 0.7);
	ROUGHNESS = mix(min(COLOR.a / 0.49, 1.0), 0.5, glowing);
	EMISSION = COLOR.rgb * max(0.0, COLOR.a - 0.502) * 8.0 * glowing + vec3(white * 0.35);
}
