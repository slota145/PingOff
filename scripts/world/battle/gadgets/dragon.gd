extends BattleGadget
## Little wings: a short flight, and a warm landing.

const TIME := 12.0
const WHEN := "chase"
const SOUND: Array = ["wings_flap", -4.0, 1.0]
const CLIPS: Array[String] = ["flame_puff"]
const COLOR := Color("#a8e87a")
const WEAR: Array = ["gadget_dragonwings", 0.92, -0.30, 1.05]

var _on := false

func use(to: Vector2) -> bool:
	jump(me, to.normalized() * 5.6, 0.95)
	_on = true
	return true


func live(_delta: float) -> void:
	if _on and me.leap <= 0.0:
		_on = false
		blast(me.at, 2.1, 1.3, 8.0)
		if effects:
			effects.puff(Vector3(me.at.x, 0.3, me.at.y), Color("#ff9a3a"), 0.12, 5.0, 0.6, true, 85.0)
			effects.ring(me.at, 2.2, Color("#ffb04a"), 0.4)
			sound("flame_puff", -5.0)


func fallen() -> void:
	_on = false


func worn() -> float:
	return me.leap if _on else 0.0


func picture_worn(node: Node3D, _delta: float) -> void:
	(node.find_child("WingL", true, false) as Node3D).rotation.y = 0.7 * sin(_clock * 26.0)
	(node.find_child("WingR", true, false) as Node3D).rotation.y = -0.7 * sin(_clock * 26.0)
