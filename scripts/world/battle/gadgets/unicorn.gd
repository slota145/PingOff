extends BattleGadget
## A golden horseshoe: she gallops, and the way behind her is a rainbow.

const TIME := 12.0
const WHEN := "chase"
const SOUND: Array = ["rainbow_gallop", -5.0, 1.2]
const COLOR := Color("#ffb3e6")
const DUST := {"radius": 1.0, "seconds": 4.0, "slip": 0.5, "fast": 1.0}

var _last := Vector2.INF

func use(to: Vector2) -> bool:
	dash(to, 0.75, 11.0, 1.0, 9.0, {"upright": true})
	_last = Vector2.INF
	mend(me, 1.0)
	return true


func live(_delta: float) -> void:
	if me.dash > 0.0 and me.dash_block.has("gadget") and me.at.distance_to(_last) > 1.1:
		_last = me.at
		battle._pour(me, me.at, DUST, "dust")
		if effects:
			effects.puff(Vector3(me.at.x, 0.4, me.at.y), Color.from_hsv(fmod(_clock * 1.7, 1.0), 0.45, 1.0), 0.09, 3.0, 0.6)
