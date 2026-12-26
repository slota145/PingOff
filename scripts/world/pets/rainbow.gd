class_name PetRainbow
extends MeshInstance3D
## A small rainbow that an animal makes: it grows out of one end, stays for a moment and fades. Part of the animal, used again and again.

const COLORS: Array[Color] = [Color("#ff6b6b"), Color("#ffa94d"), Color("#ffe066"), Color("#7ee08a"), Color("#6cc7ff"), Color("#9a8cff"), Color("#e08cff")]
const LOOK := "shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform float grown = 0.0;
uniform float seen = 1.0;
void fragment() {
	ALBEDO = COLOR.rgb;
	ALPHA = 0.85 * seen * smoothstep(grown, grown - 0.12, UV.x) * smoothstep(0.0, 0.05, UV.x) * smoothstep(1.0, 0.90, UV.x);
}"

var _look := ShaderMaterial.new()


## An arch in the plane of the animal's x and y, its foot at the point zero, bending towards +x.
static func make(wide: float, high: float, band: float) -> PetRainbow:
	var arch := PetRainbow.new()
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const STEPS := 20
	for c in COLORS.size():
		for i in STEPS + 1:
			var a := PI * i / STEPS
			for edge in 2:
				var out := 1.0 - (c + edge) * band / high
				tool.set_color(COLORS[c].srgb_to_linear())
				tool.set_uv(Vector2(float(i) / STEPS, 0))
				tool.add_vertex(Vector3(wide / 2.0 * (1.0 - cos(a) * out), high * sin(a) * out, 0))
		var first := c * (STEPS + 1) * 2
		for i in STEPS:
			var k := first + i * 2
			for index: int in [k, k + 1, k + 2, k + 1, k + 3, k + 2]:
				tool.add_index(index)
	arch.mesh = tool.commit()
	arch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shader := Shader.new()
	shader.code = LOOK
	arch._look.shader = shader
	arch.material_override = arch._look
	arch.hide()
	return arch


## grown = how much of the arch is there already, seen = 0..1.
func show_part(grown: float, seen := 1.0) -> void:
	visible = grown > 0.01 and seen > 0.01
	_look.set_shader_parameter("grown", grown * 1.12)
	_look.set_shader_parameter("seen", seen)
