extends BattleGadget
## A feather: a friend who is a snowman may play again at once.

const TIME := 17.0
const SOUND: Array = ["feather_twang", -4.0, 1.2]
const CLIPS: Array[String] = ["angel_choir"]
const COLOR := Color("#fff6c4")
const RING := 3.0

func _cold() -> BattleFighter:
	for who in battle.fighters:
		if who.team == me.team and who != me and not who.playing():
			return who
	return null


func use(_to: Vector2) -> bool:
	var friend := _cold()
	if friend:
		friend.snowman = 0.0
		battle._wake(friend)
		friend.fast = maxf(friend.fast, 2.0)
		mend(me, 1.0)
		return true
	var good_ := false
	for who in friends():
		good_ = mend(who, 1.4) or good_
	return good_


func good(_enemy: BattleFighter) -> bool:
	return _cold() != null or me.health < me.most * 0.5


func used() -> void:
	super()
	sound("angel_choir", -12.0, 1.2)
	for who in friends():
		effects.puff(Vector3(who.at.x, 1.2, who.at.y), Color("#fff3b0"), 0.06, 2.6, 0.9, true, 80.0, Vector3.UP, 0.4)
