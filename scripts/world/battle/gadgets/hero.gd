extends BattleGadget
## The belt with the star: the next snowball just falls down.

const TIME := 13.0
const WHEN := "danger"
const SOUND: Array = ["power", -6.0, 1.3]
const COLOR := Color("#ffe14d")
const WEAR: Array = ["gadget_herobelt", 0.52, 0.0, 0.86]

func use(_to: Vector2) -> bool:
	me.ward = 9.0
	mend(me, 0.8)
	return true


func worn() -> float:
	return me.ward


func picture_worn(node: Node3D, _delta: float) -> void:
	node.scale *= 1.0 + 0.04 * sin(_clock * 8.0)
	if Engine.get_process_frames() % 12 == 0:
		effects.puff(Vector3(me.at.x, 0.6, me.at.y), Color("#ffe88a"), 0.04, 2.0, 0.5)
