class_name Pet
extends Node3D
## An animal friend from an egg. It lives in the bay on its own, answers a tap, and penguins notice it. Every animal has its own script
## (scripts/world/pets/<id>.gd: setup, live, play) and model (assets/models/pets/<id>.glb, tools/blender/pets_*.py).

var id := ""
var enclosure: Enclosure
var model: Node3D
## Touch area in metres.
var radius := 0.45
var tall := 0.6
## Far from the camera: only time goes by.
var unseen := false
## Lives in the water: the land rules (making room for the egg and the care) are not for it.
var swimmer := false
var time := randf() * 10.0
var _way := PackedVector3Array()
var _index := 0
var _speed := 1.0
var _leap: Tween


static func make(what: String, bay: Enclosure) -> Pet:
	var path := "res://scripts/world/pets/%s.gd" % what
	var pet: Pet = (load(path) as GDScript).new() if ResourceLoader.exists(path) else Pet.new()
	pet.id = what
	pet.enclosure = bay
	return pet


func _ready() -> void:
	var file := "res://assets/models/pets/%s.glb" % id
	if ResourceLoader.exists(file):
		model = (load(file) as PackedScene).instantiate()
	else:
		model = Node3D.new()
	add_child(model)
	setup()


func _process(delta: float) -> void:
	time += delta
	unseen = global_position.distance_to(enclosure.looking_at()) > 19.0
	if leaping():
		return
	if not swimmer:
		var egg := enclosure.egg
		if egg.active and egg.blocks(position):
			leap(egg.aside(position))
			return
		if enclosure.care.who and enclosure.care.who.position.distance_to(position) < 1.8:
			var aside := position
			for i in 8:  # really away, not next to it again
				aside = enclosure.map.free_near(enclosure.map.random_place(enclosure.map.land_at(position)))
				if aside.distance_to(enclosure.care.who.position) > 2.2:
					break
			leap(aside)
			return
	live(delta)


# --- every animal has its own ---

## Finds the parts of the model, takes a place in the bay.
func setup() -> void:
	position = enclosure.map.random_place(randi() % 2)


## One frame of its life. Skip the small movements when unseen.
func live(_delta: float) -> void:
	pass


## Tapped: its trick.
func play() -> void:
	pass


# --- help for all ---

func poke() -> void:
	hearts(3)
	if ResourceLoader.exists("res://assets/sounds/pet_%s.ogg" % id):  # its voice (the turtle is a silent type)
		Sounds.play(self, "pet_" + id, -7.0, randf_range(0.94, 1.08))
	play()


func hearts(count: int) -> void:
	for i in count:
		var heart := Sprite3D.new()
		heart.texture = MenuBay.HEART
		heart.pixel_size = 0.0022
		heart.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		heart.position = position + Vector3(randf_range(-0.3, 0.3), tall, 0.2)
		enclosure.add_child(heart)
		var up := heart.create_tween().set_parallel()
		up.tween_property(heart, "position:y", heart.position.y + randf_range(0.6, 1.0), 1.0).set_delay(0.12 * i)
		up.tween_property(heart, "modulate:a", 0.0, 0.5).set_delay(0.6 + 0.12 * i)
		up.chain().tween_callback(heart.queue_free)


## Starts walking there over the snow (round everything that stands in the way).
func go(to: Vector3, speed: float) -> void:
	walk(enclosure.map.way(position, to), speed)


func walk(way: PackedVector3Array, speed: float) -> void:
	_way = way
	_index = 0
	_speed = speed


func going() -> bool:
	return _index < _way.size()


## Goes on along the way, turning smoothly; returns the metres made in this frame.
func step(delta: float) -> float:
	if not going():
		return 0.0
	var to := _way[_index] - position
	var move := minf(to.length(), _speed * delta)
	if to.length() < 0.03:
		_index += 1
		return 0.0
	if Vector2(to.x, to.z).length() > 0.01:
		rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), 1.0 - exp(-8.0 * delta))
	position += to.normalized() * move
	return move


func leaping() -> bool:
	return _leap != null and _leap.is_running()


## A great jump to another place.
func leap(to: Vector3, seconds := 0.8) -> void:
	_way = PackedVector3Array()
	var from := position
	var high := 0.5 + from.distance_to(to) * 0.22
	rotation.y = atan2(to.x - from.x, to.z - from.z)
	_leap = create_tween()
	_leap.tween_method(func(t: float) -> void: position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high, 0.0, 1.0, seconds)


## Fresh from an egg: jumps from there to where it wants to live.
func arrive(from: Vector3) -> void:
	var home := position
	position = from
	leap(home, 1.1)


func hit(camera: Camera3D, point: Vector2) -> bool:
	var middle := global_position + Vector3(0, tall / 2.0, 0)
	if not visible or camera.is_position_behind(middle):
		return false
	var centre := camera.unproject_position(middle)
	var wide := maxf(30.0, centre.distance_to(camera.unproject_position(middle + camera.global_basis.x * radius)))
	var high := maxf(30.0, centre.distance_to(camera.unproject_position(middle + Vector3(0, tall / 2.0 + 0.1, 0))))
	return Vector2((point.x - centre.x) / wide, (point.y - centre.y) / high).length() <= 1.0
