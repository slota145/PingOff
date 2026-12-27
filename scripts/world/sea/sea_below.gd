class_name SeaBelow
extends Node3D
## Below the deck, the picture: rooms side by side like a doll's house (docs/references/sea_rooms.jpg), the captain on the thumb, the crew living there,
## soup, hammocks, dice, a heap of gold and somebody small in a barrel. Rules: sea_rooms.gd. It stands far under the sea, where nothing else is seen.

signal earned(count: int, at: Vector3)
signal word(key: String, color: Color)
## Up the ladder.
signal left
## The map on the captain's table.
signal chart
## The globe has stopped: a surprise course.
signal wished
## The soup is eaten: everybody is strong.
signal fed

const DEEP := 400.0
const GOLD := Color("#ffd23c")
const LONG: Dictionary[String, float] = {"globe": 3.6, "bed": 6.5, "hammock": 8.0, "music": 7.0, "gold": 4.2, "feast": 5.0}
## Pictures of the round buttons (assets/ui/sea_*.png) for the places in the rooms.
const PICTURES: Dictionary[String, String] = {"up": "ladder", "barrel1": "barrel", "barrel2": "barrel", "barrel3": "barrel", "gold": "chest", "game": "dice"}
const BROTH: Array[Color] = [Color("#f0b04a"), Color("#f3cf5a"), Color("#ef8a48"), Color("#a9d860"), Color("#ff8f6a")]

var rooms: SeaRooms
var world: SeaWorld
var eye := Vector3.ZERO
var aim := Vector3.ZERO
var lens := 46.0
var robot := false
var age := 0.0
var air: Environment
## {who: Penguin, at, yaw, turn, walks, way, waits, bed: number of a hammock or -1}; the captain is the first one.
var team: Array[Dictionary] = []
var _nodes: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Vector3] = {}
var _lamps: Array[Node3D] = []
var _swing := [0.03, 0.03, 0.03, 0.03]
var _glow: OmniLight3D
var _panes: ShaderMaterial
var _broth: StandardMaterial3D
var _broth_now := BROTH[0]
var _chick: Penguin
var _play: Dictionary = {}
var _beat := 0
var _busy := 0.0
var _gone := false
var _leaving := false
var _turn := 0.0
var _tilt := 0.0
var _giggle := 3.0
var _stars := 0
var _sailed := 0.0
var _dice_round := 0
var _dark := 0.0
var _robot_done: Array[String] = []


func set_up(rules: SeaRooms, sea: SeaWorld, crew: Array[String], treasures: int, trophies: int) -> void:
	rooms = rules
	world = sea
	name = "Below"
	position = Vector3(0, -DEEP, 0)
	_panes = ShaderMaterial.new()
	_panes.shader = load("res://assets/shaders/sea_window.gdshader")
	for key: Array in [["sky", "middle"], ["haze", "haze"], ["shallow", "shallow"], ["deep", "deep"], ["foam", "foam"]]:
		_panes.set_shader_parameter(key[0], world.now[key[1]])
	for i in rooms.rooms.size():
		_build(i, treasures, trophies)
	for side: float in [-1.0, 1.0]:
		var end := SeaKit.light("room_end")
		add_child(end)
		end.position.x = rooms.middle(0 if side < 0 else rooms.rooms.size() - 1)
		end.scale.x = -side
	_light()
	for i in crew.size():
		_join(crew[i], i)
	_chick = _penguin("chick", 0.92)
	_chick.playful = false
	_chick.pitch *= 1.35
	add_child(_chick)
	_chick.hide()
	_camera()


func _build(i: int, treasures: int, trophies: int) -> void:
	var id := rooms.rooms[i]
	var room := SeaKit.model("room_" + id)
	add_child(room)
	room.position.x = rooms.middle(i)
	var written := SeaRooms.written(id)
	for part: Node3D in room.find_children("*", "Node3D", true, false):
		var what := str(part.name)
		if part is GeometryInstance3D and (what == "Room" or what == "Pane" or what == "Glow" or what.begins_with("LampGlow") or what == "Fire"):
			(part as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if what.begins_with("Lamp"):
			_lamps.append(part)
		elif what == "Pane":
			(part as GeometryInstance3D).material_override = _panes
		elif what == "Royal":
			part.visible = rooms.kind == "royal"
		elif what.begins_with("Pile"):
			part.visible = int(what.trim_prefix("Pile")) == SeaRooms.heap(treasures)
			if part.visible:
				_nodes["Pile"] = part
		elif what != "Room":
			_nodes[what] = part
			_rest[what] = part.position
	if id == "galley":
		var soup := _nodes["Soup"] as MeshInstance3D
		_broth = (soup.mesh.surface_get_material(0) as StandardMaterial3D).duplicate()
		_broth.albedo_color = BROTH[0]
		soup.material_override = _broth
	elif id == "hold":
		for one: Array in written.chests:
			var chest := SeaKit.model("chest")
			room.add_child(chest)
			chest.scale = Vector3.ONE * 0.58
			chest.position = Vector3(one[0], 0.27, one[1])
			chest.rotation.y = one[2]
			var lid := chest.find_child("Lid", true, false) as Node3D
			if lid:
				lid.rotation.x = -1.5
	elif id == "cabin":  # a golden star for every island that is explored as a whole
		for k in mini(trophies, (written.shelf as Array).size()):
			var star := MeshInstance3D.new()
			star.mesh = _star()
			room.add_child(star)
			star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			star.position = Vector3(written.shelf[k][0], float(written.shelf[k][1]) + 0.2, written.shelf[k][2])
			star.rotation = Vector3(-0.1, 0.2 * (k % 3 - 1), 0)
			_stars += 1


static func _star() -> ArrayMesh:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var ring: Array[Vector3] = []
	for i in 10:
		var r := 0.21 if i % 2 == 0 else 0.10
		ring.append(Vector3(sin(TAU * i / 10.0) * r, cos(TAU * i / 10.0) * r, 0))
	for face: float in [0.09, -0.09]:
		for i in 10:
			var a := ring[i]
			var b := ring[(i + 1) % 10]
			var tip := Vector3(0, 0, face)
			var n := (b - a).cross(tip - a).normalized()
			if n.z * face < 0.0:
				n = -n
			points.append_array([a, tip, b] if face > 0.0 else [a, b, tip])
			normals.append_array([n, n, n])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#ffc928")
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, look)
	return mesh


func _light() -> void:
	var plain := RenderingServer.get_current_rendering_method() == "gl_compatibility"
	air = Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#1f2f4e")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#fff0e2")
	air.ambient_light_energy = 0.45 if plain else 0.66
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.42, 0)
	sun.light_color = Color("#fff0d8")
	sun.light_energy = 0.26 if plain else 0.55
	sun.light_specular = 0.3
	sun.shadow_enabled = world.shadows
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 20.0
	sun.shadow_opacity = 0.5
	sun.shadow_blur = 1.5
	add_child(sun)
	_glow = OmniLight3D.new()  # the lanterns where the captain is
	_glow.light_color = Color("#ffd6a0")
	_glow.light_energy = 0.4 if plain else 0.75
	_glow.omni_range = 7.0
	_glow.light_specular = 0.2
	_glow.position = Vector3(rooms.at.x, 3.0, 0.2)
	add_child(_glow)


func _penguin(species: String, tall := SeaShipActor.TALL) -> Penguin:
	var who := Slide._penguin(species)
	who.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[species]
	who.scale = Vector3.ONE * clampf(tall / (float(shape.head_z) + float(shape.head)), 0.3, 1.45)
	return who


func _join(species: String, i: int) -> void:
	var who := _penguin(species)
	who.playful = i > 0
	add_child(who)
	var one := {"who": who, "at": rooms.at, "yaw": 0.0, "turn": 0.0, "walks": 0.0, "way": PackedVector2Array(), "waits": randf_range(1.0, 6.0), "bed": -1, "place": {}}
	if i > 0:
		var cook := rooms.room_of("galley")
		if cook >= 0 and SeaCrew.job(species) == "cook" and not team.any(func(other: Dictionary) -> bool: return other.get("cook", false)):
			var there: Array = SeaRooms.written("galley").cook
			one.place = {"at": rooms.deck.nearest(Vector2(rooms.middle(cook) + float(there[0]), there[1])), "yaw": there[2], "room": cook}
			one.cook = true
		else:
			one.place = _free_place()
		one.at = one.place.at
		one.yaw = one.place.yaw
	team.append(one)
	if i == 3 and rooms.room_of("crew") >= 0:  # one is always asleep
		_to_bed(one, 1)
	_stand(one, 0.0)


func _free_place() -> Dictionary:
	var free := rooms.stand.filter(func(place: Dictionary) -> bool: return not team.any(func(one: Dictionary) -> bool: return not one.place.is_empty() and (one.place.at as Vector2).distance_to(place.at) < 0.9 or (one.at as Vector2).distance_to(place.at) < 0.9))
	return free[rooms.random.randi() % free.size()] if not free.is_empty() else rooms.stand[rooms.random.randi() % rooms.stand.size()]


func captain() -> Penguin:
	return team[0].who


func _stand(one: Dictionary, delta: float) -> void:
	var who: Penguin = one.who
	who.position = Vector3(one.at.x, 0, one.at.y)
	one.turn = lerp_angle(one.turn, one.yaw, 1.0 - exp(-9.0 * delta)) if delta > 0.0 else float(one.yaw)
	who.rotation.y = one.turn


# --- thumbs ---

func buttons() -> Array[String]:
	if _gone or not _play.is_empty():
		return ["", "", "", ""]
	var near := rooms.near()
	return [PICTURES.get(near, near), "" if near == "up" else "ladder", "", ""]


func press(what: String) -> void:
	if _gone or not _play.is_empty() or _busy > 0.0 or age < 0.3:
		return
	var near := rooms.near()
	if what == "ladder":
		if near == "up":
			_leave()
		else:
			rooms.go_to(rooms.stops.up.at)
			_leaving = true
		return
	if near == "" or what != PICTURES.get(near, near):
		return
	rooms.path.clear()
	_leaving = false
	rooms.at = rooms.stops[near].at
	rooms.yaw = rooms.stops[near].yaw
	match near:
		"map":
			captain().trick("hop")
			chart.emit()
		"soup":
			_throw_in()
		"game":
			_roll()
		"barrel1", "barrel2", "barrel3":
			_search(int(near.right(1)))
		_:
			_begin(near)


func look(by: Vector2) -> void:
	_turn = clampf(_turn - by.x * 1.6, -0.55, 0.55)
	_tilt = clampf(_tilt + by.y * 0.9, -0.25, 0.35)


func _leave() -> void:
	if _gone:
		return
	_gone = true
	Sounds.play(self, "jump", -8.0)
	left.emit()


# --- every frame ---

func move(delta: float, stick: Vector2) -> void:
	age += delta
	_busy = maxf(0.0, _busy - delta)
	if robot:
		stick = _robot()
	var way := stick if _play.is_empty() and _busy <= 0.0 and not _gone else Vector2.ZERO
	if way != Vector2.ZERO:
		_leaving = false
	var goes := false
	if _play.is_empty():
		goes = rooms.step(delta, way)
		if _leaving and rooms.path.is_empty():
			_leave()
			return
		var one := team[0]
		one.at = rooms.at
		one.yaw = rooms.yaw
		one.walks = rooms.walks
		_stand(one, delta)
	var who := captain()
	who.waddle = lerpf(who.waddle, 1.0 if goes else 0.0, 1.0 - exp(-10.0 * delta))
	who.walked = rooms.walks
	_crew_lives(delta)
	if not _play.is_empty():
		_playing(delta)
	_ship_moves(delta)
	_hider(delta)
	_camera()


## Everything hangs and swings with the waves.
func _ship_moves(delta: float) -> void:
	_sailed += delta * 0.12
	rotation.z = 0.016 * sin(age * 0.8)
	_panes.set_shader_parameter("clock", world.clock)
	_panes.set_shader_parameter("speed", _sailed)
	for i in _lamps.size():
		var k := int(i / 2.0) * 1.3  # a lamp and its light together
		_lamps[i].rotation = Vector3(0.05 * sin(age * 1.1 + k), 0, 0.10 * sin(age * 0.8 + 0.6 + k * 0.2))
	for i in 4:
		var cloth: Node3D = _nodes.get("Hammock%d" % (i + 1))
		if cloth:
			_swing[i] = lerpf(_swing[i], 0.05, 1.0 - exp(-0.5 * delta))
			cloth.rotation.x = float(_swing[i]) * sin(age * 2.1 + i)
	if _nodes.has("Globe") and _play.get("kind", "") != "globe":
		_nodes.Globe.rotate_y(delta * 0.15)
	if _nodes.has("Soup"):
		_broth_now = _broth_now.lerp(BROTH[rooms.soup], 1.0 - exp(-3.0 * delta))
		_broth.albedo_color = _broth_now
		_nodes.Soup.position.y = _rest.Soup.y + 0.02 * sin(age * 3.0)
		_nodes.Fire.scale = Vector3(1, 1.0 + 0.012 * sin(age * 13.0), 1)
		if fmod(age, 0.8) < delta and absf(rooms.at.x - rooms.middle(rooms.room_of("galley"))) < 7.0:
			Puff.burst(self, _spot("galley", "pot") + Vector3(randf_range(-0.25, 0.25), 0.1, randf_range(-0.2, 0.2)), 3, 16.0, 0.9, Color("#fff8ee"), 0.07, 1.3, Vector3.UP, 0.4)
	_glow.position.x = lerpf(_glow.position.x, rooms.at.x, 1.0 - exp(-3.0 * delta))
	_glow.light_energy = (0.4 if RenderingServer.get_current_rendering_method() == "gl_compatibility" else 0.75) * (1.0 + 0.05 * sin(age * 7.0)) * (1.0 - 0.75 * _dark)
	air.ambient_light_energy = lerpf(air.ambient_light_energy, (0.45 if RenderingServer.get_current_rendering_method() == "gl_compatibility" else 0.66) * (1.0 - 0.45 * _dark), 1.0 - exp(-4.0 * delta))


## A place written in rooms.json, as a point of this node.
func _spot(room: String, what: String) -> Vector3:
	var one: Array = SeaRooms.written(room)[what]
	return Vector3(rooms.middle(rooms.room_of(room)) + float(one[0]), one[1], one[2])


func _bed(i: int) -> Vector3:
	var one: Array = SeaRooms.written("crew").beds[i]
	var there := Vector3(rooms.middle(rooms.room_of("crew")) + float(one[0]), one[1], one[2])
	var cloth: Node3D = _nodes["Hammock%d" % (i + 1)]
	var hooks := cloth.position.y
	return Vector3(there.x, hooks + (there.y - hooks) * cos(cloth.rotation.x), there.z + (there.y - hooks) * sin(cloth.rotation.x))


func _to_bed(one: Dictionary, i: int) -> void:
	var who: Penguin = one.who
	one.bed = i
	who.waddle = 0.0
	who.stance = "lie"
	who.eyes = "sleep"
	one.waits = randf_range(14.0, 30.0)


func _crew_lives(delta: float) -> void:
	for i in range(1, team.size()):
		var one := team[i]
		var who: Penguin = one.who
		if one.bed >= 0:
			who.position = _bed(one.bed) + Vector3(0, 0.06, 0)
			who.rotation.y = PI / 2.0
			if fmod(age + i, 2.4) < delta:
				Puff.burst(self, who.position + Vector3(-0.7, 0.6, 0.3), 2, 12.0, 0.7, Color("#dff1ff"), 0.06, 1.2, Vector3.UP, 0.5)
			continue
		var path: PackedVector2Array = one.way
		if not path.is_empty():
			var to := path[0] - (one.at as Vector2)
			var far := 1.9 * delta
			if to.length() <= far:
				one.at = path[0]
				path.remove_at(0)
				one.way = path
				if path.is_empty():
					one.yaw = one.place.yaw
			else:
				one.at += to.normalized() * far
				one.yaw = atan2(to.x, to.y)
			one.walks += far
		else:
			one.waits -= delta
			if one.waits <= 0.0 and _play.is_empty():
				one.waits = randf_range(5.0, 12.0)
				if one.get("cook", false):
					who.trick(["wobble", "hop", "wave"][randi() % 3])
					Puff.burst(self, _spot("galley", "pot"), 6, 30.0, 2.0, BROTH[rooms.soup], 0.05, 0.6)
				elif randf() < 0.45:
					who.trick(["wave", "hop", "dance", "stretch", "flap", "signature"][randi() % 6])
				else:
					_send(one, _free_place())
		# nobody stands in the captain's way
		if path.is_empty() and _play.is_empty() and not one.get("cook", false) and (one.at as Vector2).distance_to(rooms.at) < 0.75:
			var aside := rooms.deck.walk(one.at, ((one.at as Vector2) - rooms.at + Vector2(0.01, 0.02)).normalized() * 2.2 * delta)
			one.walks += aside.distance_to(one.at)
			one.at = aside
		who.waddle = lerpf(who.waddle, 0.0 if path.is_empty() else 1.0, 1.0 - exp(-8.0 * delta))
		who.walked = one.walks
		_stand(one, delta)
		# nobody in front of what happens
		who.visible = _play.is_empty() and _busy <= 0.0 or one.at.y < rooms.at.y + 0.5 or absf(one.at.x - rooms.at.x) > 2.6 or i == 1 and rooms.near() == "game"


func _send(one: Dictionary, place: Dictionary) -> void:
	one.place = place
	one.way = rooms.deck.way(one.at, place.at)


func _wake(one: Dictionary) -> void:
	if one.bed < 0:
		return
	one.bed = -1
	var who: Penguin = one.who
	who.stance = "stand"
	who.eyes = "open"
	one.at = rooms.deck.nearest(Vector2(who.position.x, 0.2))
	one.place = _free_place()
	_stand(one, 0.0)


# --- the camera ---

func _camera() -> void:
	var room := rooms.rooms.size() * SeaRooms.WIDE / 2.0
	var x := clampf(rooms.at.x, -room + 4.4, room - 4.4) if room > 4.5 else rooms.at.x * 0.25
	var from := Vector3(x + _turn * 7.0, 4.1 + _tilt * 6.0, 9.4)
	var to := Vector3(x, 1.75, -0.6)
	if not _play.is_empty() or _busy > 0.0:  # a little nearer to what happens
		var stop: Dictionary = rooms.stops.get(_play.get("stop", rooms.near()), {})
		if not stop.is_empty():
			var near: Vector3 = stop.near
			to = Vector3(lerpf(near.x, rooms.at.x, 0.4), 1.35, near.z * 0.5)
			from = to + Vector3(_turn * 4.0 + 0.3, 2.9 + _tilt * 4.0, 7.2 if _play.get("kind", "") in ["hammock", "music", "feast"] else 6.0)
	eye = global_transform * from
	aim = global_transform * to


func marks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if _gone or not _play.is_empty() or _busy > 0.0:
		return out
	var near := rooms.near()
	var barrel := false
	for stop in rooms.stops:
		var one: Dictionary = rooms.stops[stop]
		if stop == near or absf(float(one.near.x) - rooms.at.x) > 6.5:
			continue
		if stop.begins_with("barrel"):  # one picture over all three
			if barrel or near.begins_with("barrel"):
				continue
			barrel = true
			one = rooms.stops.barrel2
		out.append({"kind": PICTURES.get(stop, stop), "at": global_transform * (one.near as Vector3 + Vector3(0, 0.45, 0)), "chosen": false})
	return out


# --- things done with one press ---

func _fly(node: Node3D, from: Vector3, to: Vector3, high: float, time: float, then: Callable) -> void:
	node.position = from
	var fly := node.create_tween()
	fly.tween_method(func(k: float) -> void:
		node.position = from.lerp(to, k) + Vector3.UP * sin(k * PI) * high
		node.rotation.x = k * 9.0, 0.0, 1.0, time)
	fly.tween_callback(then)


func _paint(color: Color) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	return look


## Something for the pot: a fish, a carrot, a tomato, something green.
func _food(which: int) -> Node3D:
	var node := MeshInstance3D.new()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if which == 0:
		node.mesh = SlideTheme.common()["Fish"]
		node.scale = Vector3.ONE * 1.5
		return node
	if which == 1:
		var carrot := CylinderMesh.new()
		carrot.top_radius = 0.02
		carrot.bottom_radius = 0.13
		carrot.height = 0.55
		carrot.radial_segments = 10
		carrot.material = _paint(Color("#ff8a2a"))
		node.mesh = carrot
		return node
	var ball := SphereMesh.new()
	ball.radius = 0.18
	ball.height = 0.36
	ball.radial_segments = 14
	ball.rings = 7
	ball.material = _paint(Color("#ee4636") if which == 2 else Color("#6fc244"))
	node.mesh = ball
	return node


func _throw_in() -> void:
	_busy = 0.75
	var food := _food(rooms.soup)
	add_child(food)
	captain().trick("wave")
	Sounds.play(self, "throw", -12.0)
	var pot := _spot("galley", "pot")
	_fly(food, captain().position + Vector3(0, 1.3, -0.3), pot, 1.1, 0.5, func() -> void:
		food.queue_free()
		Sounds.play(self, "plop", -4.0, randf_range(0.95, 1.1))
		Puff.burst(self, pot + Vector3(0, 0.1, 0), 14, 34.0, 3.2, BROTH[rooms.soup], 0.07, 0.8)
		if rooms.throw_in():
			_begin("soup", "feast"))


func _hop_pawn(who: int, from: int, to: int) -> void:
	var pawn: Node3D = _nodes["Pawn%d" % (who + 1)]
	var path: Array = SeaRooms.written("crew").path
	var hop := pawn.create_tween()
	for k in range(from + 1, to + 1):
		var one: Array = path[k % SeaRooms.FIELDS]
		var there := Vector3(float(one[0]) + 0.08 - 0.16 * who, one[1], one[2])
		hop.tween_property(pawn, "position", (there + Vector3(0, 0.28, 0)), 0.12)
		hop.tween_property(pawn, "position", there, 0.12)
		hop.tween_callback(Sounds.play.bind(self, "bubble_pop", -12.0, 1.0 + 0.05 * k))


func _dice(number: int) -> void:
	var dice: Node3D = _nodes.Dice
	var rest: Vector3 = _rest.Dice
	Sounds.play(self, "dice", -4.0, randf_range(0.95, 1.1))
	var end := Vector3(0, 0.5 * randf(), PI / 2.0) if number == 1 else Vector3(0, 0.5 * randf(), 0) if number == 2 else Vector3(PI / 2.0, 0, 0)
	var fall := dice.create_tween()
	fall.tween_method(func(k: float) -> void:
		dice.position = rest + Vector3.UP * absf(sin(k * PI * 2.0)) * 0.75 * (1.0 - k)
		dice.rotation = end + Vector3(TAU, 0, TAU) * (1.0 - k) * 2.0, 0.0, 1.0, 0.6)


## The player's turn, then the friend's at once.
func _roll() -> void:
	_busy = 3.1 if team.size() > 1 else 1.7
	_dice_round += 1
	var round_ := _dice_round
	captain().trick("hop")
	if team.size() > 1:
		var one := team[1]
		_wake(one)
		var there: Array = SeaRooms.written("crew").mate
		var place := {"at": rooms.deck.nearest(Vector2(rooms.middle(rooms.room_of("crew")) + float(there[0]), there[1])), "yaw": there[2], "room": rooms.room_of("crew")}
		_send(one, place)
		var path: PackedVector2Array = one.way
		if path.size() > 14:  # it hurries up
			one.at = path[path.size() - 14]
			one.way = path.slice(path.size() - 13)
		one.waits = 12.0
	var story := create_tween()
	for who in mini(2, team.size()):
		story.tween_callback(func() -> void:
			if round_ != _dice_round or rooms.winner() >= 0:
				return
			var from := rooms.pawns[who]
			var number := rooms.roll(who)
			_dice(number)
			_hop_pawn.bind(who, from, rooms.pawns[who]).call_deferred())
		story.tween_interval(1.5)
	story.tween_callback(_game_over)


func _game_over() -> void:
	var who := rooms.winner()
	if who < 0:
		return
	rooms.new_game()
	_busy = 2.6
	Sounds.play(self, "fanfare", -8.0)
	word.emit("SEA_WON" if who == 0 else "SEA_LOST", GOLD)
	_confetti(_spot("crew", "table") + Vector3(0, 1.4, 0))
	for i in mini(2, team.size()):
		(team[i].who as Penguin).trick("signature" if i == who else "wave")
	_pay("game", _spot("crew", "table") + Vector3(0, 1.4, 0))
	for i in 2:
		var pawn: Node3D = _nodes["Pawn%d" % (i + 1)]
		var home: Vector3 = _rest["Pawn%d" % (i + 1)]
		var back := pawn.create_tween()
		back.tween_interval(1.4)
		back.tween_property(pawn, "position", home, 0.4)


func _pay(what: String, at: Vector3) -> void:
	var count := rooms.treat(what)
	if count > 0:
		earned.emit(count, global_transform * at)


func _confetti(at: Vector3) -> void:
	for color: Color in [Color("#ff5f6d"), GOLD, Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, at, 12, 70.0, 4.0, color, 0.05, 1.3)


func _barrel(k: int) -> Vector3:
	var one: Array = SeaRooms.written("hold").lids[k - 1]
	return Vector3(rooms.middle(rooms.room_of("hold")) + float(one[0]), one[1], one[2])


## The barrel with somebody in it rocks and giggles.
func _hider(delta: float) -> void:
	_giggle -= delta
	var k := rooms.hides
	var lid: Node3D = _nodes.get("Lid%d" % k)
	if k > 0 and lid and _busy <= 0.0:
		var t := _giggle - 0.0
		var rest: Vector3 = _rest["Lid%d" % k]
		lid.position.y = rest.y + (0.10 * absf(sin(t * 14.0)) if t < 0.8 and t > 0.0 else 0.0)
		lid.rotation.z = 0.12 * sin(t * 14.0) if t < 0.8 and t > 0.0 else 0.0
		if _giggle <= 0.0:
			_giggle = randf_range(3.0, 5.0)
			if absf(_barrel(k).x - rooms.at.x) < 6.0:
				Sounds.play(self, "giggle", -9.0, randf_range(1.0, 1.15))
	elif _giggle <= 0.0:
		_giggle = 2.0


func _search(k: int) -> void:
	_busy = 1.1
	var lid: Node3D = _nodes["Lid%d" % k]
	var rest: Vector3 = _rest["Lid%d" % k]
	var found := rooms.search(k)
	var top := _barrel(k)
	Sounds.play(self, "creak", -10.0, 1.5)
	var open := lid.create_tween()
	open.tween_property(lid, "position", rest + Vector3(0.75 if found else 0.0, 0.5 if found else 0.45, -0.3), 0.18).set_ease(Tween.EASE_OUT)
	open.parallel().tween_property(lid, "rotation", Vector3(-0.9, 0, 0.3), 0.18)
	open.tween_interval(2.3 if found else 0.5)
	open.tween_property(lid, "position", rest, 0.2)
	open.parallel().tween_property(lid, "rotation", Vector3.ZERO, 0.2)
	open.tween_callback(Sounds.play.bind(self, "bubble_pop", -12.0, 0.7))
	if not found:
		Sounds.play(self, "poof", -9.0)
		Puff.burst(self, top + Vector3(0, 0.1, 0), 10, 40.0, 2.2, Color("#f2e6d4"), 0.08, 0.8)
		captain().trick("wobble")
		return
	_busy = 2.7
	_chick.show()
	_chick.rotation = Vector3.ZERO
	_chick.eyes = "happy"
	_chick.quack()
	Sounds.play(self, "success", -7.0)
	captain().trick("hop")
	var up := _chick.create_tween()
	up.tween_method(func(t: float) -> void:
		_chick.position = top + Vector3(0, -0.75 + 0.70 * smoothstep(0.0, 0.15, t) + absf(sin(t * TAU * 1.5)) * 0.45 * (1.0 - t), 0)
		_chick.rotation.y = 0.5 * sin(t * 14.0)
		_chick.wings = 0.6 + 0.4 * sin(t * 40.0), 0.0, 1.0, 2.0)
	up.tween_property(_chick, "position", top + Vector3(0, -1.1, 0), 0.2)
	up.tween_callback(_chick.hide)
	_confetti(top + Vector3(0, 1.0, 0))
	earned.emit(SeaRooms.TREAT, global_transform * (top + Vector3(0, 1.0, 0)))


# --- playing for a while ---

func _begin(stop: String, what := "") -> void:
	var kind := what if what != "" else stop
	if not LONG.has(kind):
		return
	_play = {"kind": kind, "stop": stop, "time": 0.0, "from": captain().position}
	_beat = 0
	captain().waddle = 0.0
	if kind in ["music", "hammock"]:
		for i in range(1, team.size()):  # everybody comes
			if kind == "music" and team[i].bed >= 0:
				_wake(team[i])


func _tick(every: float) -> bool:
	if float(_play.time) >= _beat * every:
		_beat += 1
		return true
	return false


func _leap(who: Node3D, from: Vector3, to: Vector3, t: float, high: float) -> void:
	who.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high


func _playing(delta: float) -> void:
	_play.time += delta
	var t: float = _play.time
	var long: float = LONG[_play.kind]
	var who := captain()
	var from: Vector3 = _play.from
	match _play.kind:
		"globe":
			if _beat == 0:
				_beat = 1
				Sounds.play(self, "globe", -4.0)
				who.trick("spin")
			var globe := _nodes.Globe
			globe.rotate_y(delta * 26.0 * (1.0 - smoothstep(0.2, 2.4, t)))
			if fmod(t, 0.25) < delta and t < 2.0:
				Puff.burst(self, rooms.stops.globe.near + Vector3(0, 0.2, 0), 4, 90.0, 2.6, [GOLD, Color("#7ae0ff"), Color("#8be36b")][randi() % 3], 0.05, 0.7)
			if _beat == 1 and t > 2.5:
				_beat = 2
				Sounds.play(self, "star_dust", -6.0)
				_confetti(rooms.stops.globe.near + Vector3(0, 0.6, 0))
				who.trick("hop")
				wished.emit()
		"bed":
			var bed := _spot("cabin", "bed")
			if t < 0.6:
				_leap(who, from, bed, smoothstep(0.0, 0.6, t), 1.2)
			elif t < long - 0.6:
				if who.stance != "lie":
					who.stance = "lie"
					who.eyes = "sleep"
					Sounds.play(self, "boing", -12.0, 0.8)
					Sounds.play(self, "coo", -8.0, 0.9)
				who.position = bed
				who.rotation.y = 0.0
				if fmod(t, 0.9) < delta:
					Puff.burst(self, bed + Vector3(0.1, 0.8, -0.6), 3, 14.0, 0.9, Color("#dff1ff"), 0.08, 1.4, Vector3.UP, 0.5)
			else:
				if who.stance == "lie":
					who.stance = "stand"
					who.eyes = "happy"
					Sounds.play(self, "rise", -8.0)
				_leap(who, bed, from, clampf((t - long + 0.6) / 0.55, 0.0, 1.0), 1.0)
			_dark = smoothstep(0.8, 1.8, t) * (1.0 - smoothstep(long - 1.6, long - 0.7, t))
		"hammock":
			var there := _bed(0) if not _taken(0) else _bed(2)
			var which := 0 if not _taken(0) else 2
			if t < 0.7:
				_leap(who, from, there, smoothstep(0.0, 0.7, t), 1.2)
			elif t < long - 0.7:
				if who.stance != "lie":
					who.stance = "lie"
					_swing[which] = 0.42
					Sounds.play(self, "creak", -9.0, 1.2)
				who.position = there + Vector3(0, 0.06, 0)
				who.rotation.y = PI / 2.0
				who.eyes = "happy" if t < 3.5 else "sleep"
				_swing[which] = maxf(float(_swing[which]), 0.24)
				if fmod(t, 1.0) < delta and t > 3.5:
					Puff.burst(self, there + Vector3(-0.7, 0.6, 0.3), 2, 12.0, 0.8, Color("#dff1ff"), 0.07, 1.2, Vector3.UP, 0.5)
			else:
				who.stance = "stand"
				who.eyes = "open"
				_leap(who, there, from, clampf((t - long + 0.7) / 0.6, 0.0, 1.0), 0.9)
		"music":
			if _beat == 0:
				Sounds.play(self, "music_box", -1.0)
				_beat = 1
			_nodes.Crank.rotate_x(delta * 5.0)
			_nodes.Dancer.rotate_y(delta * 3.0)
			if t > 0.9 * _beat and t < long - 1.0:
				_beat += 1
				for i in team.size():
					if team[i].bed < 0 and absf((team[i].at as Vector2).x - rooms.at.x) < 9.0:
						(team[i].who as Penguin).trick(["dance", "spin", "flap", "hop"][(_beat + i) % 4])
				Puff.burst(self, rooms.stops.music.near, 6, 60.0, 2.2, [GOLD, Color("#ff7ab0"), Color("#5fd0ff")][_beat % 3], 0.06, 1.2)
		"gold":
			var pile: Node3D = _nodes.Pile
			var top := pile.position + (pile.get_parent() as Node3D).position + Vector3(0, float(SeaRooms.written("hold").heights[int(str(pile.name).trim_prefix("Pile"))]) + 0.05, 0)
			if t < 0.7:
				who.rotation.y = -PI / 2.0 - 0.3
				_leap(who, from, top, smoothstep(0.0, 0.7, t), 1.9)
			elif t < long - 0.7:
				if _beat == 0:
					_beat = 1
					who.stance = "belly"
					who.eyes = "happy"
					Sounds.play(self, "gold_dive", -3.0)
					Puff.burst(self, top, 40, 70.0, 6.0, GOLD, 0.09, 1.2)
				who.position = top + Vector3(0.25 * sin(t * 5.0), 0.05 * absf(sin(t * 9.0)), 0.12 * cos(t * 5.0))
				who.rotation.y = -PI / 2.0 + 0.5 * sin(t * 4.0)
				if fmod(t, 0.45) < delta:
					Puff.burst(self, top, 8, 60.0, 4.0, GOLD, 0.08, 0.9)
					Sounds.play(self, "coin", -14.0, randf_range(0.9, 1.3))
			else:
				who.stance = "stand"
				who.eyes = "open"
				_leap(who, top, from, clampf((t - long + 0.7) / 0.6, 0.0, 1.0), 1.2)
		"feast":
			var pot := _spot("galley", "pot")
			if _beat == 0:
				_beat = 1
				Sounds.play(self, "soup", -3.0)
				word.emit("SEA_SOUP", Color("#ffb45c"))
			if fmod(t, 0.18) < delta and t < 2.0:
				Puff.burst(self, pot, 5, 40.0, 2.4, BROTH[randi() % 5], 0.08, 0.8)
			if t > 1.2 + 0.7 * (_beat - 1) and t < long - 0.8:
				_beat += 1
				Sounds.play(self, "munch", -7.0, randf_range(0.95, 1.2))
				for i in team.size():
					if team[i].bed < 0:
						(team[i].who as Penguin).trick("hop" if (i + _beat) % 2 else "flap")
						(team[i].who as Penguin).eyes = "happy"
	if t >= long:
		_end_play()


func _taken(bed: int) -> bool:
	for i in range(1, team.size()):
		if team[i].bed == bed:
			return true
	return false


func _end_play() -> void:
	var kind: String = _play.kind
	var who := captain()
	who.position = _play.from
	_play = {}
	_dark = 0.0
	who.stance = "stand"
	for one in team:
		if one.bed < 0:
			(one.who as Penguin).eyes = "open"
	_pay(kind, who.position + Vector3.UP * 1.6)
	if kind == "feast":
		Sounds.play(self, "power", -8.0)
		for one in team:
			if one.bed < 0:
				Puff.burst(self, (one.who as Node3D).position + Vector3.UP, 10, 80.0, 3.0, GOLD, 0.06, 0.9)
		fed.emit()


# --- the computer plays (tests) ---

func _robot() -> Vector2:
	if not _play.is_empty() or _busy > 0.0 or not rooms.path.is_empty() or _gone:
		return Vector2.ZERO
	for stop in rooms.stops:
		if stop in _robot_done or stop in ["up", "map"]:
			continue
		if rooms.near() != stop:
			if rooms.at.distance_to(rooms.stops[stop].at) < 0.3:
				_robot_done.append(stop)  # its neighbour is nearer
			rooms.go_to(rooms.stops[stop].at)
			return Vector2.ZERO
		if stop == "soup" and rooms.soup == SeaRooms.SOUP - 1 or stop == "game" and maxi(rooms.pawns[0], rooms.pawns[1]) >= 6 or not stop in ["soup", "game"]:
			_robot_done.append(stop)
		press(PICTURES.get(stop, stop))
		return Vector2.ZERO
	press("ladder")
	return Vector2.ZERO
