extends SeaBig
## The narwhal: swims calmly, rears its horn, catches rings of little fish with it.
## Tapped: a jump in which the horn draws a sparkling rainbow in the air.

const RING := 5.2
const TIP := Vector3(0, 1.11, 0.36)

var _ring := 0.0
var _rear := 0.0
var _rear_left := 0.0
var _painting := false
var _next_spark := 0.0
var _bow: MeshInstance3D


func setup() -> void:
	need = 0.72
	nose = 0.55
	tail = 0.80
	super()
	radius = 0.6
	tall = 0.95
	hub = Vector3(0, 0.40, 0.05)
	pose(0.0)


func cruise() -> float:
	return 0.6


func idle_show() -> void:
	if randf() < 0.6:
		_ring = 0.001
		_left = maxf(_left, RING + 0.6)
	elif randf() < 0.7:
		_rear_left = 2.6


func play() -> void:
	joy = 4.0
	if _doing == Doing.JUMP or leaping() or (_doing == Doing.DIVE and under > 0.4):
		return
	_ring = 0.0
	_rear_left = 0.0
	_painting = true
	jump(1.75, 1.6, 1.35, 1.6)


func took_off() -> void:
	sound("jump", -11.0, 0.85)
	sound("crystal", -9.0, 1.1)
	admire()
	if not unseen:
		_draw_bow()


func landed() -> void:
	_painting = false
	_rear_left = 1.6


## The rainbow along the way of the horn: a ribbon standing in the air, drawn from its beginning.
func _draw_bow() -> void:
	if is_instance_valid(_bow):
		_bow.queue_free()
	var way := (_to - _from).slide(Vector3.UP)
	way = way.normalized() if way.length() > 0.1 else enclosure.camera.global_basis.x.slide(Vector3.UP).normalized()
	var middle := (_from + _to) / 2.0
	middle.y = sea.water - 0.05
	var half := maxf(0.9, _from.distance_to(_to) / 2.0 + 0.45)
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var order := PackedInt32Array()
	for i in 33:
		var a := PI * (1.0 - i / 32.0)
		for k in 2:
			var r := 1.0 if k == 0 else 0.80
			points.append(way * cos(a) * half * r + Vector3.UP * sin(a) * (2.55 - 0.42 * k))
			uvs.append(Vector2(i / 32.0, k))
		if i > 0:
			var n := i * 2
			order.append_array([n - 2, n - 1, n, n - 1, n + 1, n])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := ShaderMaterial.new()
	look.shader = preload("res://assets/shaders/bow.gdshader")
	look.set_shader_parameter("drawn", 0.0)
	look.set_shader_parameter("strength", 0.85)
	_bow = MeshInstance3D.new()
	_bow.mesh = mesh
	_bow.material_override = look
	_bow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bow.position = middle
	enclosure.add_child(_bow)
	var show_bow := _bow.create_tween()
	show_bow.tween_property(look, "shader_parameter/drawn", 1.06, _air).from(0.0)
	show_bow.tween_interval(1.5)
	show_bow.tween_property(look, "shader_parameter/strength", 0.0, 0.8).from(0.85)
	show_bow.tween_callback(_bow.queue_free)


func pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-5.0 * delta) if delta > 0.0 else 1.0
	_rear_left -= delta
	var beat := time * lerpf(1.8, 3.8, _pace)
	var amount := lerpf(0.07, 0.17, _pace)
	var up := 1.0 if _rear_left > 0.0 else 0.55 if _ring > 0.0 else 0.0
	_rear = lerpf(_rear, up, soft * 0.6)
	var pitch := sin(time * 1.1) * 0.035 - 0.15 * (1.0 - _pace) - 0.42 * _rear
	var lift := 0.13 + sin(time * 1.25) * 0.035 + 0.10 * _rear
	var squash := 1.0 + sin(time * 1.9) * 0.012
	var flap := sin(time * 1.5) * 0.13 + _rear * (0.25 + sin(time * 7.0) * 0.15)
	var arch := 0.0
	if _doing == Doing.JUMP:
		var now := jump_pose()
		var t := flown()
		pitch = now.x
		lift = 0.13 + now.y
		squash = now.z
		beat = time * 11.0
		arch = lerpf(-0.10, 0.12, t) * sin(t * PI) * 2.0
		flap = 0.45 * sin(t * PI) + sin(time * 18.0) * 0.25 * sin(t * PI)
		_sparkle(delta, t)
	elif _doing == Doing.DIVE and not _moved_over:
		pitch += 0.85 * sin(under * PI * 0.8)
	elif leaping():
		pitch = 0.2
		amount = 0.2
		beat = time * 13.0
	var circle := Basis(Vector3.BACK, sin(time * 5.0) * 0.12 * _rear + sin(time * 0.9) * 0.04)
	hold((Basis(Vector3.RIGHT, pitch) * circle).scaled_local(Vector3(1.0 / sqrt(squash), 1.0 / sqrt(squash), squash)), Vector3(0, lift - under * 1.65, 0))
	for i in 4:
		flex("B%d" % (i + 1), sin(beat - i * 0.75) * amount * (0.4 + 0.35 * i) + arch + 0.06 * _rear, sin(time * 0.8 - i * 0.5) * 0.05)
	bend("FlipperL", Vector3(sin(time * 1.2) * 0.1, 0, flap))
	bend("FlipperR", Vector3(sin(time * 1.2) * 0.1, 0, -flap))
	_twirl(delta)


## Sparks from the tip of the horn.
func _sparkle(delta: float, t: float) -> void:
	_next_spark -= delta
	if not _painting or t <= 0.0 or t >= 1.0 or _next_spark > 0.0:
		return
	_next_spark = 0.13
	Puff.burst(enclosure, model.global_transform * TIP, 6, 180.0, 1.1, [Color("#fff2a8"), Color("#ffffff"), Color("#ffc4ec")].pick_random(), 0.035, 0.9, Vector3.UP, -1.5)


## A ring of fish comes down on the horn, turns round it and flies away.
func _twirl(delta: float) -> void:
	var ring := _parts["Ring"]
	if _ring <= 0.0:
		if ring.visible:
			ring.hide()
		return
	var before := _ring
	_ring += delta
	ring.show()
	var down := smoothstep(0.0, 1.0, _ring)
	var away := smoothstep(RING - 1.0, RING, _ring)
	if before < 0.85 and _ring >= 0.85:
		sound("bell", -20.0, 1.5)
		joy = 2.4
	var along := Vector3(0, 0.95, 0.31)
	var off := (1.0 - down) * 1.1 + away * 1.4
	var wobble := Basis(Vector3.RIGHT, sin(time * 9.0) * 0.14 * down)
	ring.transform = Transform3D((Basis(Vector3.RIGHT, 0.32) * wobble * Basis(Vector3.UP, time * (4.0 + 6.0 * down))).scaled_local(Vector3.ONE * maxf(0.001, smoothstep(0.0, 0.3, _ring) * (1.0 - away) * (1.0 + 0.4 * (1.0 - down)))),
		_built["Ring"].origin + along * off)
	if _ring > RING or _doing == Doing.DIVE:
		_ring = 0.0
