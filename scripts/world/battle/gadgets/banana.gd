extends BattleGadget
## An inflatable banana: that must be him! And everybody throws at it.

const TIME := 17.0
const AIM := "enemy"
const WHEN := "danger"
const SOUND: Array = ["bubble_blow", -3.0, 0.8]
const CLIPS: Array[String] = ["kart_pop", "boing"]
const COLOR := Color("#ffe14d")
const MODEL := "gadget_bananatoy"
const SIZE := 1.05

func use(to: Vector2) -> bool:
	var toy := put(spot(to.limit_length(1.8)), 4.0, 0.6)
	toy.angle = -0.3 * signf(to.x)  # so that one sees its face
	battle.baits.append(toy)
	me.cover = maxf(me.cover, 0.9)
	me.seen = 0.0
	return true


func move(thing: Thing, _delta: float) -> void:
	if swallow(thing.at, thing.radius) > 0:
		thing.marks = int(thing.age * 100.0)
		if effects:
			sound("boing", -8.0, 1.3)


func gone(thing: Thing) -> void:
	battle.baits.erase(thing)
	blast(thing.at, 2.0, 0.9, 7.0)
	if effects:
		effects.puff(Vector3(thing.at.x, 0.7, thing.at.y), Color("#ffe14d"), 0.12, 6.0, 0.7, true, 180.0)
		effects.ring(thing.at, 2.3, Color("#fff08a"), 0.35)
		sound("kart_pop", -3.0, 0.9, 45, thing.at)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var t := thing.age - thing.marks * 0.01
	node.rotation.z = 0.08 * sin(thing.age * 4.0) + float(thing.marks > 0) * 0.5 * sin(t * 20.0) * exp(-t * 4.0)
