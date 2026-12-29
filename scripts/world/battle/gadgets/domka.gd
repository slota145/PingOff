extends BattleGadget
## Her handbag: what is in it today? Always something nice.

const TIME := 11.0
const SOUND: Array = ["dress", -4.0, 1.2]
const CLIPS: Array[String] = ["heart_back", "boost", "star_ready", "crystal"]
const COLOR := Color("#ffa6cf")

var _turn := 0
var _got := 0

func use(_to: Vector2) -> bool:
	_got = -1
	for i in 4:  # one after the other, but nothing that is of no use now
		var what := (_turn + i) % 4
		if what == 0 and me.health >= me.most or what == 2 and me.star >= 1.0:
			continue
		_got = what
		break
	_turn = _got + 1
	match _got:
		0:
			mend(me, 2.6)
		1:
			me.fast = maxf(me.fast, 3.5)
			me.ammo = 3.0
		2:
			me.star = minf(1.0, me.star + 0.35)
		3:
			me.safe = maxf(me.safe, 2.2)
	return true


func used() -> void:
	super()
	sound(["heart_back", "boost", "star_ready", "crystal"][_got], -6.0, 1.1)
	effects.puff(Vector3(me.at.x, 1.1, me.at.y), [Color("#ff6f8f"), Color("#ffb35a"), Color("#ffe14d"), Color("#8fd8ff")][_got], 0.08, 4.5, 0.9, true, 75.0)
