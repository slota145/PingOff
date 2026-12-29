extends BattleGadget
## An eggshell on springs: boing, over the wall, and down with a bump.

const TIME := 11.0
const WHEN := "chase"
const SOUND: Array = ["boing", -5.0, 0.8]
const CLIPS: Array[String] = ["egg_land"]
const COLOR := Color("#fff3c4")
const WEAR: Array = ["gadget_springs", -0.12, 0.0, 1.0]

var _up := false

func use(to: Vector2) -> bool:
	jump(me, to.normalized() * 5.0, 0.7)
	_up = true
	return true


func live(_delta: float) -> void:
	if _up and me.leap <= 0.0:
		_up = false
		blast(me.at, 1.9, 1.2, 8.0)
		if effects:
			effects.ring(me.at, 2.0, Color("#ffffff"), 0.35)
			sound("egg_land", -8.0)


func fallen() -> void:
	_up = false


func worn() -> float:
	return me.leap if _up else 0.0
