extends BattleGadget
## A prank: he and the rival change places. Who is where now?

const TIME := 12.0
const AIM := "enemy"
const WHEN := "danger"
const SOUND: Array = ["giggle", -4.0, 0.9]
const CLIPS: Array[String] = ["poof"]
const COLOR := Color("#d08aff")

var _other := Vector2.ZERO

func use(_to: Vector2) -> bool:
	var who := battle.target(me, 8.5)
	if who == null or who.safe > 0.0 or who.dash > 0.0 or who.leap > 0.0 or who.under > 0.0:
		return false
	_other = me.at
	me.at = who.at
	who.at = _other
	me.velocity = Vector2.ZERO
	who.velocity = Vector2.ZERO
	me.push = Vector2.ZERO
	who.push = Vector2.ZERO
	who.dizzy = maxf(who.dizzy, 1.0)
	battle._strike(who, 0.8, me.at - who.at, 0.0, me, false)
	me.safe = maxf(me.safe, 0.9)
	return true


func used() -> void:
	super()
	sound("poof", -8.0, 0.9)
	for at: Vector2 in [_other, me.at]:
		effects.puff(Vector3(at.x, 0.7, at.y), Color("#c96aff"), 0.16, 3.4, 0.8, true, 180.0, Vector3.UP, 0.4)
		effects.puff(Vector3(at.x, 0.7, at.y), Color("#ff5a5a"), 0.10, 4.6, 0.6, true, 180.0, Vector3.UP, 0.4)
