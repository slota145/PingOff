class_name HeroRobot
extends Node3D
## The picture of a robot of the heroes: one machine whose parts fold from an animal (shape 0) into a vehicle (shape 1). What a robot is made of and how it folds
## is said in robots/<id>.gd; the rules are in hero_body.gd (robot, machine).

## A sound it makes by itself.
signal noise(clip: String)

## Seconds from one shape to the other.
const CHANGE := 0.85

static var _metal: StandardMaterial3D

var shape := 0.0
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Vector3] = {}
var _time := 0.0


static func make(id: String) -> HeroRobot:
	var out := (load("res://scripts/world/hero/robots/%s.gd" % id) as GDScript).new() as HeroRobot
	out.build()
	return out


static func metal() -> StandardMaterial3D:
	if _metal == null:
		_metal = StandardMaterial3D.new()
		_metal.vertex_color_use_as_albedo = true
		_metal.metallic = 0.05
		_metal.metallic_specular = 0.6
		_metal.roughness = 0.38
	return _metal


func build() -> void:
	pass


## Takes the parts of a model; above = {part: the part it hangs on}.
func _take(id: String, above: Dictionary) -> void:
	var model := CityKit.make(id)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_parts[str(part.name)] = part
		_rest[str(part.name)] = part.position
		_shine(part)
	for name in _parts:
		var part := _parts[name]
		part.get_parent().remove_child(part)
		part.owner = null
	for name in _parts:
		if above.has(name):
			_parts[above[name]].add_child(_parts[name])
		else:
			add_child(_parts[name])
	for name: String in above:  # from now on the places count from the part it hangs on
		_parts[name].set_meta("from", _rest[above[name]])
	for name: String in above:
		_rest[name] -= _parts[name].get_meta("from")
	for name in _parts:
		_parts[name].position = _rest[name]
	model.queue_free()


func _shine(part: MeshInstance3D) -> void:
	for i in part.mesh.get_surface_count():
		var look := part.mesh.surface_get_material(i) as StandardMaterial3D
		if look and look.resource_name != "paint_glow":
			part.mesh.surface_set_material(i, metal())


## How far a part is on its way: it starts at a and is there at b.
func _k(a: float, b: float) -> float:
	return smoothstep(a, b, shape)


## Puts a part k of the way from the animal (moved, turned) to its place in the vehicle.
func _fold(name: String, k: float, moved: Vector3, turned: Vector3, size := 1.0) -> void:
	_parts[name].transform = Transform3D(Basis.from_euler(turned * (1.0 - k)).scaled_local(Vector3.ONE * lerpf(size, 1.0, k)), _rest[name] + moved * (1.0 - k))


## The same with a place of its own in the axes of the robot; bow = a way round on the way.
func _place(name: String, k: float, at: Vector3, turned: Vector3, size := 1.0, bow := Vector3.ZERO) -> void:
	_parts[name].transform = Transform3D(Basis.from_euler(turned * (1.0 - k)).scaled_local(Vector3.ONE * lerpf(size, 1.0, k)), at.lerp(_rest[name], k) + bow * sin(PI * k))


## As it looks when nobody sits in it; hanging = in the air.
func pose(k: float, _hanging := false) -> void:
	shape = k


## It has been put somewhere else: nothing trails behind.
func fresh() -> void:
	pass


func show_at(delta: float, _body: HeroBody) -> void:
	_time += delta


## It comes down hard.
func land(_hard: float) -> void:
	pass


## A roll in the air, if it can.
func twirl() -> void:
	pass


## In which shape it goes home.
func leaves_as() -> float:
	return 1.0


## Somebody fires from it.
func fire() -> void:
	pass


## Where the pilot sits and where a passenger sits (in the axes of the robot), and how big the pilot is there; Vector3.INF = not to be seen.
func pilot() -> Vector3:
	return Vector3.INF


func passenger() -> Vector3:
	return Vector3(0, 1, 0)
