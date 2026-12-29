extends BattleGadget
## A smoke ball: poof, and he is back where he was three seconds ago.

const TIME := 13.0
const WHEN := "danger"
const SOUND: Array = ["ninja_vanish", -4.0, 1.0]
const COLOR := Color("#a98fd8")
const BACK := 3.0

var _been: Array[Vector2] = []
var _note := 0.0
var _left := Vector2.ZERO

func use(_to: Vector2) -> bool:
	if _been.is_empty() or _been[0].distance_to(me.at) < 1.5:
		return false
	_left = me.at
	for who in enemies(me.at, 2.6):
		if who.safe <= 0.0:
			who.dizzy = maxf(who.dizzy, 1.4)
			battle._strike(who, 0.6, who.at - me.at, 3.0, me, false)
	me.at = battle.arena.keep(_been[0], BattleFighter.RADIUS)
	me.velocity = Vector2.ZERO
	me.push = Vector2.ZERO
	mend(me, 1.4)
	me.safe = maxf(me.safe, 0.5)
	return true


func live(delta: float) -> void:
	_note += delta
	if _note >= 0.1:
		_note = 0.0
		_been.append(me.at)
		if _been.size() > int(BACK * 10.0):
			_been.pop_front()


func fallen() -> void:
	_been.clear()


func used() -> void:
	super()
	for at: Vector2 in [_left, me.at]:
		effects.puff(Vector3(at.x, 0.6, at.y), Color("#9a86c8"), 0.20, 3.2, 0.9, true, 180.0, Vector3.UP, 0.6)
		effects.puff(Vector3(at.x, 0.4, at.y), Color("#5b4a86"), 0.14, 2.4, 0.8, true, 180.0, Vector3.UP, 0.8)
