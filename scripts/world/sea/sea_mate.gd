class_name SeaMate
extends Node3D
## A sailor of another ship: gull, walrus, crab, fox or bear (assets/models/sea/crew_<kind>.glb: Body, Head, ArmL, ArmR). It bobs, cheers, throws and shakes hands.

## idle, throw, sad (covered in snow), joy, shake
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
