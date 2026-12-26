extends Buddy
## A snowy owl: sits on a post or on the igloo, turns its head right round, sleeps by day. Tapped: a silent round over the bay, and a feather
## comes floating down.

const PERCHES: Array[Vector3] = preload("res://scripts/world/pets/puffin.gd").PERCHES

var _wings: Array[Limb] = []
var _feet: Array[Limb] = []
var _tail: Limb
## The head has gone round so far.
var _round := 0.0
var _feather: MeshInstance3D
var _falling := -1.0
var _from := Vector3.ZERO
var _drop := false


func setup() -> void:
	radius = 0.32
	tall = 0.6
	gait = 0.35
	super()


func parts() -> void:
	super()
	for side: String in ["L", "R"]:
		_wings.append(limb("Wing" + side))
		_feet.append(limb("Foot" + side))
	_tail = limb("Tail")
	_feather = MeshInstance3D.new()
	_feather.mesh = _make_feather()
	_feather.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_feather.top_level = true
	add_child(_feather)
	_feather.hide()


func aloft() -> bool:
	return position.y > enclosure.map.height_at(position) + 0.35


func patient() -> bool:
	return super() or doing == "sleep"


func whim() -> void:
	var roll := randf()
	if roll < 0.24:
		begin("turn", 4.4)
	elif roll < 0.40:
		begin("ruffle", 1.8)
	elif roll < 0.72 or (not aloft() and roll < 0.92):
		_go_up("sleep", randf_range(14.0, 26.0))
	elif aloft():
		begin("sleep", randf_range(12.0, 24.0))
	else:
		rest_somewhere("turn", 4.4)


func doze() -> void:
	_go_up("sleep", randf_range(20.0, 34.0))


func rest_somewhere(what := "rest", seconds := 8.0) -> void:
	if aloft():
		fly_to(nook(enclosure.map.land_at(position)), 2.6, what, seconds)
	else:
		super(what, seconds)


## Pushed aside, or looking for a place: from up there only on its wings.
func go_and(to: Vector3, speed: float, what := "idle", seconds := 2.0) -> void:
	if aloft() or position.distance_to(to) > 2.5:
		fly_to(to, 2.6, what, seconds)
	else:
		super(to, speed, what, seconds)


func visit() -> bool:
	return false


## To a free post; the snow does too when all are taken.
func _go_up(what: String, seconds: float) -> void:
	var to := _free_post()
	fly_to(to if to != Vector3.INF else nook(enclosure.map.land_at(position)), 2.6, what, seconds)


func _free_post() -> Vector3:
	var free := PERCHES.filter(func(at: Vector3) -> bool: return at.distance_to(position) > 0.5 and not _taken(at))
	return free.pick_random() if not free.is_empty() else Vector3.INF


func _taken(at: Vector3) -> bool:
	return enclosure.pets.any(func(pet: Pet) -> bool:
		return pet != self and (pet.position.distance_to(at) < 0.6 or ("_goal" in pet and pet.get("_goal") is Vector3 and (pet.get("_goal") as Vector3).distance_to(at) < 0.3)))


## Round the bay without a sound.
func trick() -> void:
	var middle := Vector3(0.4, 2.5, 0.0)
	var from := position
	var start := atan2(from.x - middle.x, from.z - middle.z)
	var to := _free_post()
	if to == Vector3.INF:
		to = nook(enclosure.map.land_at(position))
	var end := atan2(to.x - middle.x, to.z - middle.z)
	var spin := 1.0 if sin(facing() - start) > 0.0 else -1.0
	var turn := spin * (fposmod((end - start) * spin, TAU) + (TAU if fposmod((end - start) * spin, TAU) < 3.2 else 0.0))
	var count := maxi(5, int(absf(turn) / 0.7))
	var points := PackedVector3Array([from, from + basis.z * 0.5 + Vector3(0, 0.6, 0)])
	for i in range(1, count):
		var a := start + turn * i / count
		points.append(middle + Vector3(sin(a) * 3.9, 0.25 * sin(i * 1.4), cos(a) * 2.5))
	points.append(to + Vector3(0, 0.35, 0))
	points.append(to)
	soar(points, 4.2, "look", 4.0)
	_drop = true
	say("glide", -24.0, 0.7)


func touch_down() -> void:
	if position.y > 0.4 and _taken(position):  # somebody was quicker
		_go_up(_then, _then_lasts)
		return
	super()


func leave(_what: String) -> void:
	_round = 0.0
	_drop = false
	if absf(head.turn.y) > PI:
		head.turn.y = wrapf(head.turn.y, -PI, PI)


func _process(delta: float) -> void:
	super(delta)
	if _falling >= 0.0:
		_float_down(delta)


func pose(delta: float) -> void:
	var breath := sin(time * 1.9)
	body.to_size = Vector3(1.0 + breath * 0.010, 1.0 + breath * 0.008, 1.0 + breath * 0.012)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 1.25, 0.12 * sin(time * 0.7) * clampf(sin(time * 0.45) * 2.0, 0.0, 1.0))
	_tail.to_turn.x = 0.05 * sin(time * 1.7)
	for i in 2:
		_wings[i].to_turn.z = (1.0 - 2.0 * i) * 0.03 * (1.0 + breath)
	if doing != "fly" and doing != "leap":
		if aloft():  # looks out over the bay
			rotation.y = lerp_angle(rotation.y, clampf(-position.x * 0.12, -0.5, 0.5) if position.z < 2.0 else -0.4, 1.0 - exp(-2.0 * delta))
		if pace > 0.0:  # little steps
			var foot := walked * 24.0
			body.to_turn.z = 0.12 * sin(foot) * pace
			for i in 2:
				_feet[i].to_shift = Vector3(0, 0.03 * maxf(0.0, sin(foot + i * PI)), 0.02 * cos(foot + i * PI)) * pace
	match doing:
		"turn":
			_turn_head()
		"ruffle":
			var on := hump(0.1, 0.3, 1.2, 1.6)
			body.to_size += Vector3(0.10, 0.03, 0.10) * on
			body.to_turn.y = 0.12 * sin(clock * 30.0) * on
			head.to_turn = Vector3(0.1, 0.22 * sin(clock * 30.0 - 0.6), 0) * on
			for i in 2:
				_wings[i].to_turn.z = (1.0 - 2.0 * i) * (0.35 + 0.12 * sin(clock * 30.0)) * on
			eyes = "shut" if on > 0.4 else "open"
			quick = 26.0
		"sleep", "rest":
			head.to_shift.y = -0.035 + 0.006 * sin(time * 1.5)
			head.to_turn = Vector3(0.12, 0, 0.08)
			body.to_size = Vector3(1.05, 0.96 + 0.012 * sin(time * 1.5), 1.05)
			eyes = "shut" if clock > 0.8 else "open"
			if fposmod(clock, 9.0) > 8.2:  # one look at the world
				eyes = "open"
				head.to_turn = Vector3(0, _gaze.x, 0.15)
		"fly":
			_on_wings()
		"leap":
			_flap(1.0, sin(clock * 24.0))
			quick = 30.0


## Slowly all the way round, a pause, and the same way back.
func _turn_head() -> void:
	_round = TAU * (smoothstep(0.3, 2.0, clock) - smoothstep(2.5, 4.0, clock))
	head.to_turn = Vector3(0, _round, 0.10 * sin(clock * 1.5))
	quick = 26.0
	if clock > 2.0 and clock < 2.5:
		eyes = "shut" if fposmod(clock, 0.25) < 0.12 else "open"


func _flap(open: float, lift: float) -> void:
	for i in 2:
		var s := 1.0 - 2.0 * i
		# from hanging down to lying flat to the side, the feathers behind
		_wings[i].to_turn = Vector3(0, 0, s * (1.45 + 0.60 * lift) * open)
		_wings[i].to_size = Vector3.ONE * (1.0 + 0.75 * open)


func _on_wings() -> void:
	quick = 22.0
	var landing := 1.0 - smoothstep(0.3, 1.1, left_to_fly()) if _sky else 0.0
	var gliding := smoothstep(0.0, 0.5, sin(_flown * 1.1)) * (1.0 - landing) * smoothstep(1.0, 2.0, _flown)
	var lean := lerpf(0.95, -0.15, landing) * smoothstep(0.0, 0.8, _flown)
	_flap(1.0, lerpf(sin(time * 17.0), 0.12, gliding))
	tumble(Vector3(lean, 0, bank), 0.25, Vector3(0, 0.03 * sin(time * 17.0 + 1.0) * (1.0 - gliding), 0))
	head.to_turn = Vector3(-lean * 0.85, 0, -bank * 0.6)
	for i in 2:
		_feet[i].to_shift = Vector3(0, 0.06, -0.02) * (1.0 - landing)
		_feet[i].to_turn.x = 0.9 * (1.0 - landing) - 0.5 * landing
	_tail.to_turn.x = -0.2
	if _drop and _flown > 4.0:
		_drop = false
		_falling = 0.0
		_from = global_position + Vector3(0, 0.1, 0)
		_feather.show()


# --- the feather ---

func _float_down(delta: float) -> void:
	_falling += delta
	var down := minf(_falling * 0.42, _from.y - 0.05)
	var lying := down >= _from.y - 0.05
	var swing := sin(_falling * 2.6)
	var fade := 1.0 - smoothstep(9.0, 9.6, _falling)
	if not lying:
		_feather.global_transform = Transform3D(Basis.from_euler(Vector3(0.35, _falling * 0.5, 0.75 * cos(_falling * 2.6))),
			_from + Vector3(0.38 * swing, -down + 0.10 * swing * swing, 0.1 * sin(_falling * 1.3)))
	else:
		_feather.scale = Vector3.ONE * maxf(fade, 0.01)
	if _falling > 9.6:
		_falling = -1.0
		_feather.hide()


static func _make_feather() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const ROWS := 7
	for i in ROWS + 1:
		var t := float(i) / ROWS
		var wide := 0.036 * sin(PI * pow(clampf(t * 1.06 - 0.06, 0.0, 1.0), 0.75)) + 0.003
		for x: float in [-1.0, 0.0, 1.0]:
			tool.set_color(Color("#fbfaf8") if x != 0.0 else Color("#c9c4c0"))
			tool.add_vertex(Vector3(x * wide, 0.012 * absf(x), (t - 0.5) * 0.24))
	for i in ROWS:
		for x in 2:
			var k := i * 3 + x
			for index: int in [k, k + 3, k + 1, k + 1, k + 3, k + 4]:
				tool.add_index(index)
	tool.generate_normals()
	var mesh := tool.commit()
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.roughness = 0.8
	mesh.surface_set_material(0, look)
	return mesh
