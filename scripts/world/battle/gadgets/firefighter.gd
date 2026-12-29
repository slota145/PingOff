extends BattleGadget
## A siren on the helmet: the whole team runs.

const TIME := 16.0
const SOUND: Array = ["kart_siren", -7.0, 1.0]
const COLOR := Color("#ff6a5a")
const RING := 6.0
const WEAR: Array = ["gadget_siren", 1.36, -0.02, 0.9]

var _turning := 0.0

func use(_to: Vector2) -> bool:
	for who in friends():
		who.fast = maxf(who.fast, 3.6)
		who.slow = 0.0
	_turning = 3.6
	return true


func live(delta: float) -> void:
	_turning = maxf(0.0, _turning - delta)


func fallen() -> void:
	_turning = 0.0


func worn() -> float:
	return _turning


func picture_worn(node: Node3D, _delta: float) -> void:
	node.scale *= 1.0 + 0.10 * sin(_clock * 14.0)
	if int(_clock * 2.5) != int((_clock - _delta) * 2.5):
		for who in friends():
			effects.ring(who.at, 1.3, Color("#ff8a7a"), 0.4)
