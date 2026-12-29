extends BattleGadget
## Skates: she races, and behind her the snow is ice for the others.

const TIME := 11.0
const WHEN := "danger"
const SOUND: Array = ["skate", -5.0, 1.1]
const CLIPS: Array[String] = ["glide"]
const COLOR := Color("#bfeaff")
const POOLS := {"skates": Color(0.62, 0.88, 1.0, 0.6)}
const ICE := {"radius": 0.95, "seconds": 3.5, "slip": 0.5}

var _going := 0.0
var _last := Vector2.INF

func use(_to: Vector2) -> bool:
	_going = 3.4
	_last = Vector2.INF
	me.fast = maxf(me.fast, 3.4)
	me.slow = 0.0
	mend(me, 1.2)
	return true


func live(delta: float) -> void:
	_going = maxf(0.0, _going - delta)
	if _going > 0.0 and me.playing() and me.at.distance_to(_last) > 0.9:
		_last = me.at
		battle._pour(me, me.at, ICE, "skates")
		if effects:
			effects.puff(Vector3(me.at.x, 0.1, me.at.y), Color("#e4f8ff"), 0.06, 2.6, 0.4)


func fallen() -> void:
	_going = 0.0
