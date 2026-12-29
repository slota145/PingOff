extends BattleGadget
## Toot! The next throw of everybody in the team is a giant one.

const TIME := 15.0
const SOUND: Array = ["horn", -3.0, 0.8]
const COLOR := Color("#ffd98a")
const RING := 6.0
const TRICK := "flap"

var _shine := 0.0

func use(_to: Vector2) -> bool:
	for who in friends():
		who.giant = true
		who.ammo = maxf(who.ammo, 1.0)
	return true


func show(delta: float) -> void:
	super(delta)
	_shine += delta
	if _shine > 0.35 and not battle.over:
		_shine = 0.0
		for who in friends():
			if who.giant and battle.fighters[0].team == me.team:
				effects.ring(who.at, 1.2, Color("#ffd23c"), 0.35)
