extends BattleGadget
## A red sled: whoosh, straight on, and whoever is in the way jumps aside.

const TIME := 10.0
const WHEN := "chase"
const SOUND: Array = ["slide", -9.0, 1.2]
const COLOR := Color("#ff8a7a")
const WEAR: Array = ["gadget_sled", 0.0, 0.0, 1.0]

func use(to: Vector2) -> bool:
	mend(me, 0.8)
	dash(to, 0.62, 12.5, 1.5, 9.0, {"boat": true})
	return true


func worn() -> float:
	return me.dash if me.dash_block.has("gadget") else 0.0


func picture_worn(node: Node3D, _delta: float) -> void:
	node.position.y = 0.03
	if effects and Engine.get_process_frames() % 3 == 0:
		effects.puff(Vector3(me.at.x, 0.15, me.at.y), Color("#f2f9ff"), 0.08, 2.6, 0.4)
