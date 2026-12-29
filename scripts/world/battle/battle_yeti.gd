class_name BattleYeti
extends Node3D
## The big yeti himself, put together from the parts of yeti.glb (tools/blender/battle_yeti.py). pose() says what he is doing; everything moves softly
## there. battle_boss_view.gd decides.

const FACES: Array[String] = ["Eyes", "PupilL", "PupilR", "Brows", "Dizzy", "Shut", "Grump", "Shout", "Tongue", "Smile", "Cheeks"]
## What one sees of the face in every mood.
const MOODS: Dictionary[String, Array] = {
	"grump": ["Eyes", "PupilL", "PupilR", "Brows", "Grump"],
	"angry": ["Eyes", "PupilL", "PupilR", "Brows", "Grump", "Cheeks"],
	"shout": ["Eyes", "PupilL", "PupilR", "Brows", "Shout", "Cheeks"],
	"roar": ["Shut", "Brows", "Shout", "Cheeks"],
	"yawn": ["Shut", "Shout"],
	"tired": ["Eyes", "PupilL", "PupilR", "Tongue"],
	"dizzy": ["Dizzy", "Tongue"],
	"oof": ["Shut", "Tongue"],
	"asleep": ["Shut", "Smile", "Cheeks"],
	"happy": ["Eyes", "PupilL", "PupilR", "Smile"],
}
## Where the parts want to be: arm = [x, z] of the shoulder (z = outwards and up), hand = the elbow, leg = [forward, outwards]. Two values: left, right.
const POSES: Dictionary[String, Dictionary] = {
	"stand": {},
	"lift": {"arm": [[-0.25, 2.25], [-0.25, 2.25]], "hand": [[0.0, 0.45], [0.0, 0.45]], "head": Vector3(-0.22, 0, 0), "quick": 7.0},
	"throw": {"arm": [[-1.75, 0.15], [-1.75, 0.15]], "hand": [[-0.2, -0.1], [-0.2, -0.1]], "body": Vector3(0.32, 0, 0), "quick": 18.0},
	"raise": {"arm": [[-0.35, 1.7], [-0.35, 1.7]], "hand": [[-0.3, 1.1], [-0.3, 1.1]], "leg": [[0.0, 0.0], [-0.95, 0.12]], "body": Vector3(-0.12, 0, -0.10), "head": Vector3(-0.15, 0, 0), "quick": 7.0},
	"slam": {"arm": [[-0.6, 0.35], [-0.6, 0.35]], "body": Vector3(0.24, 0, 0), "down": 0.16, "quick": 24.0},
	"roar": {"arm": [[-0.2, 1.15], [-0.2, 1.15]], "hand": [[-0.5, 1.0], [-0.5, 1.0]], "head": Vector3(-0.38, 0, 0), "body": Vector3(-0.10, 0, 0), "quick": 9.0},
	"reach": {"arm": [[0.0, 0.3], [0.9, 1.3]], "hand": [[0.0, 0.2], [0.0, 0.5]], "body": Vector3(0, -0.6, 0), "quick": 8.0},
	"hurl": {"arm": [[0.0, 0.3], [-1.5, 0.6]], "hand": [[0.0, 0.2], [-0.2, 0.0]], "body": Vector3(0.1, 0.55, 0), "quick": 20.0},
	"sit": {"arm": [[-0.35, 0.15], [-0.9, 1.9]], "hand": [[-0.3, 0.0], [-0.5, 1.3]], "leg": [[-1.42, 0.42], [-1.42, 0.42]], "body": Vector3(-0.26, 0, 0), "down": 0.56, "quick": 9.0},
	"sleep": {"arm": [[-1.0, -0.25], [-1.0, -0.25]], "hand": [[-0.5, -0.65], [-0.5, -0.65]], "leg": [[-1.40, 0.40], [-1.40, 0.40]], "body": Vector3(-0.34, 0, 0.05), "head": Vector3(-0.02, 0, 0.20), "down": 0.56, "quick": 4.0},
	"wave": {"arm": [[0.0, 0.2], [-0.2, 2.1]], "hand": [[0.0, 0.1], [0.0, 0.5]], "quick": 7.0},
}

var walked := 0.0
## 0..1: how fast he walks.
var going := 0.0
var mood := ""
## He snorts; steam comes out of his ears.
var steam := 0.0
## Holds something over his head: its place.
var hold := Marker3D.new()
var pillow: Node3D
var head: Node3D
var _parts: Dictionary[String, Node3D] = {}
var _pose := "stand"
var _time := 0.0
var _down := 0.0
var _hurt := 9.0
var _strong := 0.0
var _blink := 2.0
var _stars: Array[MeshInstance3D] = []
var _puffs: Array[CPUParticles3D] = []
var _frame := Node3D.new()


func _init() -> void:
	add_child(_frame)
	var model := BattleModel.make("yeti")
	for part: Node3D in model.find_children("*", "MeshInstance3D", true, false):
		_parts[String(part.name)] = part
	for id: String in _parts:
		var part := _parts[id]
		part.get_parent().remove_child(part)
		part.owner = null
	for id: String in ["Body", "LegL", "LegR"]:
		_frame.add_child(_parts[id])
	for id: String in ["Head", "ArmL", "ArmR", "Scarf"]:
		_hang(id, "Body")
	_hang("HandL", "ArmL")
	_hang("HandR", "ArmR")
	for id in FACES:
		_hang(id, "Head")
	model.free()
	head = _parts["Head"]
	for id: String in _parts:
		_parts[id].set_meta("rest", _parts[id].position)
	hold.position = Vector3(0, 4.7, 0.2)
	_frame.add_child(hold)
	pillow = BattleModel.make("yeti_pillow")
	pillow.position = Vector3(0, 0.62, 1.12)
	pillow.rotation = Vector3(-0.25, 0, 0.12)
	pillow.hide()
	_parts["Body"].add_child(pillow)
	var gold := BattleMeshes.of("star")
	for i in 5:
		var star := MeshInstance3D.new()
		star.mesh = gold
		star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		star.hide()
		head.add_child(star)
		_stars.append(star)
	for side: float in [-1.0, 1.0]:
		var puffs := CPUParticles3D.new()
		puffs.mesh = Puff.ball(Color(1, 1, 1, 0.9), 0.17)
		puffs.amount = 9
		puffs.lifetime = 0.55
		puffs.direction = Vector3(side, 0.55, 0)
		puffs.spread = 12.0
		puffs.gravity = Vector3(0, 1.5, 0)
		puffs.initial_velocity_min = 1.8
		puffs.initial_velocity_max = 2.8
		var shape := Curve.new()
		shape.add_point(Vector2(0, 0.4))
		shape.add_point(Vector2(0.4, 1.0))
		shape.add_point(Vector2(1, 0.0))
		puffs.scale_amount_curve = shape
		puffs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		puffs.position = Vector3(0.86 * side, 0.55, 0)
		puffs.emitting = false
		head.add_child(puffs)
		_puffs.append(puffs)
	look("grump")


func _hang(id: String, to: String) -> void:
	var part := _parts[id]
	var place: Vector3 = part.position
	var up := _parts[to]
	var from := up.position
	var above := {"HandL": "Body", "HandR": "Body"}
	if above.has(id) or to == "Head":  # these hang on something that hangs itself
		from += (_parts["Body"] as Node3D).position
	up.add_child(part)
	part.position = place - from


func look(what: String) -> void:
	if what == mood:
		return
	mood = what
	for id in FACES:
		_parts[id].visible = id in MOODS[what]


func pose(what: String) -> void:
	_pose = what


func posed() -> String:
	return _pose


## A snowball has hit him; way: from where (sideways, forward), as he sees it.
func hit(strong := 1.0) -> void:
	_hurt = 0.0
	_strong = strong


func _process(delta: float) -> void:
	_time += delta
	_hurt += delta
	var want: Dictionary = POSES[_pose]
	var part := 1.0 - exp(-float(want.get("quick", 7.0)) * delta)
	var sitting := _pose in ["sit", "sleep"]
	walked += going * delta * 5.2
	var step := sin(walked) * going
	var breath := sin(_time * (1.5 if _pose == "sleep" else 2.6))
	var beat := exp(-8.0 * _hurt) * _strong
	_down = lerpf(_down, float(want.get("down", 0.0)), part)
	var body := _parts["Body"]
	var lift := absf(cos(walked)) * 0.09 * going
	_frame.position.y = lift - _down * float(sitting)
	body.position = (body.get_meta("rest") as Vector3) - Vector3(0, 0.0 if sitting else _down, 0)
	body.scale = Vector3(1.0 + 0.014 * breath + 0.07 * beat * cos(_hurt * 32.0), 1.0 - 0.012 * breath - 0.07 * beat * cos(_hurt * 32.0), 1.0 + 0.02 * breath + 0.07 * beat * cos(_hurt * 32.0))
	var lean: Vector3 = want.get("body", Vector3.ZERO)
	body.rotation = body.rotation.lerp(lean + Vector3(0.0, 0.0, 0.07 * step), part)
	var nod: Vector3 = want.get("head", Vector3.ZERO)
	if _pose == "sit":
		nod += Vector3(0.10 * sin(_time * 3.4), 0, 0.17 * cos(_time * 3.4))
	elif _pose == "roar":
		nod += Vector3(0, 0.10 * sin(_time * 34.0), 0)
	elif _pose == "sleep":
		nod += Vector3(0.05 * breath, 0, 0)
	head.rotation = head.rotation.lerp(nod + Vector3(-0.35 * beat, 0, 0.12 * beat * sin(_hurt * 25.0) - 0.05 * step), part)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var arm: Array = want.arm[i] if want.has("arm") else [0.0, 0.05 + 0.03 * breath]
		var hand: Array = want.hand[i] if want.has("hand") else [-0.12, 0.05]
		var leg: Array = want.leg[i] if want.has("leg") else [0.0, 0.0]
		var swing := -step * side
		var wave := 0.35 * sin(_time * 9.0) if _pose == "wave" and i == 1 else 0.0
		_turn("ArmL" if i == 0 else "ArmR", Vector3(float(arm[0]) + 0.55 * swing, 0, side * (float(arm[1]) + wave)), part)
		_turn("HandL" if i == 0 else "HandR", Vector3(float(hand[0]) - 0.25 * absf(step), 0, side * (float(hand[1]) + wave)), part)
		_turn("LegL" if i == 0 else "LegR", Vector3(float(leg[0]) - 0.62 * swing, side * float(leg[1]) if sitting else 0.0, 0.0 if sitting else side * float(leg[1])), part)
	_parts["Scarf"].rotation = Vector3(-0.10 - 0.30 * going * absf(step) - 0.06 * sin(_time * 2.1) - 0.5 * beat, 0, 0.10 * sin(_time * 1.7) + 0.18 * step)
	pillow.visible = _pose == "sleep"
	# eyes: blink now and then
	_blink -= delta
	if _blink < -0.12:
		_blink = randf_range(1.6, 4.0)
	if _parts["Eyes"].visible:
		var open := 0.12 if _blink < 0.0 else 0.6 if mood == "tired" else 1.0
		for id: String in ["Eyes", "PupilL", "PupilR"]:
			_parts[id].scale.y = lerpf(_parts[id].scale.y, open, minf(1.0, delta * 25.0))
	if _parts["Tongue"].visible:
		_parts["Tongue"].rotation.z = 0.08 * sin(_time * 5.0)
	for i in _stars.size():
		_stars[i].visible = _pose == "sit"
		var a := _time * 2.6 + i * TAU / _stars.size()
		_stars[i].position = Vector3(cos(a) * 0.98, 1.22 + 0.10 * sin(a * 2.0), sin(a) * 0.98)
		_stars[i].rotation = Vector3(0, _time * 3.0, 0.2)
		_stars[i].scale = Vector3.ONE * 0.95
	steam = maxf(0.0, steam - delta)
	for puffs in _puffs:
		puffs.emitting = steam > 0.0


func _turn(id: String, to: Vector3, part: float) -> void:
	_parts[id].rotation = _parts[id].rotation.lerp(to, part)
