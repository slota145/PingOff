class_name Place
extends Node3D
## One place of the big island: an islet with an attraction. The model and the map come from tools/blender/lands/<id>.py, and
## scripts/world/places/<id>.gd extends this class: see lighthouse.gd for the pattern. Overridden:
##   _build()              once, when the model is there: look for parts, start things
##   _live(delta)          every frame while the player can see the place: lamps, water, smoke
##   _play(who, hurry)     appends steps for one penguin to who.steps (it already stands near); has to end with leave(who, x, z)
##   _tapped()             the player's finger: something happens at once; by default a wobble of nothing, only a sound
## While a penguin plays, who.toy is the id of the place; when it is called away in the middle (the player takes it, an egg), stop()
## clears its steps and who.toy at once: check users() every frame instead of counting who came and went.
## Local coordinates everywhere: x right, z towards the camera, metres round the middle of the place.

## How many can play at once, how many come when the player taps, and how long it rests (seconds) before the next ones come alone.
var seats := 2
var guests := 2
var rest := 14.0
## Height of the tallest thing in metres: above 3 m the camera steps back a little.
var tall := 2.5

var id := ""
var enclosure: Enclosure
var map: BayMap
## In front, where a penguin stands when the player looks after it.
var care_spot := Vector3.ZERO
var seen := true
var _data: Dictionary
var _model: Node3D
var _waiting := 0.0
var _loops: Dictionary[AudioStreamPlayer, float] = {}
var _time := 0.0
## Parts that may cast shadows, and those that do now.
var _shady: Array[MeshInstance3D] = []
var _casting: Array[MeshInstance3D] = []


static func make(what: String, bay: Enclosure) -> Place:
	var place: Place = (load("res://scripts/world/places/%s.gd" % what) as GDScript).new()
	place.id = what
	place.name = what
	place.enclosure = bay
	place.position = Catalog.place_middle(what)
	place._data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/places/%s.json" % what))
	place.map = BayMap.new(0, place._data, place.position)
	place.care_spot = place.map.banks[0][0]
	return place


func _ready() -> void:
	_model = (load("res://assets/models/places/%s.glb" % id) as PackedScene).instantiate()
	paint(_model)
	add_child(_model)
	_build()
	for mesh: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		if mesh.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_shady.append(mesh)


## Colours painted on the points of the model show only when the material is told so.
static func paint(model: Node) -> void:
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
		for i in mesh.mesh.get_surface_count():
			var look := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			if look and (look.resource_name.begins_with("paint") or look.resource_name.begins_with("island")):
				look.vertex_color_use_as_albedo = true


func _process(delta: float) -> void:
	_waiting = maxf(0.0, _waiting - delta)
	var far := position.distance_to(enclosure.looking_at())
	seen = far < 17.0
	_model.visible = far < 30.0
	if (far < 11.5) == _casting.is_empty():  # shadows cost a second drawing: only for the land in the middle
		_shade(far < 11.5)
	for player in _loops:
		player.volume_db = _loops[player] - maxf(0.0, far - 7.0) * 3.0
		player.stream_paused = far > 20.0
	if seen:
		_time += delta
		_live(delta)


func _build() -> void:
	pass


func _shade(on: bool) -> void:
	if not on:
		for mesh in _casting:
			if is_instance_valid(mesh):
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_casting.clear()
		return
	for mesh in _shady:
		if is_instance_valid(mesh):
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			_casting.append(mesh)


func _live(_delta: float) -> void:
	pass


func _play(_who: Resident, _hurry: bool) -> void:
	pass


func _tapped() -> void:
	pass


# --- for the scripts of the places ---

## A moving part of the model (part() in the Blender script).
func node(what: String) -> Node3D:
	return _model.find_child(what, true, false) as Node3D


## A point set by mark() in the Blender script, in the world.
func point(what: String) -> Vector3:
	var at: Array = _data.points[what]
	return position + Vector3(at[0], at[1], at[2])


## So high above the snow, in the world.
func spot(x: float, z: float, up := 0.0) -> Vector3:
	var at := position + Vector3(x, 0, z)
	at.y = map.height_at(at) + up
	return at


## A quiet endless sound that fades away with the distance; start it with play().
func loop(clip: String, volume_db := -10.0) -> AudioStreamPlayer:
	var player := Sounds.loop(self, clip, volume_db)
	_loops[player] = volume_db
	return player


## A short sound, only when the player is here.
func sound(clip: String, volume_db := -6.0, pitch := 1.0) -> void:
	if seen:
		Sounds.play(self, clip, volume_db, pitch)


## Drops, snow, sparks or confetti; at = in the world. See Puff.burst().
func puff(at: Vector3, amount: int, spread := 40.0, speed := 3.4, color := Color("#dff8ff"), size := 0.05, time := 0.8, way := Vector3.UP, fall := -9.0) -> void:
	if seen:
		Puff.burst(enclosure, at, amount, spread, speed, color, size, time, way, fall)


## Those playing here now, or on the way.
func users() -> Array[Resident]:
	return enclosure.residents.filter(func(who: Resident) -> bool: return who.toy == id)


## Step: from now on it is in the attraction, nobody touches it and it may leave the snow.
func enter(who: Resident) -> void:
	who.steps.append({"call": func() -> void: who.away = true})


## Step: walk over the snow of this place to a point.
func walk(who: Resident, x: float, z: float, speed := 1.2) -> void:
	var to := {"way": PackedVector3Array(), "speed": speed}
	who.steps.append({"call": func() -> void: to.way = map.way(who.position, map.free_near(spot(x, z)))})
	who.steps.append(to)


## Step: a jump to a point in the world.
func leap(who: Resident, to: Vector3, high := 0.7, time := 0.55) -> void:
	who.steps.append({"jump": to, "high": high, "time": time})


## Step: sits in something that moves: follows this node with an offset (in its own directions), turned with it. until(time) -> true
## ends the ride. yaw = which way it looks, compared with the node. upright = only turns round, does not lean.
func ride(who: Resident, seat: Node3D, offset: Vector3, until: Callable, yaw := 0.0, upright := true) -> void:
	var from := {"at": Vector3.ZERO, "yaw": 0.0}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if time <= delta * 1.5:
			from.at = who.position
			from.yaw = who.rotation.y
		var there := seat.global_transform
		var turned := there.basis.orthonormalized()
		var t := clampf(time / 0.45, 0.0, 1.0)
		who.position = (from.at as Vector3).lerp(there.origin + turned * offset, t) + Vector3.UP * sin(t * PI) * 0.5
		var goal := turned * Basis(Vector3.UP, yaw)
		if upright:
			who.rotation = Vector3(0, lerp_angle(from.yaw, atan2(goal.z.x, goal.z.z), t), 0)
		else:
			who.basis = Basis(Quaternion(Basis(Vector3.UP, float(from.yaw))).slerp(goal.get_rotation_quaternion(), t))
		who.eyes = "happy"
		return until.call(time)})


## The last steps: down to the snow at this point, free again, and a proud trick.
func leave(who: Resident, x: float, z: float, trick := "") -> void:
	who.steps.append({"call": func() -> void: who.rotation = Vector3(0, who.rotation.y, 0)})
	leap(who, map.free_near(spot(x, z)))
	who.steps.append({"call": func() -> void:
		who.toy = ""
		who.away = false
		_waiting = rest})
	who.steps.append({"trick": trick if trick != "" else ["wave", "flop", "hop", "flap"].pick_random()})


# --- called by the enclosure ---

## Whether a bored penguin may come now.
func tempting() -> bool:
	return _waiting <= 0.0 and users().size() < seats


## In a hurry (the player is waiting) it flies here in one great leap.
func invite(who: Resident, hurry := false) -> void:
	who.toy = id
	if hurry:
		var to := map.free_near(care_spot + Vector3(randf_range(-1.5, 1.5), 0, randf_range(-0.6, 0.6)))
		var far := who.position.distance_to(to)
		if far > 5.0:
			who.steps.append({"jump": to, "high": minf(0.8 + far * 0.16, 4.5), "time": minf(0.55 + far * 0.035, 1.5)})
	_play(who, hurry)


func hit(camera: Camera3D, at: Vector2) -> bool:
	if not seen:
		return false
	var middle := spot(_data.tap[0], _data.tap[1])
	middle.y = float(_data.tap[2])
	var centre := camera.unproject_position(middle)
	return centre.distance_to(at) < camera.unproject_position(middle + camera.global_basis.x * float(_data.tap[3])).distance_to(centre)


## The player's finger.
func play() -> void:
	Sounds.play(self, "click", -4.0)
	_tapped()
	for who in users():
		if not who.away:
			who.stop()
			invite(who, true)
	var room := seats - users().size()
	var free := enclosure.residents.filter(func(who: Resident) -> bool: return not who.away and not who.held and who.toy == "")
	free.sort_custom(func(a: Resident, b: Resident) -> bool:
		return a.position.distance_squared_to(position) < b.position.distance_squared_to(position))
	for who: Resident in free.slice(0, mini(room, guests)):
		who.stop()
		who.quack()
		invite(who, true)


## The way from the middle of the islet to the bridge on this side.
## The way to a neighbour (or to the bay) begins here.
func gate(to: String) -> Vector3:
	return spot(_data.gates[to][0], _data.gates[to][1])


func gates() -> Array:
	return _data.gates.keys()


func shore() -> PackedByteArray:
	return Marshalls.base64_to_raw(_data.shore)
