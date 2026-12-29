extends BattleGadget
## Glasses with spirals: she sees three of everything, so she throws three times.

const TIME := 10.0
const WHEN := "fight"
const SOUND: Array = ["globe", -8.0, 1.4]
const COLOR := Color("#ff8a8a")
const WEAR: Array = ["gadget_glasses", 1.12, 0.36, 0.95]

func use(_to: Vector2) -> bool:
	me.triple = true
	me.ammo = maxf(me.ammo, 1.0)
	return true


func fallen() -> void:
	me.triple = false


func worn() -> float:
	return float(me.triple)


func picture_worn(node: Node3D, delta: float) -> void:
	for side: String in ["GlassL", "GlassR"]:
		(node.find_child(side, true, false) as Node3D).rotate_z(delta * 6.0)
