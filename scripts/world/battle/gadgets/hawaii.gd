extends BattleGadget
## A surfboard: she rides a wave right across the arena.

const TIME := 13.0
const WHEN := "chase"
const SOUND: Array = ["splash", -6.0, 0.9]
const CLIPS: Array[String] = ["ukulele"]
const COLOR := Color("#5fdcf0")
const WEAR: Array = ["gadget_surfboard", 0.0, 0.0, 0.95]

func use(to: Vector2) -> bool:
	dash(to, 1.05, 10.5, 0.8, 8.0, {"boat": true})
	return true


func used() -> void:
	super()
	sound("ukulele", -12.0)


func worn() -> float:
	return me.dash if me.dash_block.has("gadget") else 0.0


func picture_worn(node: Node3D, _delta: float) -> void:
	node.position.y = 0.06 + 0.04 * sin(_clock * 11.0)
	if Engine.get_process_frames() % 3 == 0:
		effects.puff(Vector3(me.at.x, 0.12, me.at.y), Color("#a8ecff"), 0.09, 3.6, 0.5)
