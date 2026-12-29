extends BattleGadget
## A rubber duck: QUEEEAK! Everybody runs away from it.

const TIME := 14.0
const AIM := "enemy"
const WHEN := "near"
const SOUND: Array = ["duck", -2.0, 1.3]
const COLOR := Color("#ffe14d")
const RING := 4.0
const MODEL := "gadget_ducky"
const SIZE := 1.15

func use(to: Vector2) -> bool:
	put(spot(to.limit_length(1.2)), 2.4, 4.0).angle = 0.4
	return true


func move(thing: Thing, _delta: float) -> void:
	if thing.age > 0.1 + thing.count * 0.8 and thing.count < 3:
		thing.count += 1
		for who in enemies(thing.at, thing.radius):
			scare(who, thing.at, 1.0)
			if thing.count == 1:
				battle._strike(who, 0.5, who.at - thing.at, 4.0, me, false)
		if effects:
			effects.ring(thing.at, thing.radius, Color("#ffe88a"), 0.45)
			if thing.count > 1:
				sound("duck", -5.0, 1.4 + 0.1 * thing.count)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var t := fmod(thing.age, 0.8)
	node.scale *= Vector3(1.0 + 0.25 * exp(-t * 6.0) * sin(t * 30.0), 1.0 - 0.3 * exp(-t * 6.0) * sin(t * 30.0), 1.0 + 0.25 * exp(-t * 6.0) * sin(t * 30.0))
