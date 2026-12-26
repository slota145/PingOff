extends DecorPiece
## A snowball battle: one penguin defends the fort, the others stand before it.

const ROUNDS := 3
const OUT: Array[Vector3] = [Vector3(-1.5, 0, 1.3), Vector3(1.6, 0, 1.1)]

var _knight: Resident


func setup() -> void:
	wide = 0.95
	tall = 1.05
	feet = [Vector3(-0.22, 0, 0.58), Vector3(0.22, 0, 0.58)]


func play() -> void:
	Sounds.play(self, "horn", -14.0, 1.3)
	Puff.burst(decor, home + Vector3(0, 0.9, 0.3), 26, 60.0, 3.2, Color.WHITE, 0.06)
	_battle(true)


func visit() -> void:
	_battle(false)


func _battle(hurry: bool) -> void:
	if is_instance_valid(_knight) and has(_knight):
		return
	var team := decor.friends(home, 3, 10.0)
	if team.is_empty():
		return
	_knight = team.pop_front()
	var knight := _knight
	take(knight)
	mount(knight, beside(Vector3(0, 0.06, -0.05)))
	knight.steps.append({"face": spot.z})
	for i in ROUNDS:
		var foe: Resident = team[i % team.size()] if not team.is_empty() else null
		_throw(knight, foe, 0.35)
	knight.steps.append({"trick": "flap"})
	leave(knight)
	for i in team.size():
		var who := team[i]
		take(who)
		come(who, OUT[i], hurry)
		who.steps.append({"call": func() -> void: who.steps.insert(1, {"face": toward(who.position)})})
		for k in ROUNDS - 1:
			_throw(who, knight, 0.3 + i * 0.4)
		who.steps.append({"trick": ["hop", "wobble"].pick_random()})
		leave(who)


func _throw(who: Resident, foe: Resident, after: float) -> void:
	who.steps.append({"wait": after, "eyes": "happy"})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		if is_instance_valid(foe) and foe.visible:
			who.rotation.y = lerp_angle(who.rotation.y, atan2(foe.position.x - who.position.x, foe.position.z - who.position.z), 0.2)
		who.wings = 0.95 * sin(minf(t / 0.4, 1.0) * PI)
		who.lean.x = -0.14 * sin(minf(t / 0.4, 1.0) * TAU)
		return t >= 0.4})
	who.steps.append({"call": func() -> void:
		who.wings = 0.0
		who.lean = Vector2.ZERO
		var from := who.position + Vector3(0, who.tall() * 0.7, 0)
		var there: bool = is_instance_valid(foe) and foe.visible and foe.toy == id and randf() < 0.75
		var to := foe.position + Vector3(0, foe.tall() * 0.7, 0) if there else beside(Vector3(randf_range(-0.6, 0.6), 0.5, 0.5 if who != _knight else 2.2))
		snowball(from, to, func() -> void: pass)})
	who.steps.append({"wait": 0.35, "eyes": "happy"})
