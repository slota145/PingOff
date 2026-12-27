class_name SlidePaint
extends RefCounted
## Help for climates whose models are painted with vertex colours (tools/blender/slide_kit.py): materials, the horizon, soft lights and smoke.


## Gives the models their materials. far = things on the horizon,
## hops = models that jump for joy, waves = models with flags.
static func dress(models: Dictionary[String, Mesh], hops: Array[String], waves: Array[String], far: Array[String]) -> void:
	var still := _paint(0.0, 0.0)
	var jump := _paint(0.22, 0.0)
	var wave := _paint(0.0, 0.16)
	var horizon := ShaderMaterial.new()
	horizon.shader = load("res://assets/shaders/slide_far.gdshader")
	for thing in models:
		var mesh := models[thing]
		for i in mesh.get_surface_count():
			var look: Material = horizon if thing in far else jump if thing in hops else wave if thing in waves else still
			mesh.surface_set_material(i, look)


static func _paint(hop: float, sway: float) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/slide_paint.gdshader")
	look.set_shader_parameter("hop", hop)
	look.set_shader_parameter("sway", sway)
	look.resource_name = "paint"
	return look


## Something far away, never in the fog, without a shadow.
static func far(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## The horizon takes the colours of the light: node = what around() made, a child of the SlideClimate.
static func tune(node: Node3D, look: ShaderMaterial) -> void:
	var climate := node.get_parent() as SlideClimate
	if climate and climate.world and climate.sun:
		look.set_shader_parameter("haze", climate.world.fog_light_color)
		look.set_shader_parameter("light", climate.sun.light_color.lerp(Color.WHITE, 0.45))
		look.set_shader_parameter("shade", climate.world.ambient_light_color)


## A soft round light: colours from the middle to the edge.
static func halo(size: float, colors: PackedColorArray, stops: PackedFloat32Array, billboard := true) -> QuadMesh:
	var fade := Gradient.new()
	fade.colors = colors
	fade.offsets = stops
	var picture := GradientTexture2D.new()
	picture.gradient = fade
	picture.fill = GradientTexture2D.FILL_RADIAL
	picture.fill_from = Vector2(0.5, 0.5)
	picture.fill_to = Vector2(1.0, 0.5)
	picture.width = 128
	picture.height = 128
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.disable_fog = true
	look.albedo_texture = picture
	if billboard:
		look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		look.billboard_keep_scale = true
	var mesh := QuadMesh.new()
	mesh.size = Vector2(size, size)
	mesh.material = look
	return mesh


## A line 8 m long (towards -Z in the model) stretched from a to b.
static func line(a: Vector3, b: Vector3) -> Transform3D:
	var turn := Basis.looking_at(b - a)
	return Transform3D(Basis(turn.x, turn.y, turn.z * ((b - a).length() / 8.0)), a)


## Three puffs of smoke that rise from a chimney for ever.
static func smoke(parent: Node3D, at: Vector3, color := Color("#f3f7ff")) -> void:
	for i in 3:
		var puff := MeshInstance3D.new()
		puff.mesh = Puff.ball(color, 0.34)
		puff.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		puff.visibility_range_end = 70.0
		puff.position = at + Vector3(0.12, 0.75, 0) * i
		parent.add_child(puff)
		var rise := puff.create_tween().set_loops()
		var begin := i / 3.0
		rise.tween_method(func(t: float) -> void:
			var part := fposmod(t + begin, 1.0)
			puff.position = at + Vector3(0.7 * part * part, 2.6 * part, 0)
			puff.scale = Vector3.ONE * maxf(0.02, sin(PI * minf(1.0, part * 1.05)) * (0.7 + part)), 0.0, 1.0, 4.2)
