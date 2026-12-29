class_name KartGhost
extends Node3D
## The player's own best drive on a track, as a see-through kart that drives it again. Every track has a file of its own beside the saved game.

static var where_ := "user://kart_ghost_%s.dat"  # tests have their own
const STEP := 0.1
const LONGEST := 400.0
const SEEN := 0.66

var track := ""
## Seconds of the whole drive, 0 = none yet.
var time := 0.0
var _way := PackedVector4Array()  # where, and to where it looks (radians)
var _next: PackedVector4Array = PackedVector4Array()
var _shape: Node3D
var _film: StandardMaterial3D


static func there(id: String) -> bool:
	return FileAccess.file_exists(where_ % id)


func set_up(id: String) -> void:
	track = id
	var data := _read(where_ % id)
	if data.is_empty():
		return
	time = data.time
	_way = data.way
	if not Save.kart.ghost:
		return
	_film = StandardMaterial3D.new()
	_film.albedo_color = Color(0.28, 0.66, 1.0, SEEN)
	_film.emission_enabled = true
	_film.emission = Color(0.05, 0.30, 0.62)
	_film.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
	_film.roughness = 0.9
	_shape = Node3D.new()
	add_child(_shape)
	var car := KartCar.make(data.car)
	car.rich = false
	_shape.add_child(car)
	var penguin := Slide._penguin(data.species)
	var shape: Dictionary = Penguin.SHAPES[data.species]
	penguin.scale = Vector3.ONE * clampf(KartActor.TALL / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
	car.seat().add_child(penguin)
	for part: GeometryInstance3D in _shape.find_children("*", "GeometryInstance3D", true, false):
		part.material_override = _film
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shape.hide()


## Whatever is wrong with the file: then there is no ghost.
static func _read(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var from := FileAccess.open(file, FileAccess.READ)
	if from == null or from.get_length() < 8:
		return {}
	var data: Variant = from.get_var()
	if not data is Dictionary or not data.get("way") is PackedVector4Array or not data.get("time") is float or not data.get("car") is String or not data.get("species") is String:
		return {}
	if (data.way as PackedVector4Array).size() < 2 or not Penguin.SHAPES.has(data.species) or not data.car in KartCar.IDS:
		return {}
	return data


## One moment of the race: what the player does is noted, the ghost is shown where it was at this time.
func go(now: float, actor: Node3D, from: Vector3) -> void:
	if now >= _next.size() * STEP and now < LONGEST:
		var to := actor.global_basis.z
		var one := Vector4(actor.global_position.x, actor.global_position.y, actor.global_position.z, atan2(to.x, to.z))
		while _next.size() * STEP <= now:
			_next.append(one)
	if _shape == null:
		return
	var at := now / STEP
	var i := int(at)
	_shape.visible = i + 1 < _way.size()
	if not _shape.visible:
		return
	var a := _way[i]
	var b := _way[i + 1]
	var t := at - i
	_shape.position = Vector3(a.x, a.y, a.z).lerp(Vector3(b.x, b.y, b.z), t)
	_shape.rotation.y = lerp_angle(a.w, b.w, t)
	(_shape.get_child(0) as KartCar).speed = Vector3(a.x, a.y, a.z).distance_to(Vector3(b.x, b.y, b.z)) / STEP
	# never a wall in front of the camera
	_film.albedo_color.a = SEEN * clampf((_shape.position.distance_to(from) - 3.0) / 5.0, 0.0, 1.0)


func where() -> Vector3:
	return _shape.position if _shape and _shape.visible else Vector3.INF


func away() -> void:
	if _shape:
		_shape.hide()


## The end of a race. True when it was quicker than the ghost, which is then the new one.
func done(took: float, species: String, car: String) -> bool:
	if took <= 1.0 or _next.size() < 5 or (time > 0.0 and took >= time):
		return false
	var beaten := time > 0.0
	var to := FileAccess.open(where_ % track, FileAccess.WRITE)
	if to:
		to.store_var({"time": took, "way": _next, "car": car, "species": species})
		to.close()
	return beaten
