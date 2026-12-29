extends BattleGadget
## Washing liquid: everything bad is washed off, everybody shines.

const TIME := 14.0
const WHEN := "danger"
const FREE := true
const SOUND: Array = ["bubbles", -4.0, 1.1]
const COLOR := Color("#bfe4ff")
const RING := 4.0

func use(_to: Vector2) -> bool:
	swallow(me.at, 3.5)
	for zone in battle.zones:
		if zone.alive and zone.team != me.team and zone.at.distance_to(me.at) < 5.0:
			zone.left = minf(zone.left, 0.2)
	for who in friends(me.at, 4.0):
		who.slow = 0.0
		who.frozen = 0.0
		who.asleep = 0.0
		who.dizzy = 0.0
		who.hot = 0.0
		who.slip = 0.0
		who.rooted = 0.0
		who.safe = maxf(who.safe, 1.1)
		mend(who, 1.6)
	return true


func used() -> void:
	super()
	for who in friends(me.at, 4.0):
		effects.puff(Vector3(who.at.x, 0.8, who.at.y), Color("#e8f8ff"), 0.10, 3.4, 1.1, true, 180.0, Vector3.UP, 1.2)
		effects.puff(Vector3(who.at.x, 0.8, who.at.y), Color("#ffc9ee"), 0.07, 2.6, 1.2, false, 180.0, Vector3.UP, 1.2)
