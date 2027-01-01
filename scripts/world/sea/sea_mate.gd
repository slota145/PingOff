class_name SeaMate
extends Node3D
## A sailor of another ship: gull, walrus, crab, fox or bear (assets/models/sea/crew_<kind>.glb: Body, Head, ArmL, ArmR). It bobs, cheers, throws and shakes hands.

## idle, throw, sad (covered in snow), joy, shake; with a sword: guard, raise (it is about to strike), slash, dizzy, splash (in the water)
var mood := "idle"
var kind := ""
var _parts: Dictionary[String, Node3D] = {}
var _rest: Dictionary[String, Transform3D] = {}
var _time := randf() * 9.0
var _act := 0.0


static func make(what: String) -> SeaMate:
	var one := SeaMate.new()
	one.kind = what
	var node := SeaKit.light("crew_" + what)
	one.add_child(node)
	for part: String in ["Body", "Head", "ArmL", "ArmR"]:
		var found := node.find_child(part, true, false) as Node3D
		if found:
			one._parts[part] = found
			one._rest[part] = found.transform
	return one


## A wooden sword in the right hand (on = false: away with it).
func arm(on: bool) -> void:
	var old := find_child("Sword", true, false)
	if old:
		old.visible = on
		return
	if not on or not _parts.has("ArmR"):
		return
	var sword := SeaKit.light("sword")
	sword.name = "Sword"
	var hand := _parts["ArmR"]
	var box := (hand as GeometryInstance3D).get_aabb() if hand is GeometryInstance3D else AABB(Vector3(-0.1, -0.5, -0.1), Vector3(0.2, 0.5, 0.2))
	hand.add_child(sword)
	sword.position = Vector3(box.get_center().x, box.position.y + box.size.y * 0.12, box.get_center().z + box.size.z * 0.2)
	sword.rotation.x = PI * 0.5
	sword.scale = Vector3.ONE * 1.15


func act(what: String) -> void:
	mood = what
	_act = 0.0


func _process(delta: float) -> void:
	_time += delta
	_act += delta
	var up := 0.12 * sin(_time * 2.0)
	var left := up
	var right := -up
	var nod := 0.06 * sin(_time * 1.3)
	var hop := 0.0
	match mood:
		"throw":
			right = -2.4 * sin(minf(_act * 5.0, PI))
			if _act > 0.7:
				mood = "idle"
		"joy":
			left = -1.9 + 0.5 * sin(_time * 11.0)
			right = -1.9 - 0.5 * sin(_time * 11.0)
			hop = absf(sin(_time * 6.0)) * 0.22
		"sad":
			nod = 0.35 + 0.05 * sin(_time * 3.0)
		"guard":
			right = -0.55 + 0.16 * sin(_time * 5.0)
			left = -0.3 + 0.1 * sin(_time * 4.0)
			hop = absf(sin(_time * 5.0)) * 0.07
		"raise":
			right = -2.5 * minf(1.0, _act * 6.0) + 0.12 * sin(_time * 40.0)
			left = -1.2
		"slash":
			right = lerpf(-2.6, 0.5, minf(1.0, _act * 7.0))
			if _act > 0.4:
				mood = "guard"
		"dizzy":
			right = -1.0 + 0.5 * sin(_time * 13.0)
			left = -1.0 - 0.5 * sin(_time * 13.0)
			nod = 0.25 * sin(_time * 12.0)
			if _act > 0.5:
				mood = "guard"
		"splash":
			right = -2.2 + 0.7 * sin(_time * 9.0)
			left = -2.2 - 0.7 * sin(_time * 9.0)
			hop = 0.1 * sin(_time * 3.0)
		"shake":
			right = -1.15 + 0.22 * sin(_time * 9.0)
			nod = 0.12 * sin(_time * 9.0)
	_turn("ArmL", left)
	_turn("ArmR", right)
	_turn("Head", nod)
	position.y = float(get_meta("floor", 0.0)) + hop
	scale = Vector3(1, 1.0 + 0.025 * sin(_time * 2.6), 1) * float(get_meta("size", 1.0))


func _turn(part: String, by: float) -> void:
	if _parts.has(part):
		_parts[part].transform = _rest[part].rotated_local(Vector3.RIGHT, by)
