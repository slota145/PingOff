class_name BattleMoves
extends RefCounted
## Short movements only the battle needs: a quick throw (the arm is in front at once: the snowball does not wait) and a hit.


static func play(who: Penguin, what: String) -> void:
	var key := who.species + " battle_" + what
	if not PenguinTricks._made.has(key):
		PenguinTricks._made[key] = _make(what)
	who.calm()
	who._move = PenguinTricks._made[key]
	who.busy = true


static func _make(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"throw", "throw_l":
			var side := "r" if what == "throw" else "l"
			var turn := 1.0 if what == "throw" else -1.0
			m.to(0.04, {"fwd_" + side: 1.7, "lift_" + side: 1.35, "twist": 0.55 * turn, "bend": 0.22, "jaw": 0.7, "nod": -0.1}, PenguinMove.OUT)
			m.to(0.12, {"fwd_" + side: 2.0, "lift_" + side: 0.4, "twist": 0.7 * turn, "bend": 0.28}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"ouch":
			m.to(0.06, {"bend": -0.25, "lift": 1.2, "shut": 1.0, "nod": -0.2, "jaw": 0.8}, PenguinMove.OUT)
			m.to(0.14, {"bend": 0.12, "lift": 0.5, "tilt": 0.12}, PenguinMove.OUT)
			m.rest(0.2)
	return m
