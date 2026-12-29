extends BattleGadget
## A power bank: zzzap, the super power is almost there.

const TIME := 14.0
const SOUND: Array = ["super_charge", -5.0, 1.2]
const COLOR := Color("#ffe14d")
const RING := 2.2
const TRICK := "flap"

func use(_to: Vector2) -> bool:
	if me.star >= 1.0:
		return false
	me.star = minf(1.0, me.star + 0.4)
	me.ammo = minf(3.0, me.ammo + 1.0)
	return true


func good(enemy: BattleFighter) -> bool:
	return me.star < 0.7 and enemy != null


func used() -> void:
	super()
	effects.puff(Vector3(me.at.x, 1.0, me.at.y), Color("#fff06a"), 0.07, 5.5, 0.6, true, 180.0, Vector3.UP, 0.0)
	effects.ring(me.at, 1.4, Color("#7fd0ff"), 0.6)
