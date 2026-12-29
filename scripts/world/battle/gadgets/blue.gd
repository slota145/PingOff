extends BattleGadget
## A rubber ring: snowballs bounce off and fly back.

const TIME := 16.0
const WHEN := "danger"
const SOUND: Array = ["boing", -7.0, 1.2]
const COLOR := Color("#5fc4ff")
const WEAR: Array = ["gadget_swimring", 0.52, 0.0, 1.0]

func use(_to: Vector2) -> bool:
	me.mirror = 2.6
	return true


func worn() -> float:
	return me.mirror


func picture_worn(node: Node3D, _delta: float) -> void:
	node.position.y += 0.05 * sin(_clock * 9.0)
	node.rotation.y = _clock * 3.0
