extends BattleGadget
## A tin with a little fish: yummy, a heart, and off she runs.

const TIME := 13.0
const WHEN := "hurt"
const SOUND: Array = ["munch", -5.0, 1.0]
const COLOR := Color("#bcd3e6")

func use(_to: Vector2) -> bool:
	if me.health >= me.most and me.fast > 0.0:
		return false
	mend(me, 2.8)
	me.fast = maxf(me.fast, 1.6)
	return true
