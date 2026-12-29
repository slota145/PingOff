extends BattleGadget
## The pot lid: bonk, bonk, all snowballs fly back.

const TIME := 15.0
const WHEN := "danger"
const SOUND: Array = ["pan_bonk", -4.0, 1.2]
const COLOR := Color("#d8e6f2")
const WEAR: Array = ["gadget_potlid", 0.75, 0.72, 1.0]

var _held := 0.0

func use(_to: Vector2) -> bool:
	_held = 3.2
	return true


func live(delta: float) -> void:
	if _held <= 0.0:
		return
	_held -= delta
	battle._send_back(me, 1.7, me.facing, 1.35)
	for who in enemies(me.at + me.facing * 0.9, 0.75):
		if who.push.length_squared() < 4.0:
			battle._strike(who, 0.6, me.facing, 9.0, me, false)
			if effects:
				sound("pan_bonk", -6.0, 0.9)


func fallen() -> void:
	_held = 0.0


func worn() -> float:
	return _held
