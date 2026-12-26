class_name SlideTrack
extends Node3D
## The belly slide: a winding bed of ice between snowy banks, different every time. A place on it is s (metres down the track),
## u (metres to the right of the middle) and h (height above the ice). The track runs towards -Z.

const HALF := 2.6
## The hill at the start and the flat field behind the finish.
const START := 48.0
const AFTER := 36.0
const SECTION := 27.0
## The snow ramp, the same as in tools/blender/slide.py.
const RAMP_LONG := 4.5
const RAMP_HIGH := 1.1
const RAMP_HALF := 1.3
## Speed the arcs of coins are made for.
const SPEED := 11.5
const GRAVITY := 9.0
const PIECE := 24.0
const KINDS: Array[String] = ["coins", "wave", "ramp", "boost", "snowman", "gate"]

## Things to meet, ordered by s: {kind, s, u, h, worth, node}. Kinds: coin, snowman, ramp, boost.
var items: Array[Dictionary] = []
## Where the audience stands: {s, u}, ordered by s.
var seats: Array[Dictionary] = []
var finish := 0.0
## Worth of all the coins.
var treasure := 0
var _random := RandomNumberGenerator.new()
var _phase := Vector3.ZERO
var _ramps: Array[Dictionary] = []
var _models: Dictionary[String, Mesh] = {}


func build(track_seed: int, sections := 10) -> void:
	_random.seed = track_seed
	_phase = Vector3(_random.randf(), _random.randf(), _random.randf()) * TAU
	finish = START + sections * SECTION + 14.0
	var props: Node3D = (load("res://assets/models/slide.glb") as PackedScene).instantiate()
	for mesh: MeshInstance3D in props.find_children("*", "MeshInstance3D"):
		_models[mesh.name] = mesh.mesh
	props.free()
	((_models["Boost"] as Mesh).surface_get_material(2) as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in (_models["Coin"] as Mesh).get_surface_count():  # gold shines in the shade too
		var gold := _models["Coin"].surface_get_material(i) as StandardMaterial3D
		gold.emission_enabled = true
		gold.emission = gold.albedo_color * 0.42
	_plan(sections)
	_land()
	_scenery()
	_put_items()


func model(thing: String) -> Mesh:
	return _models[thing]


# --- the shape ---

func _bend(s: float) -> float:
	var calm := smoothstep(8.0, 45.0, s) * (1.0 - smoothstep(finish - 30.0, finish + 5.0, s))
	return (6.5 * sin(s / 24.0 + _phase.x) + 2.0 * sin(s / 10.5 + _phase.y)) * calm


func heading(s: float) -> float:
	return atan((_bend(s + 0.5) - _bend(s - 0.5)))


func _rise(s: float) -> float:
	var calm := smoothstep(35.0, 60.0, s) * (1.0 - smoothstep(finish - 25.0, finish, s))
	return 6.0 * (1.0 - smoothstep(4.0, START, s)) + 0.45 * (1.0 + sin(s / 8.5 + _phase.z)) * calm


## The place in the world; h is counted from the ice (or from the ramp when with_ramps).
func place(s: float, u: float, h := 0.0) -> Vector3:
	var a := heading(s)
	return Vector3(_bend(s) + u * cos(a), _rise(s) + 0.045 * minf(u * u, HALF * HALF) + h, -s + u * sin(a))


## Height of the snow ramps above the ice.
func ramp_height(s: float, u: float) -> float:
	for ramp in _ramps:
		var t: float = (s - float(ramp.s)) / RAMP_LONG
		if t >= 0.0 and t <= 1.0:
			var side := absf(u - float(ramp.u))
			return RAMP_HIGH * pow(t, 1.5) * (1.0 - smoothstep(RAMP_HALF, RAMP_HALF + 0.35, side))
	return 0.0


## How steep the ice is: metres up for every metre down the track.
func slope(s: float) -> float:
	return _rise(s + 0.5) - _rise(s - 0.5)


# --- what is on the way ---

func _add(kind: String, s: float, u: float, h := 0.0, worth := 1) -> void:
	items.append({"kind": kind, "s": s, "u": u, "h": h, "worth": worth})


func _plan(sections: int) -> void:
	# coins from the first moment, so that it is clear what to do
	for i in 5:
		_add("coin", 20.0 + i * 3.0, 0.0)
	var bag: Array[String] = []
	for i in sections:
		if bag.is_empty():
			bag = KINDS.duplicate()
			for k in range(bag.size() - 1, 0, -1):
				var other := _random.randi_range(0, k)
				var kept := bag[k]
				bag[k] = bag[other]
				bag[other] = kept
		var s := START + i * SECTION
		var side := -1.0 if _random.randf() < 0.5 else 1.0
		match bag.pop_back():
			"coins":
				for k in 6:
					_add("coin", s + 3.0 + k * 2.4, side * (1.7 - k * 0.45))
			"wave":
				for k in 8:
					_add("coin", s + 2.0 + k * 2.4, side * 1.7 * sin(k * 0.8))
			"ramp":
				_ramp(s, side * 1.1, i % 3 == 2)
			"boost":
				_add("boost", s + 4.0, side * 1.3)
				for k in 7:
					_add("coin", s + 7.5 + k * 2.6, side * 1.3 * (1.0 - k / 4.0 if k < 5 else -0.25))
			"snowman":
				_add("snowman", s + 10.0, side * 1.2)
				for k in 5:
					_add("coin", s + 5.5 + k * 2.2, -side * 1.35)
			"gate":
				_add("snowman", s + 9.0, -1.75)
				_add("snowman", s + 9.0, 1.75)
				for k in 5:
					_add("coin", s + 4.6 + k * 2.2, 0.0)
	_ramp(finish - 25.0, 0.0, true)
	items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.s < b.s)
	for item in items:
		treasure += int(item.worth) if item.kind == "coin" else 0


## A ramp with two coins on it and an arc of coins in the air; sometimes a great one on the top.
func _ramp(s: float, u: float, great: bool) -> void:
	_add("ramp", s, u)
	_ramps.append({"s": s, "u": u})
	for k in 2:
		_add("coin", s + 1.6 + k * 1.8, u, RAMP_HIGH * pow((1.6 + k * 1.8) / RAMP_LONG, 1.5))
	var up := SPEED * launch()
	for k in 5:
		var t := 0.16 + k * 0.18
		var top := great and k == 2
		_add("coin", s + RAMP_LONG + SPEED * t, u, RAMP_HIGH + up * t - GRAVITY / 2.0 * t * t, 5 if top else 1)


## How steep the end of the ramp is.
static func launch() -> float:
	return RAMP_HIGH * 1.5 / RAMP_LONG


func _put_items() -> void:
	var shadow := _shadow_mesh(0.34)
	for item in items:
		var node := MeshInstance3D.new()
		node.mesh = _models[{"coin": "Coin", "snowman": "Snowman", "ramp": "Ramp", "boost": "Boost"}[item.kind]]
		node.position = place(item.s, item.u, float(item.h) + (0.55 if item.kind == "coin" else 0.0))
		node.rotation = Vector3(atan(slope(item.s)) if item.kind in ["ramp", "boost"] else 0.0, -heading(item.s), 0)
		if item.kind == "boost":
			node.rotation.z = 0.09 * float(item.u)
		node.visibility_range_end = 75.0
		add_child(node)
		item["node"] = node
		if item.kind == "coin":
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.scale = Vector3.ONE * (2.1 if int(item.worth) > 1 else 1.3)
			var spot := MeshInstance3D.new()
			spot.mesh = shadow
			spot.position = Vector3(0, (-0.51 - float(item.h) + ramp_height(item.s, item.u)) / node.scale.y, 0)
			spot.visibility_range_end = 45.0
			node.add_child(spot)


## A soft round spot under things in the air.
static func _shadow_mesh(radius: float) -> PlaneMesh:
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(0.10, 0.25, 0.45, 0.42), Color(0.10, 0.25, 0.45, 0.0)])
	var round_ := GradientTexture2D.new()
	round_.gradient = fade
	round_.fill = GradientTexture2D.FILL_RADIAL
	round_.fill_from = Vector2(0.5, 0.5)
	round_.fill_to = Vector2(1.0, 0.5)
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_texture = round_
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(radius, radius) * 2.0
	mesh.material = look
	return mesh


# --- the land ---

## Width of the land on one side: the coast winds too.
func _shore(s: float, side: float) -> float:
	return 13.5 + 2.2 * sin(s / 13.0 + side * 2.0 + _phase.y) + 1.2 * sin(s / 5.3 + side)


## The cross-section: [u, height above the middle of the ice, colour, is it ice].
func _section(s: float) -> Array[Array]:
	var snow := Color("#f6faff")
	var bed := Color("#b9e4f5")
	var wall := Color("#7cc3e4")
	var row: Array[Array] = []
	var half: Array[Array] = []
	for side: float in [-1.0, 1.0]:
		var edge := 0.10 * sin(s * 0.9 + side) + 0.06 * sin(s * 2.1 + side * 3.0)
		var bank := 0.92 + 0.10 * sin(s * 0.5 + side * 2.0)
		var shore := _shore(s, side)
		var hill := 0.45 * sin(s * 0.11 + side * 1.7 + _phase.z)
		half = [
			[HALF, 0.30, bed, 1.0], [HALF, 0.30, wall, 0.6], [HALF + 0.12, bank - 0.22, wall, 0.6],
			[HALF + 0.04 + edge, bank - 0.14, snow, 0.0], [HALF + 0.28 + edge, bank, snow, 0.0], [HALF + 0.9, bank + 0.06, snow, 0.0],
			[5.0, bank + 0.05, snow, 0.0], [8.0, bank + 0.25 + hill, snow, 0.0], [shore - 2.0, 0.75 + hill * 0.6, snow, 0.0],
			[shore, 0.25, snow, 0.0], [shore + 0.25, 0.0, wall, 0.3], [shore + 0.6, -3.0, wall, 0.3]]
		if side < 0:
			half.reverse()
			for column in half:
				row.append([-float(column[0]), column[1], column[2], column[3]])
			for i in range(-3, 4):
				row.append([i * 0.75, 0.045 * pow(i * 0.75, 2.0), bed, 1.0])
		else:
			row.append_array(half)
	return row


func _land() -> void:
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/slide.gdshader")
	var from := -14.0
	var to := finish + AFTER
	while from < to:
		var end := minf(from + PIECE, to)
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rows := int(ceilf(end - from))
		var width := 0
		# one row more at both ends, only for the normals: no seams between the pieces
		for j in range(-1, rows + 2):
			var s := clampf(lerpf(from, end, float(j) / rows), -14.0, to)
			var drop := 7.0 * maxf(smoothstep(to - 3.0, to, s), 1.0 - smoothstep(-14.0, -11.0, s))
			var row := _section(s)
			width = row.size()
			var a := heading(s)
			var middle := Vector3(_bend(s), _rise(s) - drop, -s)
			for column in row:
				var u: float = column[0]
				var color: Color = column[2]
				tool.set_color(Color(color.r, color.g, color.b, float(column[3])))
				tool.set_uv(Vector2(u, s))
				# the land far from the track sinks to the level of the sea
				var high: float = float(column[1]) - (_rise(s) * smoothstep(9.0, 15.0, absf(u)) * 0.8)
				tool.add_vertex(middle + Vector3(u * cos(a), high, u * sin(a)))
		for j in rows + 2:
			for i in width - 1:
				var p := j * width + i
				for k: int in [p, p + width, p + 1, p + 1, p + width, p + width + 1]:
					tool.add_index(k)
		tool.generate_normals()
		var arrays := tool.commit_to_arrays()
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		arrays[Mesh.ARRAY_INDEX] = index.slice((width - 1) * 6, index.size() - (width - 1) * 6)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(0, look)
		var node := MeshInstance3D.new()
		node.mesh = mesh
		add_child(node)
		from = end


# --- trees, fences, icebergs, audience ---

func _scenery() -> void:
	var many: Dictionary[String, Array] = {"Pine": [], "Post": [], "Rope": [], "Iceberg": [], "Arch": []}
	# the audience with a fence in front of it, now on the left, now on the right
	var side := 1.0
	var s := 16.0
	while s < finish - 6.0:
		_fence(many, s, side)
		for i in _random.randi_range(2, 3):
			seats.append({"s": s + 2.0 + i * 1.9 + _random.randf_range(0, 0.5), "u": side * _random.randf_range(4.5, 5.6)})
		side = -side
		s += _random.randf_range(17.0, 23.0)
	for i in 3:  # everybody meets behind the finish
		for way: float in [-1.0, 1.0]:
			seats.append({"s": finish + 13.4 + i * 1.5, "u": way * (1.75 + i * 0.35)})
	seats.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.s < b.s)
	s = -8.0
	while s < finish + AFTER - 8.0:
		for way: float in [-1.0, 1.0]:
			var u := way * _random.randf_range(7.0, _shore(s, way) - 2.0)
			var size := _random.randf_range(0.75, 1.45)
			var at := place(s, u)
			at.y = _snow_level(s, u) - 0.15
			many["Pine"].append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * size), at))
		s += _random.randf_range(4.5, 9.0)
	s = -20.0
	while s < finish + 140.0:
		for way: float in [-1.0, 1.0]:
			var at := Vector3(way * _random.randf_range(27.0, 65.0), -1.1, -s)
			if s > finish + AFTER + 18.0:
				at.x = way * _random.randf_range(4.0, 45.0)
			many["Iceberg"].append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * _random.randf_range(0.5, 2.2)), at))
		s += _random.randf_range(16.0, 30.0)
	many["Arch"].append(Transform3D(Basis.from_scale(Vector3(1.22, 1.30, 1.22)), place(finish, 0.0, -0.1)))
	for thing in many:
		_plant(thing, many[thing])


## Height of the snow beside the track.
func _snow_level(s: float, u: float) -> float:
	var row := _section(s)
	for i in row.size() - 1:
		if u >= float(row[i][0]) and u <= float(row[i + 1][0]):
			var high := lerpf(row[i][1], row[i + 1][1], inverse_lerp(row[i][0], row[i + 1][0], u))
			return _rise(s) + high - _rise(s) * smoothstep(9.0, 15.0, absf(u)) * 0.8
	return 0.0


func _fence(many: Dictionary[String, Array], from: float, side: float) -> void:
	var before := Vector3.INF
	for i in 5:
		var s := from + i * 2.4
		var at := place(s, side * 3.75)
		at.y = _snow_level(s, side * 3.75)
		many["Post"].append(Transform3D(Basis(Vector3.UP, i * 1.3), at))
		if before != Vector3.INF:
			var way := at - before
			var turn := Basis.looking_at(way)
			many["Rope"].append(Transform3D(Basis(turn.x, turn.y, turn.z * way.length()), before))
		before = at


## Audience place in the world.
func seat(which: Dictionary) -> Vector3:
	var at := place(which.s, which.u)
	at.y = _snow_level(which.s, which.u) if absf(which.u) > HALF + 0.3 else at.y
	return at


## Many copies of one thing, drawn at once in pieces along the track.
func _plant(thing: String, all: Array) -> void:
	var pieces: Dictionary[int, Array] = {}
	for spot: Transform3D in all:
		pieces.get_or_add(int(-spot.origin.z / 45.0), []).append(spot)
	for piece in pieces:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = _models[thing]
		many.instance_count = pieces[piece].size()
		for i in many.instance_count:
			many.set_instance_transform(i, pieces[piece][i])
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		add_child(node)
