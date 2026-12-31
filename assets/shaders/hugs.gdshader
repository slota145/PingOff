shader_type spatial;
// A loving snowman of the crowd (tools/blender/hugs_snowmen.py), hundreds drawn at once. Every point knows its part and joint (UV, UV2).
// Data of one snowman: x = where in its hop it is (one hop every PI), y = how much it runs, z = how much it hugs (arms forward), w = above zero: a white flash,
// below zero: frozen. Colours are sRGB, their alpha: roughness.

varying flat float white;

vec3 around_x(vec3 p, vec2 joint, float a) { // joint = y, z
	float c = cos(a), s = sin(a);
	p.yz -= joint;
	p.yz = vec2(c * p.y - s * p.z, s * p.y + c * p.z);
	p.yz += joint;
	return p;
}

vec3 around_y(vec3 p, vec2 joint, float a) { // joint = x, z
	float c = cos(a), s = sin(a);
	p.xz -= joint;
	p.xz = vec2(c * p.x + s * p.z, -s * p.x + c * p.z);
	p.xz += joint;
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
	float sprung = step(19.5, part);
	part -= 20.0 * sprung;
	float t = INSTANCE_CUSTOM.x;
	float run = INSTANCE_CUSTOM.y;
	float hug = INSTANCE_CUSTOM.z;
	float swing = sin(t);
	float air = abs(swing);
	float land = pow(1.0 - air, 4.0); // squashed on the ground
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	if (part > 0.5 && part < 2.5) { // feet
		float side = part < 1.5 ? 1.0 : -1.0;
		float a = cos(t) * side * 0.75 * run;
		p = around_x(p, vec2(UV.y, UV2.y), a);
		n = around_x(n, vec2(0.0), a);
	} else if (part > 2.5 && part < 4.5) { // arms: wave up while running, reach forward to hug
		float side = part < 3.5 ? -1.0 : 1.0;
		float up = side * ((0.18 + 0.34 * sin(t * 2.0 + side)) * run * (1.0 - hug));
		p = around_z(p, vec2(UV2.x, UV.y), up);
		n = around_z(n, vec2(0.0), up);
		float fore = -side * 1.05 * hug;
		p = around_y(p, UV2, fore);
		n = around_y(n, vec2(0.0), fore);
	} else if (part > 4.5 && part < 5.5) { // the head rocks
		float a = -0.10 * swing * run;
		p = around_z(p, vec2(UV2.x, UV.y), a);
		n = around_z(n, vec2(0.0), a);
		a = -0.16 * run * (1.0 - hug); // looks up at the penguin
		p = around_x(p, vec2(UV.y, UV2.y), a);
		n = around_x(n, vec2(0.0), a);
	} else if (part > 5.5 && part < 7.5) { // wings always flap
		float side = part < 6.5 ? -1.0 : 1.0;
		float a = side * (0.25 + 0.55 * sin(t * 3.0));
		p = around_y(p, UV2, a);
		n = around_y(n, vec2(0.0), a);
	} else if (part > 8.5) { // skis slide one after another
		p.z += (part < 9.5 ? 1.0 : -1.0) * swing * 0.16 * run;
	}
	float ski = step(8.5, part);
	// a spring gets shorter and longer, and all that stands on it goes along
	float coil = (0.22 * air - 0.16 * land) * run;
	if (part > 7.5 && part < 8.5) {
		p.y *= 1.0 + coil / max(UV.y, 0.1);
	}
	p.y += coil * sprung;
	// squash, waddle, lean and hop
	float s = land * 0.10 * run * (1.0 - ski);
	p *= vec3(1.0 + s * 0.6, 1.0 - s, 1.0 + s * 0.6);
	float a = swing * cos(t) * 0.26 * run * (1.0 - ski);
	p = around_z(p, vec2(0.0), a);
	n = around_z(n, vec2(0.0), a);
	float lean = (0.02 * run + 0.20 * hug) * (1.0 - ski);
	p = around_x(p, vec2(0.0), lean);
	n = around_x(n, vec2(0.0), lean);
	p.y += air * 0.16 * run * (1.0 - ski);
	VERTEX = p;
	NORMAL = n;
	if (!OUTPUT_IS_SRGB) COLOR.rgb = mix(pow((COLOR.rgb + vec3(0.055)) * (1.0 / 1.055), vec3(2.4)), COLOR.rgb * (1.0 / 12.92), lessThan(COLOR.rgb, vec3(0.04045)));
	white = INSTANCE_CUSTOM.w;
}

void fragment() {
	float ice = clamp(-white, 0.0, 1.0);
	float flash = clamp(white, 0.0, 1.0);
	float rim = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	// a bluish edge: white snowmen stay clear on white snow
	vec3 color = COLOR.rgb * mix(vec3(1.0), vec3(0.34, 0.56, 0.88), pow(rim, 1.7) * 0.9);
	color = mix(color, vec3(0.10, 0.45, 0.85) * (0.45 + 0.75 * dot(COLOR.rgb, vec3(0.3, 0.5, 0.2))) + vec3(0.02, 0.10, 0.14), ice * 0.80);
	ALBEDO = mix(color, vec3(1.0), flash * 0.8);
	ROUGHNESS = mix(min(COLOR.a / 0.49, 1.0), 0.15, ice);
	EMISSION = vec3(flash * 0.45) + vec3(0.35, 0.70, 0.95) * ice * rim * rim * 0.8;
}
