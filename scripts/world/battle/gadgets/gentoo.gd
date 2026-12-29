extends BattleGadget
## Shoes with little wings: turbo!

const TIME := 11.0
const WHEN := "chase"
const SOUND: Array = ["boost", -8.0, 1.3]
const CLIPS: Array[String] = ["wings_flap"]
const COLOR := Color("#ffb35a")

var _puff := 0.0

func use(_to: Vector2) -> bool:
	me.fast = maxf(me.fast, 4.0)
	me.slow = 0.0
	me.rooted = 0.0
	return true


func show(delta: float) -> void:
	super(delta)
	_puff -= delta
	if charge < 0.36 and me.fast > 0.0 and me.playing() and _puff <= 0.0 and me.velocity.length_squared() > 4.0 and not battle.over and actor.visible:
		_puff = 0.09
		effects.puff(Vector3(me.at.x, 0.12, me.at.y), Color("#ffd9a0") if int(_clock * 11.0) % 2 else Color.WHITE, 0.07, 2.4, 0.4)
