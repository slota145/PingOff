shader_type spatial;
// A cannon of rubber: it swallows, holds its breath and spits (scripts/world/slide/moments/cannon.gd). Colours come from the points of the model.

uniform vec3 foot = vec3(0.0, 0.5, 1.15);
uniform vec3 barrel = vec3(0.0, 0.866, -0.5);
uniform float swell_at = 0.0;
uniform float swell = 0.0;
uniform float longer = 1.0;
uniform float wider = 1.0;
uniform float shake = 0.0;
uniform float glow = 0.0;

void vertex() {
	vec3 from = VERTEX - foot;
	float along = dot(from, barrel);
	vec3 away = from - along * barrel;
	float up = smoothstep(-1.5, 1.0, along);
	float fat = mix(1.0, wider, up) + swell * exp(-pow((along - swell_at) / 1.5, 2.0));
	VERTEX = foot + barrel * mix(along, along * longer, step(0.0, along)) + away * fat + vec3(shake * up * along * 0.12, 0.0, 0.0);
}

void fragment() {
	ALBEDO = COLOR.rgb * (1.0 - glow);
	EMISSION = COLOR.rgb * glow;
	ROUGHNESS = 0.7;
}
