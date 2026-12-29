extends BattleGadget
## A potion that makes him a giant for a while.

const TIME := 16.0
const WHEN := "near"
const SOUND: Array = ["alchemist_pop", -4.0, 0.7]
const CLIPS: Array[String] = ["belly_boing"]
const COLOR := Color("#8fe88a")
const RING := 2.6

var _bumped := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])

func use(_to: Vector2) -> bool:
	me.big = 4.5
	mend(me, 1.0)
	return true


func live(delta: float) -> void:
	if me.big <= 0.0:
		return
	for i in battle.fighters.size():
		_bumped[i] = maxf(0.0, _bumped[i] - delta)
	for who in enemies(me.at, 1.35):
		if _bumped[who.index] <= 0.0:
			_bumped[who.index] = 1.0
			battle._strike(who, 1.0, who.at - me.at, 11.0, me, false)
			if effects:
				sound("belly_boing", -6.0)
