class_name Treasure
extends Node3D
## The treasure of the day: a chest that sticks out of a heap of snow somewhere in the bay. The player rubs the snow away with
## a finger, the chest opens, and there is something for the album inside.

const SCALE := 0.85
## Pixels a finger has to rub over a lump before it flies away.
const RUB := 34.0
const REACH := 74.0
## Penguins keep so far from it.
const RADIUS := 0.62

var enclosure: Enclosure
var digging := false
var prize := {}
var _chest: Node3D
var _lid: Node3D
var _find: Node3D
var _heap: Node3D
## {node, rubbed}
var _lumps: Array[Dictionary] = []
var _finger := Vector2.INF
var _time := 0.0
var _twinkle := 1.5
var _idle := 0.0
var _heard := 0.0


func _ready() -> void:
	settle()


func is_here() -> bool:
	return _chest != null


## Puts the treasure in the snow (when it is still there today), and keeps penguins away from the place.
func settle() -> void:
	if Save.daily.get("treasure", true):
		return
	if not is_here():
		position = _place()
		_build()
	enclosure.map.block(position, RADIUS)


## The same place all day, as open as the bay allows: visible, away from the banks, the toys and the place for care, and never
## closing the way for penguins.
func _place() -> Vector3:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Save.daily.day)
	var map := enclosure.map
	for room: float in [1.2, 0.9, 0.7, 0.5]:
		var good: Array[Vector3] = []
		for land in map.banks.size():
			for at in map.places(land):
				if _is_good(at, room):
					good.append(at)
		if good.size() < 14 and room > 0.5:
			continue
		while not good.is_empty():
			var at: Vector3 = good.pop_at(random.randi_range(0, good.size() - 1))
			if map.can_block(at, RADIUS):
				return at
	return map.free_near(Vector3(1.4, 0, -2.6))


func _is_good(at: Vector3, room: float) -> bool:
	var map := enclosure.map
	if at.z > 2.7 or Vector2(at.x - Enclosure.CARE_SPOT.x, at.z - Enclosure.CARE_SPOT.z).length() < 2.0:
		return false
	for i in 8:
		if not map.is_free(at + Vector3(cos(i * TAU / 8.0), 0, sin(i * TAU / 8.0)) * room):
			return false
	for bank in map.banks:
		if Vector2(bank[0].x - at.x, bank[0].z - at.z).length() < 1.25:
			return false
	# not behind the slide, where nobody would see it
	for line: PackedVector3Array in [map.slide, map.climb]:
		for k in line.size() - 1:
			for part: float in [0.0, 0.25, 0.5, 0.75, 1.0]:
				var high := line[k].lerp(line[k + 1], part)
				if absf(high.x - at.x) < 1.35 and at.z < high.z + 0.8:
					return false
	return true


func _build() -> void:
	var things: Node3D = (load("res://assets/models/treasure.glb") as PackedScene).instantiate()
	_chest = Node3D.new()
	_chest.scale = Vector3.ONE * SCALE
	add_child(_chest)
	for part: String in ["Chest", "ChestLid"]:
		var node := things.find_child(part) as Node3D
		node.owner = null
		node.reparent(_chest, false)
		if part == "ChestLid":
			_lid = node
	things.free()
	_chest.position.y = -0.10
	_chest.rotation = Vector3(-0.18, 0.35, 0.24)
	_heap = Node3D.new()
	add_child(_heap)
	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color("#f6faff")
	snow.roughness = 0.9
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 16
	ball.rings = 8
	ball.material = snow
	var random := RandomNumberGenerator.new()
	random.seed = 7
	for ring: Array in [[8, 0.60, 0.02, 0.27], [7, 0.44, 0.24, 0.25], [4, 0.20, 0.42, 0.19]]:  # how many, how far, how high, how big
		for i: int in ring[0]:
			var a := TAU * (i + random.randf() * 0.4) / float(ring[0])
			if ring[2] > 0.4 and sin(a) > 0.2 and cos(a) > -0.2:
				continue  # here the corner of the chest looks out
			var lump := MeshInstance3D.new()
			lump.mesh = ball
			var size: float = ring[3] * random.randf_range(0.88, 1.2)
			lump.scale = Vector3(size, size * 0.86, size)
			lump.position = Vector3(cos(a) * float(ring[1]), ring[2], sin(a) * float(ring[1]) * 0.85)
			_heap.add_child(lump)
			_lumps.append({"node": lump, "rubbed": 0.0})


func at_point(camera: Camera3D, point: Vector2) -> bool:
	if not is_here() or digging:
		return false
	var middle := camera.unproject_position(global_position + Vector3(0, 0.35, 0))
	var wide := camera.unproject_position(global_position + camera.global_basis.x * 0.85).distance_to(middle)
	return middle.distance_to(point) < maxf(wide, 56.0)


## From the window of the day: look, there it is!
func show_place() -> void:
	if not is_here():
		return
	enclosure.look_at_place(position.x)
	Sounds.play(self, "power", -8.0)
	for i in 3:
		get_tree().create_timer(0.35 + i * 0.4, false).timeout.connect(_sparkle.bind(26))


func _sparkle(amount := 7) -> void:
	if is_here():
		Puff.burst(self, Vector3(0, 0.75, 0), amount, 65.0, 2.6, Color("#ffd84d"), 0.045, 0.9, Vector3.UP, -4.0)


func _process(delta: float) -> void:
	if not is_here():
		return
	_time += delta
	_heard -= delta
	if prize.is_empty():  # something in there wants to get out
		var shake := maxf(0.0, sin(_time * 1.3) - 0.8) * 5.0
		_chest.rotation.z = 0.24 + 0.07 * shake * sin(_time * 34.0)
		_twinkle -= delta
		if _twinkle <= 0.0:
			_twinkle = randf_range(1.6, 2.8)
			_sparkle()
	if _find:
		_find.rotation.y = 0.55 * sin(_time * 1.6)
		_find.position.y = 1.02 + 0.05 * sin(_time * 2.4)
	if digging and prize.is_empty():
		_idle += delta
		if _idle > 1.4:  # a hand shows what to do
			var middle := enclosure.camera.unproject_position(global_position + Vector3(0, 0.35, 0))
			enclosure.hud.carry("hand", middle + Vector2(sin(_time * 5.0) * 120.0, 60.0 + sin(_time * 2.5) * 30.0))
		elif _finger == Vector2.INF:
			enclosure.hud.hide_tool()


# --- digging ---

func dig() -> void:
	if digging or not is_here() or enclosure.building:
		return
	digging = true
	_idle = 0.9
	enclosure.building = true
	enclosure.follow = null
	enclosure.hud.set_show(true)
	Resident.wishes_shown = false
	Sounds.play(self, "egg_land", -12.0, 1.3)
	var at := global_position + Vector3(0, 2.05, 4.1)
	enclosure.move_camera(Transform3D(Basis.IDENTITY, at).looking_at(global_position + Vector3(0, 0.62, 0)), 38.0)
	# the curious ones come to see, those in the way jump aside
	var seats := enclosure.map.seats(global_position, 12).filter(func(seat: Vector3) -> bool: return seat.z < position.z - 0.5 and absf(seat.x - position.x) > 1.5)
	seats = seats.slice(0, 4)
	for who in enclosure.residents:
		if who.away or who.held:
			continue
		var to := who.position - global_position
		if absf(to.x) < 2.4 and to.z > -0.6 and to.z < 4.4 or not seats.is_empty() and to.length() < 5.0:
			who.stop()
			var seat: Vector3 = seats.pop_front() if not seats.is_empty() else enclosure.map.free_near(position + Vector3(3.4 * signf(to.x + 0.01), 0, -0.8))
			who.steps.append({"jump": seat, "high": 0.9, "time": 0.7})
			who.steps.append({"face": atan2(global_position.x - seat.x, global_position.z - seat.z)})
			who.steps.append({"trick": ["hop", "flap"].pick_random()})
			who.steps.append({"wait": 12.0, "eyes": "happy"})


func _unhandled_input(event: InputEvent) -> void:
	if not digging or not prize.is_empty():
		return
	var click := event as InputEventMouseButton
	if click and click.button_index == MOUSE_BUTTON_LEFT:
		_finger = click.position if click.pressed else Vector2.INF
		if click.pressed:
			rub(click.position, RUB * 0.5)
		else:
			enclosure.hud.hide_tool()
	var move := event as InputEventMouseMotion
	if move and _finger != Vector2.INF:
		rub(move.position, move.position.distance_to(_finger))
		_finger = move.position


## The finger has moved so many pixels over this place.
func rub(at: Vector2, far: float) -> void:
	_idle = 0.0
	enclosure.hud.carry("hand", at)
	var camera := enclosure.camera
	for lump: Dictionary in _lumps.duplicate():
		var node: Node3D = lump.node
		if camera.unproject_position(node.global_position).distance_to(at) > REACH:
			continue
		lump.rubbed = float(lump.rubbed) + far
		if float(lump.rubbed) >= RUB:
			_fly(lump)
	if _lumps.size() <= 3:
		_open()


func _fly(lump: Dictionary) -> void:
	_lumps.erase(lump)
	var node: Node3D = lump.node
	Puff.burst(self, node.position, 9, 70.0, 3.0, Color("#f4faff"), 0.07, 0.7)
	if _heard <= 0.0:
		_heard = 0.16
		Sounds.play(self, "dig", -7.0, randf_range(0.9, 1.25))
	var away := Vector3(node.position.x, 0, node.position.z).normalized() * 1.5
	var from := node.position
	var size := node.scale
	var fly := node.create_tween()
	fly.tween_method(func(t: float) -> void:
		node.position = from + away * t + Vector3.UP * (sin(t * PI) * 0.8 - t * 0.5)
		node.scale = size * maxf(0.02, 1.0 - t), 0.0, 1.0, 0.5)
	fly.tween_callback(node.queue_free)


func _open() -> void:
	prize = Save.dig_treasure()
	enclosure.hud.hide_tool()
	for lump: Dictionary in _lumps.duplicate():
		_fly(lump)
	var up := create_tween().set_parallel()
	up.tween_property(_chest, "rotation", Vector3(0, 0.12, 0), 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	up.tween_property(_chest, "position:y", 0.0, 0.4)
	await up.finished
	for i in 3:  # one, two, three...
		var shake := create_tween()
		for angle: float in [0.07, -0.07, 0.05, 0.0]:
			shake.tween_property(_chest, "rotation:z", angle * (1.0 + i * 0.5), 0.05)
		Sounds.play(self, "egg_crack", -14.0, 0.8 + i * 0.15)
		await get_tree().create_timer(0.34, false).timeout
	Sounds.play(self, "chest", -2.0)
	var lift := create_tween()
	lift.tween_property(_lid, "rotation:x", -1.85, 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(0.3, false).timeout
	enclosure.hud.flash(Color(1.0, 0.95, 0.7, 0.55), 0.6)
	for color: Color in [Color("#ffd84d"), Color("#ffb52e"), Color("#fff6c8")]:
		Puff.burst(self, Vector3(0, 0.6, 0), 24, 45.0, 5.5, color, 0.06, 1.2)
	var things: Node3D = (load("res://assets/models/treasure.glb") as PackedScene).instantiate()
	_find = things.find_child("Find" + str(prize.find).capitalize()) as Node3D
	_find.owner = null
	things.remove_child(_find)
	things.free()
	add_child(_find)
	_find.position = Vector3(0, 0.4, 0.05)
	_find.scale = Vector3.ONE * 0.1
	create_tween().tween_property(_find, "scale", Vector3.ONE * 1.15, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sounds.play(self, "fanfare" if prize.new else "success", -5.0)
	enclosure.hud.coins_from(enclosure.camera.unproject_position(global_position + Vector3(0, 0.6, 0)), prize.coins)
	for who in enclosure.residents:
		if not who.away and who.position.distance_to(position) < 4.5:
			who.stop()
			who.steps.append({"trick": ["dance", "hop", "flap"].pick_random()})
			who.steps.append({"wait": 5.0, "eyes": "happy"})
	enclosure.hud.show_find(prize.find, prize.new, finish)


func finish() -> void:
	if not digging or _find == null:
		return
	digging = false
	Puff.burst(enclosure, position + Vector3(0, 0.5, 0), 40, 70.0, 4.0, Color("#f4faff"), 0.09)
	_chest.queue_free()
	_find.queue_free()
	_heap.queue_free()
	_chest = null
	_find = null
	_heap = null
	# penguins may walk here again
	enclosure.map = BayMap.new(Save.bay)
	enclosure.toys.refresh()
	enclosure.treasure_finished()
