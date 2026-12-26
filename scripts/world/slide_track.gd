class_name SlideTrack
extends Node3D
## The belly slide: an endless winding bed of ice between snowy banks, different every time. It grows in front of the penguin and
## disappears behind it (follow). A place on it is s (metres down the track), u (metres to the right of the middle) and h (height
## above the ice). The track runs towards -Z.

const HALF := 2.6
## The hill at the start.
const START := 48.0
## An ice gate stands every so many metres; behind each it gets harder.
const LEVEL := 324.0
## How far ahead the track is ready (the fog hides the rest), and how much stays behind.
const AHEAD := 190.0
const BEHIND := 16.0
const SCENE := 48.0
const SECTION := 27.0
## The snow ramp, the same as in tools/blender/slide.py.
const RAMP_LONG := 4.5
const RAMP_HIGH := 1.1
const RAMP_HALF := 1.3
## Speed upwards at the end of a ramp.
const LAUNCH := 4.2
const GRAVITY := 9.0
const PIECE := 24.0
## What waits on the way, by level; the last list serves all the further levels.
const KINDS: Array[Array] = [
	["coins", "wave", "ramp", "boost", "snowman", "snowman"],
	["wave", "ramp", "boost", "snowman", "gate", "slalom"],
	["ramp", "boost", "gate", "slalom", "skater", "wall"],
	["ramp", "boost", "slalom", "skater", "wall", "skaters", "gate"],
]

## Powers that may wait on the way (Catalog.POWERS), set before build().
var powers: Array[String] = []
## Things to meet, ordered by s: {kind, s, u, h, worth, node}. Kinds: coin, snowman, ramp, boost, heart, magnet, turbo, hole.
## A snowman with "skate" glides from side to side.
var items: Array[Dictionary] = []
## Where the audience stands: {s, u}, ordered by s.
var seats: Array[Dictionary] = []
var _random := RandomNumberGenerator.new()
var _phase := Vector3.ZERO
var _ramps: Array[Dictionary] = []
var _models: Dictionary[String, Mesh] = {}
var _look: ShaderMaterial
var _spot: PlaneMesh
var _bag: Array = []
var _next_powers: Array[String] = []
## Metres between two ice holes at least, and where the next one may be.
const HOLES := 480.0
var _dry_to := 0.0
## Stretches left until the next power.
var _wait := 1
var _bubble: SphereMesh
## How far each thing is ready.
var _planned := START
var _planted := -20.0
var _laid := -14.0
var _fence_at := 16.0
var _fence_side := 1.0
## Pieces of land being counted on other threads: {task, from, box}.
var _coming: Array[Dictionary] = []
## Everything built, to throw away behind the penguin: {to, node}.
var _built: Array[Dictionary] = []


## Level at a place, from 0.
static func level(s: float) -> int:
	return maxi(0, int((s - START) / LEVEL))


## The place of the gate that opens a level (1, 2, ...).
static func gate(number: int) -> float:
	return START + number * LEVEL


## Usual speed at a place: faster and faster, up to a limit a child can still steer at.
static func speed_at(s: float) -> float:
	return minf(10.0 + maxf(0.0, s - 40.0) * 0.006, 21.0)


func build(track_seed: int) -> void:
	_random.seed = track_seed
	_phase = Vector3(_random.randf(), _random.randf(), _random.randf()) * TAU
	_look = ShaderMaterial.new()
	_look.shader = load("res://assets/shaders/slide.gdshader")
	_spot = _shadow_mesh(0.34)
	var props: Node3D = (load("res://assets/models/slide.glb") as PackedScene).instantiate()
	for mesh: MeshInstance3D in props.find_children("*", "MeshInstance3D"):
		_models[mesh.name] = mesh.mesh
	props.free()
	((_models["Boost"] as Mesh).surface_get_material(2) as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in (_models["Coin"] as Mesh).get_surface_count():  # gold shines in the shade too
		var gold := _models["Coin"].surface_get_material(i) as StandardMaterial3D
		gold.emission_enabled = true
		gold.emission = gold.albedo_color * 0.42
	# coins from the first moment, so that it is clear what to do
	for i in 5:
		_add("coin", 20.0 + i * 3.0, 0.0)
	follow(0.0)


## The land is counted on other threads: they have to finish first.
func _exit_tree() -> void:
	for piece in _coming:
		WorkerThreadPool.wait_for_task_completion(piece.task)
	_coming.clear()


## Makes the track ahead of the penguin and throws away what it has passed.
func follow(s: float) -> void:
	while _planned < s + AHEAD:
		_section_plan(_planned)
		_planned += SECTION
	while _planted < s + AHEAD:
		_scenery(_planted, _planted + SCENE)
		_planted += SCENE
	while _laid < s + AHEAD:
		var box: Array = []
		_coming.append({"task": WorkerThreadPool.add_task(_land.bind(_laid, box)), "from": _laid, "box": box})
		_laid += PIECE
	while not _coming.is_empty():
		var piece := _coming[0]
		# near pieces are needed now, the far ones may take their time
		if not WorkerThreadPool.is_task_completed(piece.task) and float(piece.from) > s + 110.0:
			break
		WorkerThreadPool.wait_for_task_completion(piece.task)
		_lay(piece.from, piece.box[0])
		_coming.pop_front()
	while not items.is_empty() and float(items[0].s) < s - BEHIND:
		var old: Dictionary = items.pop_front()
		if is_instance_valid(old.node):
			(old.node as Node).queue_free()
	while not _built.is_empty() and float(_built[0].to) < s - BEHIND:
		(_built.pop_front().node as Node).queue_free()
	while seats.size() > 1 and float(seats[0].s) < s - BEHIND:
		seats.pop_front()
	while not _ramps.is_empty() and float(_ramps[0].s) < s - BEHIND:
		_ramps.pop_front()


## Takes everything off the ice, so that the penguin can stop there.
func clear(from: float, to: float) -> void:
	for item in items:
		if item.s > from and item.s < to:
			item["met"] = true
			if is_instance_valid(item.node):
				(item.node as Node3D).hide()
	_ramps = _ramps.filter(func(ramp: Dictionary) -> bool: return ramp.s + RAMP_LONG < from or ramp.s > to)


func model(thing: String) -> Mesh:
	return _models[thing]


# --- the shape ---

func _bend(s: float) -> float:
	var calm := smoothstep(8.0, 45.0, s)
	return (6.5 * sin(s / 24.0 + _phase.x) + 2.0 * sin(s / 10.5 + _phase.y)) * calm


func heading(s: float) -> float:
	return atan((_bend(s + 0.5) - _bend(s - 0.5)))


func _rise(s: float) -> float:
	var calm := smoothstep(35.0, 60.0, s)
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

func _add(kind: String, s: float, u: float, h := 0.0, worth := 1, skate := 0.0) -> void:
	var item := {"kind": kind, "s": s, "u": u, "h": h, "worth": worth}
	if skate > 0.0:
		item["skate"] = skate
		item["phase"] = _random.randf() * TAU
	# always in order
	var at := items.size()
	while at > 0 and float(items[at - 1].s) > s:
		at -= 1
	items.insert(at, item)
	_put(item)


## One stretch of the way, SECTION metres long.
func _section_plan(s: float) -> void:
	var hard := level(s)
	# no traps in the gates, but coins, and a heart just behind
	var next := gate(level(s + SECTION - 1.0))
	if next >= s and next > START:
		for k in 4:
			_add("coin", next - 3.0 + k * 2.4, 0.0)
		_add("heart", next + 9.0, 1.3 if _random.randf() < 0.5 else -1.3)
		return
	_wait -= 1
	if _wait < 0 and not powers.is_empty():
		_wait = _random.randi_range(3, 4)
		if _power(s):
			return
	if _bag.is_empty():
		_bag = (KINDS[mini(hard, KINDS.size() - 1)] as Array).duplicate()
		for k in range(_bag.size() - 1, 0, -1):
			var other := _random.randi_range(0, k)
			var kept: String = _bag[k]
			_bag[k] = _bag[other]
			_bag[other] = kept
	var side := -1.0 if _random.randf() < 0.5 else 1.0
	match _bag.pop_back():
		"coins":
			for k in 6:
				_add("coin", s + 3.0 + k * 2.4, side * (1.7 - k * 0.45))
		"wave":
			for k in 8:
				_add("coin", s + 2.0 + k * 2.4, side * 1.7 * sin(k * 0.8))
		"ramp":
			_ramp(s, side * 1.1, _random.randf() < 0.4)
		"boost":
			_add("boost", s + 4.0, side * 1.2)
			for k in 5:
				_add("coin", s + 7.5 + k * 2.6, side * 1.2)
			if hard > 0:  # in turbo a snowman is only a joke
				_add("snowman", s + 21.5, side * 1.2)
		"snowman":  # near the middle: staying there all the time is no way to win
			_add("snowman", s + 10.0, side * 0.6)
			for k in 5:
				_add("coin", s + 5.5 + k * 2.2, -side * 1.35)
		"gate":
			_add("snowman", s + 9.0, -1.8)
			_add("snowman", s + 9.0, 1.8)
			for k in 5:
				_add("coin", s + 4.6 + k * 2.2, 0.0)
		"slalom":
			for k in 2:
				var way := side if k == 0 else -side
				_add("snowman", s + 5.0 + k * 12.5, way * 0.7)
				for i in 2:
					_add("coin", s + 4.0 + k * 12.5 + i * 2.2, -way * 1.3)
		"wall":  # half of the track is closed
			_add("snowman", s + 11.0, side * 0.55)
			_add("snowman", s + 11.0, side * 1.95)
			for k in 4:
				_add("coin", s + 7.5 + k * 2.2, -side * 1.55)
		"skater":
			_add("snowman", s + 12.0, 0.0, 0.0, 1, 1.5)
			for k in 4:
				_add("coin", s + 16.0 + k * 2.2, side * 1.2)
		"skaters":
			_add("snowman", s + 6.0, 0.0, 0.0, 1, 1.4)
			_add("snowman", s + 20.0, 0.0, 0.0, 1, 1.7)
			for k in 3:
				_add("coin", s + 10.5 + k * 2.2, side * 0.8)


## No holes before this place: the penguin has just come out of the water.
func no_holes(to: float) -> void:
	_dry_to = maxf(_dry_to, to)
	for item in items.duplicate():
		if item.kind == "hole" and float(item.s) < to:
			items.erase(item)
			(item.node as Node).queue_free()


## A row of coins shows the way to a power. Each comes once before any comes again, only the hole has to wait for its time.
## False = nothing can be here yet.
func _power(s: float) -> bool:
	if _next_powers.is_empty():
		_next_powers = powers.duplicate()
	var able := _next_powers.filter(func(power: String) -> bool: return power != "hole" or s >= _dry_to)
	if able.is_empty():  # only the hole is left
		_next_powers.append_array(powers.filter(func(power: String) -> bool: return power != "hole"))
		able = _next_powers.filter(func(power: String) -> bool: return power != "hole")
	if able.is_empty():
		return false
	var what: String = able[_random.randi_range(0, able.size() - 1)]
	_next_powers.erase(what)
	if what == "hole":
		_dry_to = s + HOLES
	var side := -1.0 if _random.randf() < 0.5 else 1.0
	for k in 4:
		_add("coin", s + 2.0 + k * 2.4, side * (0.2 + k * 0.25))
	_add(what, s + 12.5, side * 1.1)
	if what != "hole":
		for k in 4:
			_add("coin", s + 16.5 + k * 2.4, side * (0.8 - k * 0.6))
	return true


## A ramp with two coins on it and an arc of coins in the air; sometimes a great one on the top.
func _ramp(s: float, u: float, great: bool) -> void:
	_ramps.append({"s": s, "u": u})
	_add("ramp", s, u)
	for k in 2:
		_add("coin", s + 1.6 + k * 1.8, u, RAMP_HIGH * pow((1.6 + k * 1.8) / RAMP_LONG, 1.5))
	for k in 5:
		var t := 0.16 + k * 0.18
		var top := great and k == 2
		_add("coin", s + RAMP_LONG + speed_at(s) * t, u, RAMP_HIGH + LAUNCH * t - GRAVITY / 2.0 * t * t, 5 if top else 1)


## Where a skating snowman is now.
func skate(item: Dictionary, time: float) -> void:
	item.u = float(item.skate) * sin(time * 1.5 + float(item.phase))
	(item.node as Node3D).position = place(item.s, item.u)
	(item.node as Node3D).rotation.z = -0.16 * cos(time * 1.5 + float(item.phase))


func _put(item: Dictionary) -> void:
	var floats: bool = item.kind in ["coin", "heart", "magnet", "turbo"]
	var node := MeshInstance3D.new()
	node.mesh = _models[(item.kind as String).capitalize()]
	node.position = place(item.s, item.u, float(item.h) + (0.55 if floats else 0.0))
	node.rotation = Vector3(atan(slope(item.s)) if item.kind in ["ramp", "boost", "hole"] else 0.0, -heading(item.s), 0)
	if item.kind in ["boost", "hole"]:
		node.rotation.z = 0.09 * float(item.u)
	node.visibility_range_end = 75.0
	add_child(node)
	item["node"] = node
	if floats:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var power: bool = item.kind in ["magnet", "turbo"]
		node.scale = Vector3.ONE * (1.5 if power else 2.1 if int(item.worth) > 1 else 1.3)
		if power:
			node.position.y += 0.35
			var bubble := MeshInstance3D.new()
			bubble.mesh = _shine()
			node.add_child(bubble)
		var spot := MeshInstance3D.new()
		spot.mesh = _spot
		spot.position = Vector3(0, (-0.51 - float(item.h) + ramp_height(item.s, item.u)) / node.scale.y, 0)
		spot.visibility_range_end = 45.0
		node.add_child(spot)


## The soap bubble round a power.
func _shine() -> SphereMesh:
	if _bubble == null:
		_bubble = SphereMesh.new()
		_bubble.radius = 0.60
		_bubble.height = 1.20
		_bubble.radial_segments = 24
		_bubble.rings = 12
		var look := StandardMaterial3D.new()
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		look.albedo_color = Color(0.75, 0.95, 1.0, 0.22)
		look.roughness = 0.05
		look.rim_enabled = true
		look.rim = 1.0
		look.rim_tint = 0.2
		_bubble.material = look
	return _bubble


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


## Counts one piece of land (on another thread) and puts its arrays into the box.
func _land(from: float, box: Array) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := int(PIECE)
	var width := 0
	# one row more at both ends, only for the normals: no seams between the pieces
	for j in range(-1, rows + 2):
		var s := maxf(from + j, -14.0)
		var drop := 7.0 * (1.0 - smoothstep(-14.0, -11.0, s))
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
	box.append(arrays)


func _lay(from: float, arrays: Array) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, _look)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	_keep(node, from + PIECE)


func _keep(node: Node3D, to: float) -> void:
	add_child(node)
	var at := _built.size()
	while at > 0 and float(_built[at - 1].to) > to:
		at -= 1
	_built.insert(at, {"to": to, "node": node})


# --- trees, fences, icebergs, audience ---

func _scenery(from: float, to: float) -> void:
	var many: Dictionary[String, Array] = {"Pine": [], "Post": [], "Rope": [], "Iceberg": [], "Arch": []}
	# the audience with a fence in front of it, now on the left, now on the right
	while _fence_at < to:
		_fence(many, _fence_at, _fence_side)
		for i in _random.randi_range(2, 3):
			seats.append({"s": _fence_at + 2.0 + i * 1.9 + _random.randf_range(0, 0.5), "u": _fence_side * _random.randf_range(4.5, 5.6)})
		_fence_side = -_fence_side
		_fence_at += _random.randf_range(17.0, 23.0)
	var s := maxf(from, -8.0)
	while s < to:
		for way: float in [-1.0, 1.0]:
			var u := way * _random.randf_range(7.0, _shore(s, way) - 2.0)
			var size := _random.randf_range(0.75, 1.45)
			var at := place(s, u)
			at.y = _snow_level(s, u) - 0.15
			many["Pine"].append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * size), at))
		s += _random.randf_range(4.5, 9.0)
	s = from
	while s < to:
		for way: float in [-1.0, 1.0]:
			var at := Vector3(way * _random.randf_range(27.0, 65.0), -1.1, -s)
			many["Iceberg"].append(Transform3D(Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * _random.randf_range(0.5, 2.2)), at))
		s += _random.randf_range(16.0, 30.0)
	var arch := gate(level(to - 0.01))
	if arch >= from and arch > START:
		many["Arch"].append(Transform3D(Basis(Vector3.UP, -heading(arch)) * Basis.from_scale(Vector3(1.22, 1.30, 1.22)), place(arch, 0.0, -0.1)))
	for thing in many:
		_plant(thing, many[thing], to + (30.0 if thing == "Iceberg" else 8.0))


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


## Many copies of one thing, drawn at once.
func _plant(thing: String, all: Array, to: float) -> void:
	if all.is_empty():
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _models[thing]
	many.instance_count = all.size()
	for i in all.size():
		many.set_instance_transform(i, all[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	_keep(node, to)
