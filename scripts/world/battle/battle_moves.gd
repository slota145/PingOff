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
		"bash":  # the shield is in front, waits, then the bump
			m.to(0.07, {"fwd_r": 1.45, "lift_r": 0.75, "grip": 1.0, "twist": 0.25, "bend": 0.16, "nod": 0.1}, PenguinMove.OUT)
			m.to(0.20, {"fwd_r": 1.5, "lift_r": 0.7, "grip": 1.0, "twist": 0.1, "bend": 0.05}, PenguinMove.OUT)
			m.to(0.10, {"fwd_r": 1.8, "lift_r": 0.7, "grip": 1.0, "twist": 0.45, "bend": 0.34}, PenguinMove.OUT)
			m.to(0.22, {"fwd_r": 1.8, "lift_r": 0.7, "grip": 1.0, "twist": 0.45, "bend": 0.3}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"ride":  # the visor clap: shut, and off
			m.to(0.12, {"flame": 0.92, "fwd_l": 1.0, "lift_l": 0.35, "fwd_r": 1.0, "lift_r": 0.6, "grip": 1.0, "bend": -0.14}, PenguinMove.OUT)
			for i in 8:
				m.to(0.13, {"flame": 0.92, "fwd_l": 1.15, "lift_l": 0.35, "fwd_r": 1.1, "lift_r": 0.65, "grip": 1.0, "bend": -0.12, "nod": 0.12}, PenguinMove.OUT)
				m.to(0.13, {"flame": 0.92, "fwd_l": 0.95, "lift_l": 0.35, "fwd_r": 0.95, "lift_r": 0.65, "grip": 1.0, "bend": -0.24, "nod": -0.06}, PenguinMove.OUT)
			m.rest(0.25, PenguinMove.BACK)
		"ouch":
			m.to(0.06, {"bend": -0.25, "lift": 1.2, "shut": 1.0, "nod": -0.2, "jaw": 0.8}, PenguinMove.OUT)
			m.to(0.14, {"bend": 0.12, "lift": 0.5, "tilt": 0.12}, PenguinMove.OUT)
			m.rest(0.2)
	return m
