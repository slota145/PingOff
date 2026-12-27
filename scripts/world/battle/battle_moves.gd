class_name BattleMoves
extends RefCounted
## Short movements only the battle needs: a quick throw (the arm is in front at once: the snowball does not wait) and a hit.


static func play(who: Penguin, what: String) -> void:
	var key := who.species + " battle_" + what
	if not PenguinTricks._made.has(key):
		var own: PenguinMove = BattleStyles.kit(who.species).move(what) if BattleStyles.kit(who.species) else null
		PenguinTricks._made[key] = own if own else _make(what)
	who.calm()
	who.doing = what
	who._move = PenguinTricks._made[key]
	who.busy = true


static func throw(who: Penguin, style: String) -> void:
	var what: String = BattleStyles.own(who.species, "THROW_MOVE", THROW.get(style, "throw"))
	if what != "":
		play(who, what)


## How a style throws and what a penguin does in its star show, if not the usual (a throw, the signature trick).
const THROW: Dictionary[String, String] = {"mop": "throw_l", "antlers": "charge", "bow": "shoot", "bash": "bash"}
const STAR: Dictionary[String, String] = {"daniel": "horn", "krzychu": "aim", "unicorn": "leap"}


static func _make(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"throw", "throw_l":
			var side := "r" if what == "throw" else "l"
			var turn := 1.0 if what == "throw" else -1.0
			m.to(0.04, {"fwd_" + side: 1.7, "lift_" + side: 1.35, "twist": 0.55 * turn, "bend": 0.22, "jaw": 0.7, "nod": -0.1}, PenguinMove.OUT)
			m.to(0.12, {"fwd_" + side: 2.0, "lift_" + side: 0.4, "twist": 0.7 * turn, "bend": 0.28}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"charge":  # head down, antlers first; at the end they fling up the snow
			m.to(0.06, {"nod": 0.95, "bend": 0.38, "fwd": -0.9, "lift": 0.45, "squash": -0.05}, PenguinMove.OUT)
			m.wait(0.22)
			m.to(0.09, {"nod": -0.55, "bend": -0.20, "squash": 0.12, "lift": 1.1, "fwd": 0.0, "jaw": 0.9, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.08)
			m.rest(0.24, PenguinMove.BACK)
		"draw":  # the bow is held as long as the finger is down
			m.to(0.001, {"prop": 2.0}, PenguinMove.LINEAR)
			m.to(0.09, {"fwd_l": 1.50, "lift_l": 0.25, "fwd_r": 1.2, "lift_r": 0.55, "nod": 0.04}, PenguinMove.OUT)
			m.to(0.65, {"fwd_r": 0.85, "lift_r": 1.0, "bend": -0.12, "squash": 0.04, "twist": 0.12}, PenguinMove.OUT)
			m.wait(30.0)
		"shoot":
			m.to(0.001, {"prop": 1.0}, PenguinMove.LINEAR)
			m.to(0.05, {"fwd_l": 1.60, "lift_l": 0.25, "fwd_r": 0.45, "lift_r": 1.35, "bend": 0.10, "jaw": 0.6}, PenguinMove.OUT)
			m.wait(0.16)
			m.also(0.40, 0.001, {"prop": 0.0}, PenguinMove.LINEAR)
			m.rest(0.24)
		"horn":  # toot! (a wing at the beak) and off they go
			m.to(0.12, {"fwd_l": 2.0, "lift_l": 1.25, "nod": -0.30, "bend": -0.14, "squash": 0.08}, PenguinMove.OUT)
			m.wait(0.35)
			m.to(0.12, {"fwd_l": 1.3, "lift_l": 0.9, "fwd_r": 0.6, "lift_r": 1.5, "nod": 0.0, "bend": 0.16, "jaw": 1.0, "joy": 1.0}, PenguinMove.BACK)
			for i in 5:
				m.to(0.11, {"y": 0.16, "lift_r": 1.9}, PenguinMove.OUT)
				m.to(0.11, {"y": 0.0, "lift_r": 1.3}, PenguinMove.IN)
			m.rest(0.25)
		"leap":  # a gallop in the air
			m.to(0.14, {"nod": -0.28, "bend": 0.10, "lift": 1.2, "fwd": -0.3, "joy": 1.0, "jaw": 0.8}, PenguinMove.OUT)
			for i in 5:
				m.to(0.11, {"lz": 0.16, "rz": -0.14, "pitch": -0.10}, PenguinMove.SMOOTH)
				m.to(0.11, {"lz": -0.14, "rz": 0.16, "pitch": 0.10}, PenguinMove.SMOOTH)
			m.to(0.08, {"feet_z": 0.0, "pitch": 0.0, "squash": -0.18}, PenguinMove.OUT)
			m.to(0.20, {"squash": 0.10, "lift": 1.6, "nod": -0.15}, PenguinMove.BACK)
			m.wait(0.2)
			m.rest(0.25)
		"aim":  # the rain of arrows: one shot to the sky after another
			m.to(0.001, {"prop": 2.0}, PenguinMove.LINEAR)
			m.to(0.16, {"fwd_l": 2.25, "lift_l": 0.35, "fwd_r": 1.5, "lift_r": 1.1, "bend": -0.20, "nod": -0.28}, PenguinMove.OUT)
			for i in 5:
				m.also(m._now - m._begin, 0.001, {"prop": 1.0}, PenguinMove.LINEAR)
				m.to(0.09, {"fwd_r": 0.6, "lift_r": 1.5, "squash": -0.06, "jaw": 0.7}, PenguinMove.OUT)
				m.to(0.10, {"fwd_r": 1.5, "lift_r": 1.0, "squash": 0.03, "jaw": 0.2})
				m.also(0.08, 0.001, {"prop": 2.0}, PenguinMove.LINEAR)
			m.to(0.001, {"prop": 1.0}, PenguinMove.LINEAR)
			m.to(0.20, {"fwd_l": 0.3, "lift_l": 1.0, "lift_r": 1.0, "fwd_r": 0.0, "bend": 0.0, "nod": -0.1, "joy": 1.0, "jaw": 0.7}, PenguinMove.BACK)
			m.wait(0.5)
			m.also(0.65, 0.001, {"prop": 0.0}, PenguinMove.LINEAR)
			m.rest(0.25)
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
