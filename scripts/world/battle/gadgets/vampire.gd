extends BattleGadget
## Tomato juice: his next hits give him hearts.

const TIME := 11.0
const SOUND: Array = ["chug", -4.0, 0.9]
const CLIPS: Array[String] = ["bats"]
const COLOR := Color("#ff6a6a")

var _shine := 0.0

func use(_to: Vector2) -> bool:
	me.drink = 5
	mend(me, 1.5)
	return true


func used() -> void:
	super()
	sound("bats", -14.0, 1.3)


func show(delta: float) -> void:
	super(delta)
	_shine += delta
	if me.drink > 0 and me.playing() and actor.visible and _shine > 0.3 and not battle.over:
		_shine = 0.0
		effects.puff(Vector3(me.at.x, 1.3, me.at.y), Color("#ff5a66"), 0.05, 1.6, 0.6, false, 40.0, Vector3.UP, 0.6)
