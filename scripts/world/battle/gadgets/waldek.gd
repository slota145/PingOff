extends BattleGadget
## The belt of the strongest: nobody moves him, and snowballs hardly tickle.

const TIME := 15.0
const WHEN := "near"
const SOUND: Array = ["strong_grunt", -3.0, 1.0]
const COLOR := Color("#e0a060")
const RING := 2.4
const WEAR: Array = ["gadget_leatherbelt", 0.52, 0.0, 0.88]

func use(_to: Vector2) -> bool:
	me.steady = 5.0
	me.slow = 0.0
	me.rooted = 0.0
	mend(me, 1.2)
	blast(me.at, 2.2, 0.8, 9.0)
	return true


func worn() -> float:
	return me.steady


func picture_worn(node: Node3D, _delta: float) -> void:
	node.scale *= 1.0 + 0.03 * sin(_clock * 6.0)
