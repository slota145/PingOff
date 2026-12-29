extends BattleGadget
## The crystal ball sees everybody who hides, and makes them slow.

const TIME := 14.0
const SOUND: Array = ["crystal", -4.0, 0.7]
const COLOR := Color("#c79bff")
const RING := 7.0
const MODEL := "gadget_orb"
const SIZE := 1.1

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 0.8), 4.0, 7.0)
	return true


func good(_enemy: BattleFighter) -> bool:
	return enemies(me.at, 7.0).size() >= 1


func move(thing: Thing, _delta: float) -> void:
	for who in battle.fighters:
		if who.team != me.team and who.playing():
			who.seen = maxf(who.seen, 0.3)
			who.hidden = 0.0
			who.cover = 0.0
			if who.safe <= 0.0 and who.at.distance_to(thing.at) < thing.radius:
				who.slow = maxf(who.slow, 0.3)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.06 * sin(thing.age * 4.0) + 0.06
	if int(thing.age * 1.5) != thing.count:
		thing.count = int(thing.age * 1.5)
		effects.ring(thing.at, 6.0, Color("#c79bff"), 0.8)
		for who in enemies(thing.at, 99.0):
			effects.ring(who.at, 1.3, Color("#e6b3ff"), 0.6)
