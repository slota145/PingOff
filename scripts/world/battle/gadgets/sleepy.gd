extends BattleGadget
## His alarm clock: RRRING! Everybody near stands there stiff with fright.

const TIME := 14.0
const WHEN := "near"
const SOUND: Array = ["bell", -3.0, 1.5]
const COLOR := Color("#ffe14d")
const RING := 3.6
const MODEL := "gadget_alarm"
const SIZE := 1.1

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 0.8), 1.5, 3.4)
	return true


func move(thing: Thing, _delta: float) -> void:
	if thing.count < 3 and thing.age > 0.15 + thing.count * 0.45:
		thing.count += 1
		for who in enemies(thing.at, 3.4):
			if who.safe <= 0.0:
				who.rooted = maxf(who.rooted, 0.65)
				who.pause = maxf(who.pause, 0.65)
				who.dizzy = maxf(who.dizzy, 0.5)
				if thing.count == 1:
					battle._strike(who, 0.6, who.at - thing.at, 2.0, me, false)
		if effects:
			effects.ring(thing.at, 3.4, Color("#ffe14d"), 0.4)
			sound("bell", -7.0, 1.6)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.rotation.z = 0.22 * sin(thing.age * 55.0)
	node.position.y = 0.10 * absf(sin(thing.age * 28.0))
