extends BattleGadget
## A jetpack: up and away, over all the walls.

const TIME := 12.0
const WHEN := "danger"
const SOUND: Array = ["rocket_start", -6.0, 1.3]
const COLOR := Color("#ffb35a")
const WEAR: Array = ["gadget_jetpack", 0.72, -0.42, 0.95]

var _on := false

func use(to: Vector2) -> bool:
	jump(me, to.normalized() * 7.5, 1.0)
	_on = true
	return true


func live(_delta: float) -> void:
	_on = _on and me.leap > 0.0


func worn() -> float:
	return me.leap if _on else 0.0


func picture_worn(node: Node3D, _delta: float) -> void:
	for side: String in ["FlameL", "FlameR"]:
		(node.find_child(side, true, false) as Node3D).scale = Vector3(1, 1.2 + 0.5 * sin(_clock * 60.0), 1)
	if Engine.get_process_frames() % 2 == 0:
		effects.puff(node.position - Vector3(0, 0.5, 0), Color("#ffc46a") if Engine.get_process_frames() % 4 else Color("#f4f7fb"), 0.09, 2.2, 0.5, false, 30.0, Vector3.DOWN)
