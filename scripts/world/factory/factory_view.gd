class_name FactoryView
extends Node3D
## The picture of the factory: hall, belts, arms, machines and everything that lies on them. The rules are in factory_works.gd, one tile = 1 m.
## Things of which there are many (belts, goods, arms) are drawn as crowds, machines are nodes of their own.

const TOP := 0.47
## The slope of a tunnel: how long it is, and how low it ends.
const RAMP := 0.8
const LOW := 0.13
const ARMS: Array[String] = ["Base", "Post", "Upper", "Fore", "Claw", "ClawShut"]
const LONG: Dictionary[String, float] = {"arm": 0.62, "arm_long": 1.08}
const SHOULDER := 0.52
## How far parts swing: needles of dials more than booms.
const ROCKS: Dictionary[String, float] = {"can": 0.55, "lab": 0.16}

var works: FactoryWorks
var hall: Node3D
var clock := 0.0
var sun: DirectionalLight3D
var _nodes: Dictionary[FactoryThing, Node3D] = {}
var _moving: Dictionary[FactoryThing, Array] = {}
var _crowds: Dictionary[String, MultiMeshInstance3D] = {}
var _arms: Array[FactoryThing] = []
var _forks: Array[FactoryThing] = []
var _arm_was: PackedFloat32Array = []
var _dirty := true
var _rubber: ShaderMaterial
var _lamps: Array[Node3D] = []
var _hands: Array[Node3D] = []
var _tiles: MultiMeshInstance3D
var _air: WorldEnvironment


func build(works_: FactoryWorks) -> void:
	works = works_
	_rubber = ShaderMaterial.new()
	_rubber.shader = load("res://assets/shaders/factory_belt.gdshader")
	works.built.connect(_on_built)
	works.gone.connect(_on_gone)
	works.changed.connect(func() -> void: _dirty = true)
	works.made.connect(_on_made)
	_sea()
	_make_tiles()
	show_hall()
	for thing in works.things:
		_on_built(thing)
		if _nodes.has(thing):
			_nodes[thing].scale = Vector3.ONE
	_light()


func show_hall() -> void:
	if hall:
		hall.queue_free()
	hall = FactoryKit.model("hall_%d" % works.hall)
	add_child(hall)
	for flat: String in ["Floor", "Body_ground"]:
		var part := hall.find_child(flat, true, false) as GeometryInstance3D
		if part:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_lamps.clear()
	_hands.clear()
	for part: Node3D in hall.find_children("*", "Node3D", true, false):
		if part.name.begins_with("Smoke"):
			part.add_child(smoke())
		elif part.name.begins_with("SpinZ"):
			_hands.append(part)


static func smoke() -> CPUParticles3D:
	var puffs := CPUParticles3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.28
	ball.height = 0.56
	ball.radial_segments = 10
	ball.rings = 5
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.vertex_color_use_as_albedo = true
	ball.material = look
	puffs.mesh = ball
	puffs.amount = 9
	puffs.lifetime = 3.6
	puffs.preprocess = 3.0
	puffs.direction = Vector3(0.3, 1, 0)
	puffs.spread = 9.0
	puffs.gravity = Vector3(0.25, 0.05, 0)
	puffs.initial_velocity_min = 0.6
	puffs.initial_velocity_max = 0.9
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(1, 1.7))
	grow.max_value = 2.0
	puffs.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.85))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	puffs.color_ramp = fade
	return puffs


func _sea() -> void:
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(260, 260)
	water.mesh = plane
	water.position = Vector3(12, -0.9, 6)
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/water.gdshader")
	water.material_override = look
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


func _light() -> void:
	sun = DirectionalLight3D.new()
	sun.rotation = Vector3(-0.98, 0.62, 0)
	sun.light_color = Color("#fff0da")
	sun.light_energy = 0.80
	sun.light_specular = 0.3
	sun.shadow_enabled = Game.shadows()
	sun.shadow_opacity = 0.55
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 70.0
	get_parent().add_child(sun)  # it shines on the field, too, when the hall is hidden
	_air = WorldEnvironment.new()
	_air.environment = Environment.new()
	_air.environment.background_mode = Environment.BG_COLOR
	_air.environment.background_color = Color("#9fd9ee")
	_air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_air.environment.ambient_light_color = Color("#cfdff5")
	_air.environment.ambient_light_energy = 0.62
	get_parent().add_child(_air)


# --- crowds ---

func _crowd(id: String, mesh: Mesh, shadows := true) -> MultiMeshInstance3D:
	if not _crowds.has(id):
		var node := MultiMeshInstance3D.new()
		node.multimesh = MultiMesh.new()
		node.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		node.multimesh.mesh = mesh
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(32, 6, 22))
		add_child(node)
		_crowds[id] = node
	return _crowds[id]


func _fill(id: String, mesh: Mesh, all: Array[Transform3D], shadows := true) -> void:
	if all.is_empty() and not _crowds.has(id):
		return
	var many := _crowd(id, mesh, shadows).multimesh
	if many.instance_count < all.size():
		many.instance_count = maxi(all.size(), many.instance_count * 2 + 8)
	for i in all.size():
		many.set_instance_transform(i, all[i])
	many.visible_instance_count = all.size()


static func turned(way: int) -> Basis:
	return Basis(Vector3.UP, -way * PI / 2.0)


static func spot(thing: FactoryThing) -> Vector3:
	var middle := thing.middle()
	return Vector3(middle.x, 0, middle.y)


func _belts() -> void:
	var lists: Dictionary[String, Array] = {}
	for id: String in ["belt_straight", "belt_right", "belt_left", "belt_end", "splitter", "crossing", "tunnel"]:
		var all: Array[Transform3D] = []
		lists[id] = all
	for id: String in ["rubber_0", "rubber_1", "rubber_-1", "rubber_2", "rubber_3"]:
		var all: Array[Transform3D] = []
		lists[id] = all
	_arms.clear()
	_forks.clear()
	for thing in works.things:
		var at := spot(thing)
		match thing.role:
			"belt":
				var bend := works.shape(thing)
				var place := Transform3D(turned(thing.way - bend), at)
				lists["belt_straight" if bend == 0 else "belt_right" if bend > 0 else "belt_left"].append(place)
				lists["rubber_%d" % bend].append(place.translated(Vector3(0, TOP, 0)))
				if not works.goes_on(thing):
					lists["belt_end"].append(Transform3D(turned(thing.way), at))
			"fork":
				_forks.append(thing)
				lists["splitter"].append(Transform3D(Basis.IDENTITY, at))
			"bridge":
				lists["crossing"].append(Transform3D(Basis.IDENTITY, at))
				for way in 2:
					lists["rubber_0"].append(Transform3D(turned(_bridge_way(thing, way)), at + Vector3(0, TOP + 0.004 * way, 0)))
			"tunnel", "tunnel_out":
				var out := int(thing.role == "tunnel_out")
				lists["tunnel"].append(Transform3D(turned(thing.way + 2 * out), at))
				lists["rubber_%d" % (2 + out)].append(Transform3D(turned(thing.way), at))
			"arm":
				_arms.append(thing)
	for id in lists:
		if id.begins_with("rubber"):
			_fill(id, _strip(int(id.trim_prefix("rubber_"))), lists[id], false)
		elif not lists[id].is_empty() or _crowds.has(id):
			_fill(id, FactoryKit.mesh(id, "Body"), lists[id])
	_arm_was.resize(_arms.size() * 2)
	_arm_was.fill(-9.0)
	for kind: String in LONG:
		var count := _arms.filter(func(arm: FactoryThing) -> bool: return arm.kind == kind).size()
		if count == 0 and not _crowds.has(kind + "Base"):
			continue
		for part in ARMS:
			var many := _crowd(kind + part, FactoryKit.mesh(kind, part)).multimesh
			if many.instance_count < count:
				many.instance_count = count + 8
			many.visible_instance_count = count


## Which way the things go along this axis of a bridge.
func _bridge_way(bridge: FactoryThing, axis: int) -> int:
	var before := works.thing_at(bridge.at - FactoryBook.WAYS[axis])
	return axis if before and (before.role != "belt" or before.way == axis) else axis + 2


## The moving rubber of a belt: straight, round the corner to the right (1) or to the left (-1), down into a tunnel (2) or up again (3).
func _strip(bend: int) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_normal(Vector3.UP)
	var steps := 1 if bend == 0 or bend > 1 else 8
	var point := func(i: int, side: float) -> void:
		var t := float(i) / steps
		tool.set_uv(Vector2(t, side))
		if bend == 0:
			tool.add_vertex(Vector3(t - 0.5, 0, side * 0.375))
		elif bend > 1:
			tool.add_vertex(Vector3((t * RAMP - 0.5) if bend == 2 else 0.5 - (1.0 - t) * RAMP, lerpf(TOP, LOW, t if bend == 2 else 1.0 - t), side * 0.375))
		else:
			var a := t * PI / 2.0
			var r := 0.5 - side * 0.375 * bend
			tool.add_vertex(Vector3(-0.5 + sin(a) * r, 0, (0.5 - cos(a) * r) * bend))
	for i in steps:
		for corner: Array in [[0, -1.0], [1, -1.0], [1, 1.0], [0, -1.0], [1, 1.0], [0, 1.0]]:
			point.call(i + int(corner[0]), corner[1])
	tool.set_material(_rubber)
	var look := tool.commit()
	return look


# --- machines ---

func _on_built(thing: FactoryThing) -> void:
	_dirty = true
	if thing.role in ["belt", "fork", "bridge", "arm", "tunnel", "tunnel_out"]:
		return
	var node := FactoryKit.model(thing.kind)
	node.position = spot(thing)
	add_child(node)
	_nodes[thing] = node
	var parts: Array = []
	for part: Node3D in node.find_children("*", "Node3D", true, false):
		var how := str(part.name).get_slice("_", 0)
		if how in ["SpinX", "SpinY", "SpinZ", "RockX", "RockZ", "PumpY", "Lamp", "Lid"]:
			parts.append([how, part, part.transform])
	_moving[thing] = parts
	node.scale = Vector3(1.15, 0.5, 1.15)
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func _on_gone(thing: FactoryThing) -> void:
	_dirty = true
	if _nodes.has(thing):
		_nodes[thing].queue_free()
		_nodes.erase(thing)
		_moving.erase(thing)


## After the hall has grown everything stands somewhere else.
func rebuild() -> void:
	for node: Node3D in _nodes.values():
		node.queue_free()
	_nodes.clear()
	_moving.clear()
	show_hall()
	for thing in works.things:
		_on_built(thing)


func node_of(thing: FactoryThing) -> Node3D:
	return _nodes.get(thing)


func _on_made(thing: FactoryThing) -> void:
	var node := node_of(thing)
	if node:
		node.scale = Vector3(1.06, 0.92, 1.06)
		node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _turn_machines(delta: float) -> void:
	for thing in _moving:
		var node := _nodes[thing]
		node.position = node.position.lerp(spot(thing), 1.0 - exp(-14.0 * delta))
		var works_now := thing.working()
		for part: Array in _moving[thing]:
			var piece: Node3D = part[1]
			var rest: Transform3D = part[2]
			if part[0] == "Lid":
				piece.transform = rest * Transform3D(Basis(Vector3.RIGHT, -0.9 * float(thing.count() > 0)), Vector3.ZERO)
				continue
			if not works_now:
				continue
			match part[0]:
				"SpinX":
					piece.rotate_object_local(Vector3.RIGHT, delta * 5.0)
				"SpinY":
					piece.rotate_object_local(Vector3.UP, delta * 5.0)
				"SpinZ":
					piece.rotate_object_local(Vector3.BACK, delta * 5.0)
				"RockX":
					piece.transform = rest * Transform3D(Basis(Vector3.RIGHT, 0.09 * sin(clock * 5.0)), Vector3.ZERO)
				"RockZ":
					piece.transform = rest * Transform3D(Basis(Vector3.BACK, float(ROCKS.get(thing.kind, 0.09)) * sin(clock * 5.0 + piece.get_index())), Vector3.ZERO)
				"PumpY":
					piece.position.y = rest.origin.y + 0.15 * maxf(0.0, sin(clock * 6.0))
				"Lamp":
					piece.scale = rest.basis.get_scale() * (1.0 + 0.16 * sin(clock * 9.0 + piece.get_index()))


# --- everything that moves every frame ---

func frame(delta: float) -> void:
	clock += delta
	_rubber.set_shader_parameter("clock", fmod(clock * FactoryWorks.SPEED, 100.0))
	if _dirty:
		_dirty = false
		_belts()
	_turn_machines(delta)
	for i in _hands.size():
		_hands[i].rotation.z = -clock * (0.02 if _hands[i].name.ends_with("short") else 0.25)
	if _forks.size() > 0:
		var spin: Array[Transform3D] = []
		for thing in _forks:
			spin.append(Transform3D(Basis(Vector3.UP, clock * 1.8 if not thing.load.is_empty() else 0.4), spot(thing) + Vector3(0, 0.525, 0)))
		_fill("fork", FactoryKit.mesh("splitter", "SpinY_fork"), spin)
	elif _crowds.has("fork"):
		_crowds["fork"].multimesh.visible_instance_count = 0
	var lists: Dictionary[String, Array] = {}
	_reach(lists)
	for thing in works.things:
		if thing.load.is_empty():
			continue
		var at := spot(thing)
		at.y = TOP
		if thing.role == "tunnel":
			_under_floor(lists, thing, at)
			continue
		var bend := works.shape(thing) if thing.role == "belt" else 0
		for piece in thing.load:
			_lay(lists, piece[0], _on_belt(thing, piece, bend, at))
	for what: String in _crowds:
		if what.begins_with("+") and not lists.has(what.trim_prefix("+")):
			_crowds[what].multimesh.visible_instance_count = 0
	for what: String in lists:
		var all: Array[Transform3D] = []
		all.assign(lists[what])
		_fill("+" + what, FactoryKit.mesh(good_file(what)), all)


## Things in a tunnel are seen only on the slopes at its ends.
func _under_floor(lists: Dictionary[String, Array], thing: FactoryThing, at: Vector3) -> void:
	var out := works.partner(thing)
	var way := Vector3(FactoryBook.WAYS[thing.way].x, 0, FactoryBook.WAYS[thing.way].y)
	var far := Vector2(out.at - thing.at).length() if out else 0.0
	for piece in thing.load:
		var part: float = piece[1]
		var end := maxf(part - far, 0.0) if out else 0.0
		if part < RAMP:
			_lay(lists, piece[0], Transform3D(Basis.IDENTITY, at + way * (part - 0.5) + Vector3(0, (LOW - TOP) * part / RAMP, 0)))
		elif end > 1.0 - RAMP:
			_lay(lists, piece[0], Transform3D(Basis.IDENTITY, at + way * (part - 0.5) + Vector3(0, (LOW - TOP) * (1.0 - end) / RAMP, 0)))


static func good_file(what: String) -> String:
	return ("mini_" if FactoryBook.INVENTIONS.has(what) else "good_") + what


func _lay(lists: Dictionary[String, Array], what: String, at: Transform3D) -> void:
	if not lists.has(what):
		lists[what] = []
	lists[what].append(at)


## Where a thing lies on a belt, a fork or a bridge. Things always show the same side: they are made to be seen from the front.
func _on_belt(thing: FactoryThing, piece: Array, bend: int, at: Vector3) -> Transform3D:
	var part: float = piece[1]
	var came: int = piece[2]
	var goes: int = piece[3]
	if thing.role == "belt" and bend != 0 and came == posmod(thing.way - bend, 4):
		var a := part * PI / 2.0
		return Transform3D(Basis.IDENTITY, at + turned(came) * Vector3(-0.5 + sin(a) * 0.5, 0, (0.5 - cos(a) * 0.5) * bend))
	var way := FactoryBook.WAYS[came if part < 0.5 or goes < 0 else goes]
	return Transform3D(Basis.IDENTITY, at + Vector3(way.x, 0, way.y) * (part - 0.5))


func _high(thing: FactoryThing) -> float:
	return 1.20 if thing and thing.makes() else 0.90 if thing and thing.role == "chest" else TOP + 0.40


func _reach(lists: Dictionary[String, Array]) -> void:
	var counts: Dictionary[String, int] = {"arm": 0, "arm_long": 0}
	for i in _arms.size():
		var arm := _arms[i]
		var k := counts[arm.kind]
		counts[arm.kind] = k + 1
		var held := arm.holds != ""
		var same := is_equal_approx(_arm_was[i * 2], arm.swing) and is_equal_approx(_arm_was[i * 2 + 1], float(held))
		if same and not held:
			continue
		_arm_was[i * 2] = arm.swing
		_arm_was[i * 2 + 1] = float(held)
		var t := smoothstep(0.0, 1.0, arm.swing)
		var long := LONG[arm.kind]
		var from := works.source(arm)
		var to := works.target(arm)
		var far := lerpf(arm.reach - (0.22 if from and from.size > 1 else 0.0), arm.reach - (0.22 if to and to.size > 1 else 0.0), t)
		far = lerpf(far, 0.62 * arm.reach, 0.8 * sin(t * PI))
		var high := lerpf(_high(from), _high(to), t) + 0.34 * sin(t * PI) + (0.10 if not held else 0.0)
		var at := Transform3D(turned(arm.way) * Basis(Vector3.UP, PI * (1.0 - t)), spot(arm))
		# two links of the same length: the elbow is over the line between the shoulder and the wrist
		var wrist := Vector2(far, high - SHOULDER)
		var half := minf(wrist.length() * 0.5, long * 0.995)
		var up := acos(half / long)
		var way := wrist.angle()
		var base := way + up
		var fore := way - up
		var elbow := Vector3(cos(base) * long, SHOULDER + sin(base) * long, 0)
		var tip := elbow + Vector3(cos(fore) * long, sin(fore) * long, 0)
		var places: Array[Transform3D] = [Transform3D(Basis.IDENTITY, spot(arm)), at.translated_local(Vector3(0, 0.30, 0)),
			at * Transform3D(Basis(Vector3.BACK, base - PI / 2.0), Vector3(0, SHOULDER, 0)), at * Transform3D(Basis(Vector3.BACK, fore - PI / 2.0), elbow),
			at.translated_local(tip), at.translated_local(tip)]
		places[5 if not held else 4].basis = places[4].basis.scaled(Vector3.ONE * 0.001)
		for n in ARMS.size():
			_crowds[arm.kind + ARMS[n]].multimesh.set_instance_transform(k, places[n])
		if held:
			_lay(lists, arm.holds, Transform3D(Basis.IDENTITY, at * (tip + Vector3(0, -0.42, 0))))


# --- marks on the floor ---

func _make_tiles() -> void:
	_tiles = MultiMeshInstance3D.new()
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	var plane := PlaneMesh.new()
	plane.size = Vector2(1.0, 1.0)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.vertex_color_use_as_albedo = true
	plane.material = look
	many.mesh = plane
	many.instance_count = 420
	many.visible_instance_count = 0
	_tiles.multimesh = many
	_tiles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_tiles.custom_aabb = AABB(Vector3(-2, -1, -2), Vector3(32, 6, 22))
	add_child(_tiles)


## Coloured tiles: {cell: colour}. Empty = none.
func mark(cells: Dictionary[Vector2i, Color]) -> void:
	var i := 0
	for cell in cells:
		if i >= 420:
			break
		_tiles.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(cell.x + 0.5, 0.14, cell.y + 0.5)))
		_tiles.multimesh.set_instance_color(i, cells[cell])
		i += 1
	_tiles.multimesh.visible_instance_count = i
