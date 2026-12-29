extends BattleGadget
## A warm blanket for himself and a friend beside him: hearts come back.

const TIME := 14.0
const WHEN := "hurt"
const SOUND: Array = ["pillow_puff", -8.0, 0.9]
const COLOR := Color("#ffb35a")
const RING := 3.2
const WEAR: Array = ["gadget_blanket", 0.0, 0.0, 1.0]

var _warm := 0.0

func use(_to: Vector2) -> bool:
	for who in friends(me.at, 3.2):
		mend(who, 2.4)
		who.slow = 0.0
		who.frozen = 0.0
	_warm = 2.0
	return true


func live(delta: float) -> void:
	_warm = maxf(0.0, _warm - delta)


func fallen() -> void:
	_warm = 0.0


func worn() -> float:
	return _warm
