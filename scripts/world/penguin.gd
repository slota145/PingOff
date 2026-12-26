class_name Penguin
extends Node3D
## A penguin that breathes, blinks, looks around and does tricks. Moves the parts of any model made by
## tools/blender/penguins.py; every species has the same part names.

signal tapped

const MODEL := "res://assets/models/penguin_%s.glb"
## Sizes from tools/blender/penguins.py: body radius, half height and pear, head radius, height of the head's middle.
const SHAPES := {
	"kaniek": {"body": Vector3(0.50, 0.46, 0.27), "head": 0.44, "head_z": 1.01, "back": Color("#3b3d4b"), "belly": Color("#fdf6ea")},
	"emperor": {"body": Vector3(0.47, 0.68, 0.20), "head": 0.33, "head_z": 1.42, "back": Color("#2c2e3a"), "belly": Color("#fff6e2")},
	"rockhopper": {"body": Vector3(0.38, 0.43, 0.22), "head": 0.33, "head_z": 0.93, "back": Color("#3a4152"), "belly": Color("#fdf6ea")},
	"chick": {"body": Vector3(0.36, 0.32, 0.22), "head": 0.33, "head_z": 0.70, "back": Color("#a9b2c0"), "belly": Color("#e3e6ea")},
}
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

## How the body is held: stand, belly, swim, float or nap.
var stance := "stand"
## open, happy (laughing arcs) or sleep.
var eyes := "open"
## 0..1: how much the feet and the whole body waddle; the phase moves with the way walked.
var waddle := 0.0
var walked := 0.0
## Extra lean of the whole body: x forward, y to the side (a slope, a caress).
var lean := Vector2.ZERO
## Where to look while busy with something, instead of looking around.
var watch := Vector2.INF

var busy := false
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Transform3D] = {}
var _pose: Node3D
var _stance: Node3D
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
	_stance = Node3D.new()
	add_child(_stance)
	_stance.add_child(_pose)
	var model: Node3D = (load(MODEL % species) as PackedScene).instantiate()
	_pose.add_child(model)
	for part: String in ["Body", "Head", "EyeL", "EyeR", "HappyL", "HappyR", "Jaw", "WingL", "WingR", "FootL", "FootR"]:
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
	var goal := _look_goal
	if watch != Vector2.INF:
		goal = watch
	elif busy or stance == "nap":
		goal = Vector2.ZERO
	_look = _look.lerp(goal, 1.0 - exp(-6.0 * delta))
	if playful and not busy:
		_next_trick -= delta
		if _next_trick <= 0.0:
			trick(TRICKS[randi() % 4])  # flopping over is kept for taps
	_hold(delta)
	_apply()


## Moves the whole body smoothly into the current stance.
func _hold(delta: float) -> void:
	var body: Vector3 = SHAPES[species]["body"]
	var turn := Vector3(lean.x, 0, -lean.y)
	var move := Vector3.ZERO
	match stance:
		"belly":
			turn.x += 1.36
			move = Vector3(0, body.x * 0.90, -body.y)
		"swim":
			turn.x += 1.15
			move = Vector3(0, body.x * 0.35 + sin(_time * 3.0) * 0.03, -body.y)
		"float":
			turn += Vector3(-1.30, 0, sin(_time * 0.9) * 0.10)
			move = Vector3(0, body.x * 0.28 + sin(_time * 1.8) * 0.04, body.y)
		"nap":
			turn += Vector3(0.10, 0, sin(_time * 0.8) * 0.05 + 0.10)
			move.y = -0.06
	turn.z += sin(walked * 6.5) * 0.13 * waddle
	move.y += absf(sin(walked * 6.5)) * 0.045 * waddle
	var quick := 1.0 - exp(-10.0 * delta)
	_stance.quaternion = _stance.quaternion.slerp(Quaternion.from_euler(turn), quick)
	_stance.position = _stance.position.lerp(move, quick)


func _apply() -> void:
	var breath := sin(_time * 2.4)
	_part("Body", Basis.from_scale(Vector3(1.0 + breath * 0.012, 1.0 - breath * 0.008, 1.0 + breath * 0.012)))
	_part("Head", Basis.from_euler(Vector3(-_look.y + (0.22 if stance == "nap" else -0.7 if stance in ["belly", "swim"] else 0.0), _look.x, sin(_time * 1.3) * 0.04)), Vector3(0, breath * 0.006, 0))
	var open := 1.0 - sin(_blink * PI) * 0.92
	for side: String in ["L", "R"]:
		_parts["Eye" + side].visible = eyes == "open"
		_parts["Happy" + side].visible = eyes != "open"
		_part("Eye" + side, Basis.from_scale(Vector3(1.0, open, 1.0)))
		_part("Happy" + side, Basis(Vector3.BACK, PI) if eyes == "sleep" else Basis.IDENTITY)
		var phase := walked * 6.5 + (PI if side == "L" else 0.0)
		_part("Foot" + side, Basis.from_euler(Vector3(-0.5 * maxf(0.0, sin(phase)) * waddle, 0, 0)),
			Vector3(0, maxf(0.0, sin(phase)) * 0.07, cos(phase) * 0.09) * waddle)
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
		"shake":  # water flies everywhere
			for i in 7:
				_tween.tween_property(_pose, "rotation:y", 0.38 if i % 2 == 0 else -0.38, 0.07)
				_tween.parallel().tween_property(self, "wings", 0.7 if i % 2 == 0 else 0.35, 0.07)
			_tween.tween_property(_pose, "rotation:y", 0.0, 0.08)
		"dance":
			for i in 8:
				var side := 1.0 if i % 2 == 0 else -1.0
				_tween.tween_property(_pose, "rotation:z", 0.20 * side, 0.20).set_trans(Tween.TRANS_SINE)
				_tween.parallel().tween_property(_pose, "position:y", 0.10, 0.10)
				_tween.parallel().tween_property(self, "wings", 0.85 if side > 0 else 0.3, 0.18)
				_tween.tween_property(_pose, "position:y", 0.0, 0.10)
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
	Sounds.play(self, ["quack_1", "quack_2"].pick_random(), -4.0, pitch * randf_range(0.93, 1.08))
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


## Where a ray from the camera meets the body or the head: {part, at, out} in the space of that part; empty = missed.
func touch_point(from: Vector3, direction: Vector3) -> Dictionary:
	var shape: Dictionary = SHAPES[species]
	var body: Vector3 = shape["body"]
	var head: float = shape["head"]
	var best := {}
	var nearest := INF
	for part: String in ["Body", "Head"]:
		var radii := Vector3(body.x * 1.06, body.y, body.x * 0.97) if part == "Body" else Vector3(head * 1.04, head * 0.94, head * 0.96)
		var inverse := _parts[part].global_transform.affine_inverse()
		# a stretched ball becomes a unit ball
		var o := (inverse * from) / radii
		var d := (inverse.basis * direction) / radii
		var b := o.dot(d)
		var root := b * b - d.length_squared() * (o.length_squared() - 1.0)
		if root < 0.0:
			continue
		var t := (-b - sqrt(root)) / d.length_squared()
		if t > 0.0 and t < nearest:
			nearest = t
			var at := on_skin(part, (o + d * t) * radii)
			best = {"part": part, "at": at, "out": (at / (radii * radii)).normalized()}
	return best


## Moves a point near the body or the head exactly onto its surface.
func on_skin(part: String, at: Vector3) -> Vector3:
	var shape: Dictionary = SHAPES[species]
	var body: Vector3 = shape["body"]
	var radius: float = body.x if part == "Body" else float(shape["head"]) * 1.04
	var tall: float = body.y if part == "Body" else float(shape["head"]) * 0.94
	var pear: float = body.z if part == "Body" else 0.06
	var t := acos(clampf(-at.y / tall, -1.0, 1.0))
	var wide := radius * sin(t) * (1.0 + pear * cos(t))
	var angle := atan2(at.x / radius, at.z / (radius * 0.92))
	return Vector3(sin(angle) * wide, -tall * cos(t), cos(angle) * wide * 0.92)


func part(what: String) -> Node3D:
	return _parts[what]


## The height of the top of the head.
func tall() -> float:
	return float(SHAPES[species]["head_z"]) + float(SHAPES[species]["head"])


func beak_position() -> Vector3:
	return _parts["Jaw"].global_position + _parts["Head"].global_basis.z * 0.1
