extends BattleGadget
## Juice with a straw: all snowballs are back, and the next ones come quickly.

const TIME := 11.0
const SOUND: Array = ["chug", -4.0, 1.2]
const COLOR := Color("#ffb84a")

func use(_to: Vector2) -> bool:
	if me.ammo >= 2.9:
		return false
	me.ammo = 3.0
	me.load_fast = 3.0
	return true


func good(enemy: BattleFighter) -> bool:
	return me.ammo < 1.7 and super(enemy)
