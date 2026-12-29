extends BattleGadget
## He plants a bush: a hiding place for the whole team.

const TIME := 14.0
const WHEN := "danger"
const SOUND: Array = ["bush_rustle", -2.0, 1.0]
const COLOR := Color("#8fe07a")
const RING := 2.0
const MODEL := "gadget_greenbush"
const SIZE := 1.35

func use(_to: Vector2) -> bool:
	put(spot(Vector2.ZERO), 9.0, 1.45)
	me.seen = 0.0
	return true


func move(thing: Thing, delta: float) -> void:
	for who in friends(thing.at, thing.radius):
		who.cover = maxf(who.cover, 0.15)
		mend_slowly(who, delta)


func mend_slowly(who: BattleFighter, delta: float) -> void:
	who.health = minf(who.most, who.health + 0.6 * delta)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.rotation.z = 0.05 * sin(thing.age * 5.0)
	if battle.fighters[0].team == me.team and battle.fighters[0].at.distance_to(thing.at) < thing.radius:  # one still sees oneself
		node.position.y = -0.55
		node.scale *= 1.1
