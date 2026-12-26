class_name Penguin
extends Node3D
## A penguin that breathes, blinks, looks around and does tricks. Moves the parts of any model made by
## tools/blender/penguins.py; every species has the same part names.

signal tapped

const MODEL := "res://assets/models/penguin_%s.glb"
const TRICKS: Array[String] = ["hop", "flap", "spin", "wobble", "flop"]

## Which model: kaniek, emperor, rockhopper or chick.
@export var species := "kaniek"
## Voice height: small penguins squeak.
@export var pitch := 1.0
## Height of the middle and radius of the touch area, in metres.
@export var touch_height := 0.7
@export var touch_radius := 0.6
## Does small tricks when nobody touches it.
@export var playful := true

var busy := false
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Transform3D] = {}
var _pose: Node3D
var _time := randf() * 10.0
var _next_blink := randf_range(0.5, 3.0)
var _blink := 0.0
var _next_look := 0.5
var _look := Vector2.ZERO
var _look_goal := Vector2.ZERO
var _next_trick := randf_range(4.0, 9.0)
## Wing lift 0..1, beak opening 0..1 (tweened by tricks).
var wings := 0.0
var beak := 0.0
var _tween: Tween


func _ready() -> void:
	_pose = Node3D.new()
	add_child(_pose)
	var model: Node3D = (load(MODEL % species) as PackedScene).instantiate()
	_pose.add_child(model)
	for part: String in ["Body", "Head", "EyeL", "EyeR", "Jaw", "WingL", "WingR", "FootL", "FootR"]:
		var node := model.find_child(part, true, false) as Node3D
		_parts[part] = node
		_rest[part] = node.transform


func _process(delta: float) -> void:
	_time += delta
	_next_blink -= delta
	if _next_blink <= 0.0:
		_next_blink = randf_range(1.5, 4.5)
		_blink = 1.0
	_blink = maxf(0.0, _blink - delta * 7.0)
	_next_look -= delta
	if _next_look <= 0.0:
		_next_look = randf_range(1.0, 3.5)
		_look_goal = Vector2(randf_range(-0.5, 0.5), randf_range(-0.16, 0.16))
	_look = _look.lerp(Vector2.ZERO if busy else _look_goal, 1.0 - exp(-6.0 * delta))
	if playful and not busy:
		_next_trick -= delta
		if _next_trick <= 0.0:
			trick(TRICKS[randi() % 4])  # flopping over is kept for taps
	_apply()


func _apply() -> void:
	var breath := sin(_time * 2.4)
	_part("Body", Basis.from_scale(Vector3(1.0 + breath * 0.012, 1.0 - breath * 0.008, 1.0 + breath * 0.012)))
	_part("Head", Basis.from_euler(Vector3(-_look.y, _look.x, sin(_time * 1.3) * 0.04)), Vector3(0, breath * 0.006, 0))
	var open := 1.0 - sin(_blink * PI) * 0.92
	for eye: String in ["EyeL", "EyeR"]:
		_part(eye, Basis.from_scale(Vector3(1.0, open, 1.0)))
	_part("Jaw", Basis.from_euler(Vector3(beak * 0.55, 0, 0)))
	var idle := 0.05 * sin(_time * 1.7)
	_part("WingL", Basis.from_euler(Vector3(0, 0, -wings * 1.9 - idle)))
	_part("WingR", Basis.from_euler(Vector3(0, 0, wings * 1.9 + idle)))


func _part(part: String, turn: Basis, move := Vector3.ZERO) -> void:
	var rest: Transform3D = _rest[part]
	_parts[part].transform = Transform3D(turn * rest.basis, rest.origin + move)


## Does a trick by name; a new one cuts the previous off.
func trick(what: String) -> void:
	if _tween:
		_tween.kill()
	busy = true
	_pose.transform = Transform3D.IDENTITY
	wings = 0.0
	beak = 0.0
	_next_trick = randf_range(5.0, 11.0)
	_tween = create_tween()
	match what:
		"hop":
			for i in 2:
				_squash(0.86, 0.10)
				_tween.tween_property(_pose, "position:y", 0.38, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
				_tween.parallel().tween_property(self, "wings", 0.9, 0.12)
				_tween.parallel().tween_property(_pose, "scale", Vector3(0.94, 1.08, 0.94), 0.12)
				_tween.tween_property(_pose, "position:y", 0.0, 0.15).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				_tween.parallel().tween_property(self, "wings", 0.1, 0.15)
			_squash(0.84, 0.07)
		"flap":
			for i in 5:
				_tween.tween_property(self, "wings", 1.0, 0.08)
				_tween.tween_property(self, "wings", 0.25, 0.08)
		"spin":
			_squash(0.9, 0.1)
			_tween.tween_property(_pose, "rotation:y", TAU, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(self, "wings", 0.7, 0.2)
		"wobble":
			for angle: float in [0.22, -0.22, 0.16, -0.10]:
				_tween.tween_property(_pose, "rotation:z", angle, 0.16).set_trans(Tween.TRANS_SINE)
		"flop":  # falls on its back, waves its wings, gets up
			_tween.tween_property(_pose, "rotation:x", -1.45, 0.38).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(_pose, "position", Vector3(0, touch_radius * 0.75, 0), 0.3)
			_tween.parallel().tween_property(self, "wings", 1.0, 0.2)
			for i in 3:
				_tween.tween_property(self, "wings", 0.5, 0.13)
				_tween.tween_property(self, "wings", 1.0, 0.13)
			_tween.tween_property(_pose, "rotation:x", 0.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			_tween.parallel().tween_property(_pose, "position", Vector3.ZERO, 0.3)
	_tween.tween_property(_pose, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	_tween.parallel().tween_property(self, "wings", 0.0, 0.2)
	_tween.tween_callback(_rested)


func _rested() -> void:
	_pose.transform = Transform3D.IDENTITY
	busy = false


func _squash(height: float, time: float) -> void:
	var wide := 1.0 + (1.0 - height) * 0.6
	_tween.tween_property(_pose, "scale", Vector3(wide, height, wide), time)


## Touched by the player: a quack, a trick and a few hearts.
func poke() -> void:
	trick(TRICKS[randi() % TRICKS.size()])
	quack()
	tapped.emit()


func quack() -> void:
	Sounds.play(self, "quack", -4.0, pitch * randf_range(0.93, 1.08))
	var mouth := create_tween()
	for i in 2:
		mouth.tween_property(self, "beak", 1.0, 0.06)
		mouth.tween_property(self, "beak", 0.0, 0.12)


## Whether a touch at this point of the screen hits the penguin.
func hit(camera: Camera3D, point: Vector2) -> bool:
	var middle := global_position + Vector3(0, touch_height, 0)
	if camera.is_position_behind(middle):
		return false
	var centre := camera.unproject_position(middle)
	var edge := camera.unproject_position(middle + camera.global_basis.x * touch_radius)
	var tall := camera.unproject_position(middle + Vector3(0, touch_height, 0))
	var offset := point - centre
	return Vector2(offset.x / centre.distance_to(edge), offset.y / centre.distance_to(tall)).length() <= 1.0
