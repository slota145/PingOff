class_name SeaBlasts
extends Node3D
## What the guns of the ships look like in the air and where they come down: five kinds of shots with tails, fireworks, and the ring that shows where a gun aims.

const COLORS: Array[Color] = [Color("#ff5f6d"), Color("#ffd23c"), Color("#5fd0ff"), Color("#8be36b"), Color("#d78bff")]
const RING_DOTS := 14

var world: SeaWorld
var _tails: Dictionary[Color, ArrayMesh] = {}
var _ring: MeshInstance3D
var _dots: Array[MeshInstance3D] = []
var _looks: Dictionary[String, StandardMaterial3D] = {}


# --- shots ---

static var _pink: Mesh


## A pink soap bubble that is easy to see over the blue water.
static func bubble() -> Mesh:
	if not _pink:
		_pink = FloeKit.bubble().duplicate()
		var look_ := (FloeKit.bubble() as SphereMesh).material.duplicate() as StandardMaterial3D
		look_.albedo_color = Color(1.0, 0.55, 0.92, 0.34)
		(_pink as SphereMesh).material = look_
		(_pink as SphereMesh).radial_segments = 32
		(_pink as SphereMesh).rings = 16
	return _pink


## One ball with its tail; the tail looks back along -z.
func ball(kind: String) -> Node3D:
	var node := Node3D.new()
	var size: float = SeaAmmo.KINDS[kind].size
	var body: Node3D
	match kind:
		"rocket":
			body = (load("res://assets/models/hugs/rocket.glb") as PackedScene).instantiate()
			KartWorld.painted(body)
			body.scale = Vector3.ONE * 1.9
		"bubble":
			var glass := MeshInstance3D.new()
			glass.mesh = bubble()
			body = glass
			body.scale = Vector3.ONE * 1.7
		_:
			body = SeaKit.light("snowball")
			body.scale = Vector3.ONE * size
	body.name = "Body"
	node.add_child(body)
	if kind != "bubble":
		var tail := MeshInstance3D.new()
		tail.name = "Tail"
		tail.mesh = _tail(Color("#ffb347") if kind == "rocket" else Color("#eaf7ff"))
		tail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tail.scale = Vector3(size * 0.42, size * 0.42, 1.0)
		node.add_child(tail)
	add_child(node)
	return node


## Two crossed stripes that get thin and clear.
func _tail(color: Color) -> ArrayMesh:
	if _tails.has(color):
		return _tails[color]
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	for way: Vector3 in [Vector3.RIGHT, Vector3.UP]:
		points.append_array([way, -way, Vector3(0, 0, -1)])
		colors.append_array([Color(color, 0.75), Color(color, 0.75), Color(color, 0.0)])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, look("tail", Color.WHITE))
	_tails[color] = mesh
	return mesh


## A glowing see-through colour of its own.
func look(id: String, color: Color) -> StandardMaterial3D:
	if not _looks.has(id):
		var one := StandardMaterial3D.new()
		one.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		one.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		one.vertex_color_use_as_albedo = true
		one.cull_mode = BaseMaterial3D.CULL_DISABLED
		one.albedo_color = color
		_looks[id] = one
	return _looks[id]


## Along its way: the nose ahead, the tail as long as it is fast.
func fly(node: Node3D, at: Vector3, kind: String, age: float) -> void:
	var by := at - node.position
	node.position = at
	if by.length_squared() > 0.0004 and node.has_meta("flew"):
		node.look_at(at - by, Vector3.UP if absf(by.normalized().y) < 0.98 else Vector3.RIGHT)  # +z ahead
		var tail := node.get_node_or_null("Tail") as Node3D
		if tail:
			tail.scale.z = minf(float(node.get_meta("flew")), by.length() * (7.0 if kind != "giant" else 9.0))
			node.set_meta("flew", float(node.get_meta("flew")) + by.length())
	else:
		node.set_meta("flew", 0.0)
	var body := node.get_node("Body") as Node3D
	if kind == "bubble":
		body.scale = Vector3(1.7 + 0.12 * sin(age * 14.0), 1.7 - 0.12 * sin(age * 14.0), 1.7)
	elif kind == "rocket":
		body.rotation = Vector3(PI * 0.5, 0, age * 9.0)
	else:
		body.rotation.x = age * 7.0


# --- where it comes down ---

func hits(at: Vector3, kind: String, mine: bool) -> void:
	match kind:
		"giant":
			Puff.burst(self, at, 60, 80.0, 14.0, Color("#f7fcff"), 0.85, 1.6)
			Puff.burst(self, at, 26, 60.0, 18.0, Color("#dff1ff"), 0.40, 1.7)
			wave(at, 11.0, Color("#ffffff"))
			Sounds.play(self, "sea_smash", -2.0, randf_range(0.92, 1.05))
		"rocket":
			firework(at + Vector3.UP * 1.5, 1.15)
		"bubble":
			Puff.burst(self, at, 26, 80.0, 5.0, Color("#ffb8f0"), 0.16, 1.0, Vector3.UP, -1.0)
			Sounds.play(self, "bubble_lift", -4.0)
		"triple":
			Puff.burst(self, at, 18, 80.0, 9.0, Color("#f7fcff"), 0.46, 1.2)
			Sounds.play(self, "snow_hit", -10.0 if mine else -8.0, randf_range(0.95, 1.25))
		_:
			Puff.burst(self, at, 36, 80.0, 10.5, Color("#f7fcff"), 0.58, 1.3)
			wave(at, 5.0, Color("#ffffff"))
			Sounds.play(self, "snow_boom" if mine else "snow_hit", -7.0 if mine else -5.0, randf_range(0.92, 1.1))


## A ring that runs away from a blow.
func wave(at: Vector3, wide: float, color: Color) -> void:
	var node := MeshInstance3D.new()
	node.mesh = SeaBoardingView.sickle(0.0, TAU, 0.72)
	var paint := look("tail", Color.WHITE).duplicate() as StandardMaterial3D
	paint.albedo_color = color
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	node.position = at
	node.scale = Vector3.ONE * wide * 0.15
	var go := node.create_tween()
	go.tween_property(node, "scale", Vector3.ONE * wide, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	go.parallel().tween_property(paint, "albedo_color:a", 0.0, 0.45)
	go.tween_callback(node.queue_free)


## Coloured stars in all directions, in two rings.
func firework(at: Vector3, big := 1.0) -> void:
	var first := randi() % COLORS.size()
	for i in 3:
		Puff.burst(self, at, int(22 * big), 180.0, (7.0 + i * 3.5) * big, COLORS[(first + i) % COLORS.size()], 0.20 * sqrt(big), 1.1 + 0.15 * i, Vector3.UP, -3.5)
	wave(at, 8.0 * big, COLORS[(first + 1) % COLORS.size()])
	Sounds.play(self, "fireworks", -8.0 if big < 1.0 else -4.0, randf_range(0.95, 1.15))


## A whole barrel of them: flash, a fountain and three more high up.
func barrel(at: Vector3) -> void:
	firework(at + Vector3.UP * 1.5, 1.3)
	Puff.burst(self, at, 40, 22.0, 15.0, Color("#eaffff"), 0.28, 1.3)
	wave(at + Vector3.UP * 0.4, SeaVoyage.BOOM_FAR, Color("#fff2b0"))
	for i in 3:
		get_tree().create_timer(0.22 + 0.2 * i).timeout.connect(func() -> void:
			firework(at + Vector3(randf_range(-5, 5), 6.5 + 2.0 * i, randf_range(-5, 5)), 0.9))


# --- the ring of a gun ---

## Where the shots will land, and dots on the way there.
func show_aim(from: Vector3, goal: Vector3, hot: bool, high: float) -> void:
	if _ring == null:
		_ring = MeshInstance3D.new()
		_ring.mesh = SeaBoardingView.sickle(0.0, TAU, 0.70)
		_ring.material_override = look("ring", Color.WHITE)
		look("ring", Color.WHITE).no_depth_test = true
		_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_ring)
		var drop := SphereMesh.new()
		drop.radius = 0.22
		drop.height = 0.44
		drop.radial_segments = 8
		drop.rings = 4
		drop.material = look("dots", Color.WHITE)
		look("dots", Color.WHITE).no_depth_test = true
		for i in RING_DOTS:
			var dot := MeshInstance3D.new()
			dot.mesh = drop
			dot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(dot)
			_dots.append(dot)
	var color := Color("#ff5a4a") if hot else Color("#ffffff")
	look("ring", color).albedo_color = color
	look("dots", color).albedo_color = Color(color, 0.85)
	_ring.show()
	_ring.position = goal + Vector3.UP * 0.5
	_ring.scale = Vector3.ONE * (4.6 + 0.3 * sin(Time.get_ticks_msec() * 0.006) - 0.5 * float(hot))
	for i in _dots.size():
		var t := (i + 0.6) / RING_DOTS
		_dots[i].show()
		_dots[i].position = arc(from, goal, t, high)
		_dots[i].scale = Vector3.ONE * (0.6 + 0.9 * t)


func hide_aim() -> void:
	if _ring and _ring.visible:
		_ring.hide()
		for dot in _dots:
			dot.hide()


static func arc(from: Vector3, goal: Vector3, t: float, high: float) -> Vector3:
	return from.lerp(goal, t) + Vector3.UP * sin(t * PI) * (1.6 + from.distance_to(goal) * 0.14) * high
