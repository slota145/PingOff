class_name KartCar
extends Node3D
## A kart (assets/models/kart/car_<id>.glb, tools/blender/kart_cars.py): the game sets the variables below every frame, the kart turns its wheels, leans,
## bobs, dangles what dangles and throws sparks, flames and dust. Put the penguin into seat(). The front is +z, the origin on the ground in the middle.

const IDS: Array[String] = ["red", "sledge", "fish", "bath", "egg", "rocket", "pirate", "donut", "dino", "fire", "monster", "royal", "plow", "blocks", "log", "hover", "cake", "shell", "pumpkin"]
const FILE := "res://assets/models/kart/car_%s.glb"
const NUMBERS := "res://assets/models/kart/cars.json"
const TURN := 0.42  # how far the front wheels turn
const BLUE: Array[Color] = [Color("#35c8ff"), Color("#e6fbff")]
const GOLDEN: Array[Color] = [Color("#ffb01f"), Color("#fff6c2")]
const PINK: Array[Color] = [Color("#ff4fc8"), Color("#ffe3f8")]
## What dangles or turns, by the name of the node: how far (radians) and how fast it sways, or how fast it turns.
const SWAY: Dictionary[String, Vector2] = {"SwayTail": Vector2(0.24, 5.0), "SwayFlag": Vector2(0.26, 7.0), "SwayLantern": Vector2(0.14, 5.5), "SwayDuck": Vector2(0.10, 4.0), "SwayLamps": Vector2(0.08, 6.0)}

static var _numbers: Dictionary = {}
static var _looks: Dictionary[String, Material] = {}
static var _meshes: Dictionary[String, Mesh] = {}

var id := ""
## Metres in a second.
var speed := 0.0
## -1 left .. 1 right.
var steer := 0.0
## -1 .. 1: like steer (the bend goes left .. right), the body rolls to the other side.
var lean := 0.0
## 0 nothing, 1 blue, 2 golden, 3 pink sparks at the back wheels.
var drift := 0
## 0 .. 1: flames from the exhaust.
var boost := 0.0
## Colour of the soft dust behind the back wheels, alpha = how thick, 0 = none.
var snow := Color(1, 1, 1, 0)
## False for karts far away: no dust, no flying sparks.
var rich := true

var _body: Node3D
var _seat: Node3D
var _wheels: Array[Node3D] = []
var _front: Array[bool] = []
var _rests: Array[Basis] = []
var _radii: Array[float] = []
var _turned := 0.0
var _wheel: Node3D
var _wheel_rest: Basis
var _loose: Array[Node3D] = []
var _loose_rests: Array[Basis] = []
var _spins: Array[Node3D] = []
var _springy := 1.0
var _time := randf() * 10.0
var _roll := 0.0
var _pitch := 0.0
var _speed_before := 0.0
var _high := 0.0
var _rush := 0.0
var _steer := 0.0
var _flames: Array[Node3D] = []
var _fire := 0.0
var _glints: Array[MeshInstance3D] = []
var _sparks: CPUParticles3D
var _dust: CPUParticles3D
## A kart without wheels hangs in the air: it sways softly, a light shines below it, its flames are blue.
var _floats := false
var _haze: MeshInstance3D
## The chosen smoke, wings that beat.
var _puffs: Array[CPUParticles3D] = []
var _beats: Array[Node3D] = []


## look: what it wears (KartLook).
static func make(which: String, look := {}) -> KartCar:
	var car := KartCar.new()
	car._build(which if which in IDS else IDS[0], look)
	return car


## seat, wheels, exhaust, sparks, long, wide, high (see kart_cars.py).
static func info(which: String) -> Dictionary:
	if _numbers.is_empty():
		_numbers = JSON.parse_string(FileAccess.get_file_as_string(NUMBERS))
	return _numbers.get(which, _numbers[IDS[0]])


## The node a penguin is put into: its feet stand at the origin, it looks to +z.
func seat() -> Node3D:
	return _seat


## A knock from below: landing, bumping. power about 1 for a jump from a ramp.
func bounce(power: float) -> void:
	_rush -= 2.2 * power


static func _spot(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])


func _build(which: String, look := {}) -> void:
	id = which
	var numbers := info(which)
	_springy = numbers.springy
	_floats = (numbers.wheels as Array).is_empty()
	_body = Node3D.new()
	add_child(_body)
	var model: Node3D = (load(FILE % which) as PackedScene).instantiate()
	for part: Node in model.get_children():
		part.owner = null
		model.remove_child(part)
		var node := part as Node3D
		if node is MeshInstance3D:
			_dress((node as MeshInstance3D).mesh)
			if look.has("paint") and not (node.name as String).begins_with("Wheel"):
				(node as MeshInstance3D).mesh = KartLook.painted((node as MeshInstance3D).mesh, which, look.paint)
		var title := String(node.name)
		if title.begins_with("Wheel"):
			add_child(node)
			_wheels.append(node)
			_rests.append(node.basis)
			_front.append(title[5] == "F")
			_radii.append(numbers.wheels[0] if _front[-1] else numbers.wheels[1])
			continue
		_body.add_child(node)
		if title == "Glow" or title == "Glass":  # lamps that need no light, a windscreen to look through
			(node as MeshInstance3D).material_override = _look("spark" if title == "Glow" else "glass")
			(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if title == "Steer":
			_wheel = node
			_wheel_rest = node.basis
		elif title.begins_with("Sway"):
			_loose.append(node)
			_loose_rests.append(node.basis)
		elif title.begins_with("Spin"):
			_spins.append(node)
	model.free()
	_seat = Node3D.new()
	_seat.position = _spot(numbers.seat)
	_body.add_child(_seat)
	for spot: Array in numbers.exhaust:
		var flame := _part(_flame_mesh(_floats), _look("flame"), _body)
		flame.position = _spot(spot)
		flame.hide()
		_flames.append(flame)
	var points := PackedVector3Array()
	for spot: Array in numbers.sparks:
		points.append(_spot(spot))
		var glint := _part(_glint_mesh(), _look("spark"), self)
		glint.position = _spot(spot) + Vector3(0, 0.06, 0)
		glint.scale = Vector3(1.0 if points[-1].x > 0.0 else -1.0, 1, 1)
		glint.hide()
		_glints.append(glint)
	_sparks = _drops(_dart_mesh(), 22, 0.38, points)
	_sparks.direction = Vector3(0, 0.75, -1)
	_sparks.spread = 38.0
	_sparks.initial_velocity_min = 3.0
	_sparks.initial_velocity_max = 6.5
	_sparks.gravity = Vector3(0, -11, 0)
	_sparks.particle_flag_align_y = true
	if _floats:
		_haze = _part(_haze_mesh(), _look("dust"), self)
	var cloud := PackedVector3Array()
	for i in 12:  # a little heap round each back wheel
		cloud.append(points[i % points.size()] + Vector3(0.17 * sin(i * 2.4), 0.05 + 0.10 * (0.5 + 0.5 * sin(i * 1.7)), 0.12 * cos(i * 2.4)))
	_dust = _drops(_ball_mesh(), 36, 0.5, cloud)
	_dust.material_override = _look("dust")
	_dust.direction = Vector3(0, 0.22, -1)
	_dust.spread = 16.0
	_dust.gravity = Vector3(0, 0.5, 0)
	_dust.damping_min = 3.0
	_dust.damping_max = 5.0
	_dust.scale_amount_min = 0.9
	_dust.scale_amount_max = 1.7
	var grow := Curve.new()
	grow.max_value = 2.0
	grow.add_point(Vector2(0, 0.5))
	grow.add_point(Vector2(0.4, 1.15))
	grow.add_point(Vector2(1, 1.35))
	_dust.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.5))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	_dust.color_ramp = fade
	_wear(look, numbers)


## Everything that is not paint.
func _wear(look: Dictionary, numbers: Dictionary) -> void:
	if look.has("wheel"):
		if _floats:
			var light := _look("dust").duplicate() as StandardMaterial3D
			light.albedo_color = KartLook.HAZES[look.wheel].lerp(Color.WHITE, 0.15)
			_haze.mesh = _haze_mesh(true)
			_haze.material_override = light
		var model := KartLook.model("wheel", look.wheel)
		for i in _wheels.size():
			if model == null:
				break
			var old := _wheels[i]
			var node := model.duplicate() as Node3D
			_own(node)
			add_child(node)
			node.position = old.position
			_rests[i] = _rests[i].orthonormalized().scaled_local(Vector3.ONE * _radii[i])
			_wheels[i] = node
			remove_child(old)
			old.free()
		if model:
			model.free()
	if look.has("sticker"):
		var skin := KartLook.sticker(id, look.sticker)
		if skin:
			_body.add_child(skin)
	if look.has("tail"):
		var tail := KartLook.model("tail", look.tail)
		if tail:
			_own(tail)
			tail.position = KartLook.tail_place(id)
			_body.add_child(tail)
			if look.tail == "jets":
				for x: float in [-0.31, 0.31]:
					var flame := _part(_flame_mesh(_floats), _look("flame"), tail)
					flame.position = Vector3(x, 0.405, -0.43)
					flame.hide()
					_flames.append(flame)
	if look.has("smoke"):
		var places: Array[Vector3] = []
		for spot: Array in numbers.exhaust:
			places.append(_spot(spot))
		_puffs = KartLook.smoke(look.smoke, places)
		for one in _puffs:
			add_child(one)


## Its materials and what moves on it.
func _own(model: Node3D) -> void:
	for node: Node in [model] + model.find_children("*", "Node3D", true, false):
		var title := String(node.name)
		if node is MeshInstance3D:
			_dress((node as MeshInstance3D).mesh)
			if title.begins_with("Glow"):
				(node as MeshInstance3D).material_override = _look("spark")
				(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if title.begins_with("SwayWing"):
			_beats.append(node as Node3D)
		elif title.begins_with("Sway"):
			_loose.append(node as Node3D)
			_loose_rests.append((node as Node3D).basis)
		elif title.begins_with("Spin"):
			_spins.append(node as Node3D)


static func _dress(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var look := mesh.surface_get_material(i) as BaseMaterial3D
		if look and not look.vertex_color_use_as_albedo:
			look.vertex_color_use_as_albedo = true


func _process(delta: float) -> void:
	_time += delta
	var far := 1.0 - exp(-9.0 * delta)
	_steer = lerpf(_steer, steer, 1.0 - exp(-14.0 * delta))
	_turned = fposmod(_turned + speed * delta, TAU * 100.0)
	for i in _wheels.size():
		var turn := Basis(Vector3.UP, -_steer * TURN) if _front[i] else Basis.IDENTITY
		_wheels[i].basis = turn * Basis(Vector3.RIGHT, _turned / _radii[i]) * _rests[i]
	if _wheel:
		_wheel.basis = _wheel_rest * Basis(Vector3.UP, -_steer * 1.3)
	# the body on its springs
	var fast := clampf(absf(speed) / 24.5, 0.0, 1.3)
	var push := clampf((speed - _speed_before) / maxf(delta, 0.001) / 30.0, -1.0, 1.0)
	_speed_before = speed
	_roll = lerpf(_roll, -lean * 0.13 * sqrt(_springy), far)
	_pitch = lerpf(_pitch, -push * 0.07 - boost * 0.045, far)
	var step := minf(delta, 0.05)
	_rush += (-_high * 190.0 / _springy - _rush * 9.0 / sqrt(_springy)) * step
	_high = clampf(_high + _rush * step, -0.11, 0.24)
	var bob := (sin(_time * 17.0) * 0.007 + sin(_time * 10.3) * 0.006) * fast * _springy + sin(_time * 5.0) * 0.006 * (1.0 - minf(fast, 1.0))
	_body.position.y = _high + bob
	_body.rotation = Vector3(_pitch + cos(_time * 11.0) * 0.006 * fast * _springy, 0, _roll + sin(_time * 8.3) * 0.006 * fast * _springy)
	if _floats:
		_body.position.y = _high + sin(_time * 2.6) * 0.045
		_body.rotation = Vector3(_pitch + cos(_time * 1.9) * 0.014, 0, _roll * 1.3 + sin(_time * 1.5) * 0.022)
		var shine := 1.0 + 0.05 * sin(_time * 5.2) + 0.12 * boost - 0.5 * _body.position.y
		_haze.scale = Vector3(shine, 1, shine)
	for i in _loose.size():
		var way: Vector2 = SWAY.get(String(_loose[i].name), Vector2(0.12, 5.0))
		var beat := sin(_time * way.y + i) * way.x * (0.35 + 0.65 * minf(fast, 1.0))
		var turn := Basis(Vector3.UP, beat + _steer * way.x) if way.x > 0.2 else Basis.from_euler(Vector3(cos(_time * way.y * 1.3) * way.x * 0.5, 0, beat + _steer * way.x))
		_loose[i].basis = turn * _loose_rests[i]
	for node in _beats:
		node.rotation.z = (1.0 if node.position.x > 0.0 or String(node.name).ends_with("L") else -1.0) * (0.10 + 0.22 * boost) * sin(_time * (5.0 + 9.0 * minf(fast + boost, 1.6)))
	for one in _puffs:
		one.emitting = rich and speed > 2.0
		one.speed_scale = 0.8 + 0.5 * fast + 0.6 * boost
	for node in _spins:
		node.rotate_object_local(Vector3.UP, delta * 5.0)
	_burn(delta, fast)


func _burn(delta: float, fast: float) -> void:
	_fire = lerpf(_fire, boost, 1.0 - exp(-(16.0 if boost > _fire else 7.0) * delta))
	for i in _flames.size():
		var flame := _flames[i]
		var fire := maxf(_fire, 0.24) if _floats else _fire  # its jets never go out
		flame.visible = fire > 0.04
		if flame.visible:
			var flicker := 1.0 + 0.16 * sin(_time * 47.0 + i * 2.0) + 0.12 * sin(_time * 71.0 + i)
			var thick := (1.0 if _flames.size() > 1 else 1.45) * (0.55 + 0.45 * fire)
			flame.scale = Vector3(thick, thick, (0.35 + 0.75 * fire) * flicker * (1.0 if _flames.size() > 1 else 1.3))
	for i in _glints.size():
		var glint := _glints[i]
		glint.visible = drift > 0
		if drift > 0:
			glint.material_override = _look(["", "blue", "golden", "pink"][drift])
			var size := (0.7 + 0.35 * drift) * (0.85 + 0.3 * absf(sin(_time * 39.0 + i * 1.7)))
			glint.scale = Vector3(size if glint.position.x > 0.0 else -size, size * (0.85 + 0.3 * absf(sin(_time * 53.0 + i))), size)
	_sparks.emitting = drift > 0 and rich
	if _sparks.emitting:
		var pair: Array[Color] = [BLUE, GOLDEN, PINK][drift - 1]
		_sparks.color = pair[0].lerp(pair[1], 0.35)
	_dust.emitting = rich and snow.a > 0.0 and fast > 0.15
	if _dust.emitting:
		_dust.color = snow
		_dust.initial_velocity_min = 2.0 * fast
		_dust.initial_velocity_max = 4.5 * fast


# --- small meshes, made once for all karts ---

func _part(mesh: Mesh, look: Material, to: Node3D) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = look
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(node)
	return node


func _drops(mesh: Mesh, amount: int, time: float, points: PackedVector3Array) -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.mesh = mesh
	drops.material_override = _look("spark")
	drops.amount = amount
	drops.lifetime = time
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	drops.emission_points = points
	drops.local_coords = true  # they fly backwards from the kart: left behind in the world they would be single dots at this speed
	drops.scale_amount_min = 0.5
	drops.scale_amount_max = 1.3
	var shrink := Curve.new()
	shrink.add_point(Vector2(0, 0.7))
	shrink.add_point(Vector2(0.25, 1))
	shrink.add_point(Vector2(1, 0.05))
	drops.scale_amount_curve = shrink
	drops.emitting = false
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(drops)
	return drops


## Kinds of materials as in ShaderWarm: flame and spark are "2uc", blue and golden are "2uc" with a colour, dust and glass are "2ucsan".
static func _look(what: String) -> Material:
	if not _looks.has(what):
		var look := StandardMaterial3D.new()
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		look.vertex_color_use_as_albedo = true
		look.cull_mode = BaseMaterial3D.CULL_DISABLED
		look.albedo_color = BLUE[0].lerp(BLUE[1], 0.25) if what == "blue" else GOLDEN[0].lerp(GOLDEN[1], 0.2) if what == "golden" else PINK[0].lerp(PINK[1], 0.2) if what == "pink" else Color.WHITE
		if what == "glass":
			look.albedo_color.a = 0.36
		if what == "dust" or what == "glass":
			look.vertex_color_is_srgb = true
			look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			look.disable_receive_shadows = true
		_looks[what] = look
	return _looks[what]


static func _mesh(what: String, points: PackedVector3Array, colors: PackedColorArray) -> Mesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = colors
	var normals := PackedVector3Array()
	normals.resize(points.size())
	normals.fill(Vector3.UP)
	arrays[Mesh.ARRAY_NORMAL] = normals
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	_meshes[what] = mesh
	return mesh


## A cartoon flame along -z: a short white one, over it tongues of yellow and orange which are open at the back.
static func _flame_mesh(cool := false) -> Mesh:
	var what := "flame_cool" if cool else "flame"
	if _meshes.has(what):
		return _meshes[what]
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	var layers := [[0.12, 0.17, 0.62, Color("#ff5a12"), Color("#ff9a1c")], [0.085, 0.125, 0.78, Color("#ffb21f"), Color("#ffd83a")], [0.05, 0.075, 0.92, Color("#fff3b0"), Color("#ffffff")]]
	if cool:
		layers = [[0.12, 0.15, 0.62, Color("#1f9df0"), Color("#38d8f7")], [0.085, 0.11, 0.80, Color("#46e2fa"), Color("#a5f6ff")], [0.05, 0.065, 0.96, Color("#d9fdff"), Color("#ffffff")]]
	var n := 10
	for layer: Array in layers:
		for i in n:
			var a := TAU * i / n
			var b := TAU * (i + 1) / n
			var from_a := Vector3(cos(a), sin(a), 0)
			var from_b := Vector3(cos(b), sin(b), 0)
			var mid_a: Vector3 = from_a * layer[1] + Vector3(0, 0, -0.22)
			var mid_b: Vector3 = from_b * layer[1] + Vector3(0, 0, -0.22)
			var tip := (from_a + from_b) * 0.5 * float(layer[1]) * 0.55 + Vector3(0, 0, -float(layer[2]) * (1.0 if i % 2 == 0 else 0.72))
			for p: Vector3 in [from_a * layer[0], from_b * layer[0], mid_b, from_a * layer[0], mid_b, mid_a]:
				points.append(p)
				colors.append((layer[4] as Color).srgb_to_linear())
			for p: Vector3 in [mid_a, mid_b, tip]:
				points.append(p)
				colors.append((layer[3] as Color).srgb_to_linear())
	return _mesh(what, points, colors)


## Rays from the ground behind a wheel, to the outside and backwards; x > 0 is outside.
static func _glint_mesh() -> Mesh:
	if _meshes.has("glint"):
		return _meshes["glint"]
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	for ray: Vector3 in [Vector3(0.62, 0.22, -0.42), Vector3(0.38, 0.52, -0.40), Vector3(0.10, 0.36, -0.62), Vector3(-0.30, 0.40, -0.45), Vector3(0.72, 0.03, -0.16), Vector3(-0.42, 0.10, -0.40), Vector3(0.05, 0.10, -0.80)]:
		var way := ray.normalized()
		for side: Vector3 in [way.cross(Vector3.UP).normalized() * 0.055, way.cross(Vector3.BACK).normalized() * 0.055]:
			var middle := ray * 0.28
			for p: Vector3 in [Vector3.ZERO, middle + side, middle - side]:
				points.append(p)
				colors.append(Color.WHITE)
			for p: Vector3 in [middle + side, ray, middle - side]:
				points.append(p)
				colors.append(Color(0.75, 0.75, 0.75) if p == ray else Color.WHITE)
	return _mesh("glint", points, colors)


## The light on the ground below a kart that floats: bright in the middle, gone at the edge.
static func _haze_mesh(plain := false) -> Mesh:
	var what := "haze_plain" if plain else "haze"
	if _meshes.has(what):
		return _meshes[what]
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	var rings: Array[Vector2] = [Vector2(0.0, 0.85), Vector2(0.45, 0.70), Vector2(0.75, 0.32), Vector2(1.0, 0.0)]  # how far out, how bright
	var n := 24
	for k in rings.size() - 1:
		for i in n:
			for corner: Vector2i in [Vector2i(k, i), Vector2i(k + 1, i), Vector2i(k + 1, i + 1), Vector2i(k, i), Vector2i(k + 1, i + 1), Vector2i(k, i + 1)]:
				var a := TAU * corner.y / n
				points.append(Vector3(cos(a) * 1.12 * rings[corner.x].x, 0.075, sin(a) * 1.55 * rings[corner.x].x))
				colors.append(Color(Color.WHITE if plain else Color("#c9fcff").lerp(Color("#22d3f2"), minf(rings[corner.x].x * 1.6, 1.0)), rings[corner.x].y))
	return _mesh(what, points, colors)


static func _dart_mesh() -> Mesh:
	if _meshes.has("dart"):
		return _meshes["dart"]
	return _mesh_of_rings("dart", 4, [Vector2(0.0, -0.11), Vector2(0.028, 0.02), Vector2(0.0, 0.11)])


static func _ball_mesh() -> Mesh:
	if _meshes.has("ball"):
		return _meshes["ball"]
	return _mesh_of_rings("ball", 7, [Vector2(0.0, -0.10), Vector2(0.087, -0.05), Vector2(0.087, 0.05), Vector2(0.0, 0.10)])


static func _mesh_of_rings(what: String, around: int, rings: Array[Vector2]) -> Mesh:
	var points := PackedVector3Array()
	for k in rings.size() - 1:
		for i in around:
			var a := TAU * i / around
			var b := TAU * (i + 1) / around
			var p := Vector3(cos(a) * rings[k].x, rings[k].y, sin(a) * rings[k].x)
			var q := Vector3(cos(b) * rings[k].x, rings[k].y, sin(b) * rings[k].x)
			var r := Vector3(cos(b) * rings[k + 1].x, rings[k + 1].y, sin(b) * rings[k + 1].x)
			var s := Vector3(cos(a) * rings[k + 1].x, rings[k + 1].y, sin(a) * rings[k + 1].x)
			points.append_array([p, q, r, p, r, s])
	var colors := PackedColorArray()
	colors.resize(points.size())
	colors.fill(Color.WHITE)
	return _mesh(what, points, colors)
