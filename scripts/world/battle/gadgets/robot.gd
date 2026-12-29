extends BattleGadget
## A tiny robot walks along and mends whoever needs it.

const TIME := 17.0
const WHEN := "hurt"
const SOUND: Array = ["kart_robot", -6.0, 1.3]
const CLIPS: Array[String] = ["beep"]
const COLOR := Color("#9fe0ff")
const MODEL := "gadget_robotlet"
const SIZE := 1.15

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 1.0), 8.0, 1.6)
	return true


func move(thing: Thing, delta: float) -> void:
	var best := me
	var most := 0.05
	for who in friends(thing.at, 7.0):
		var hurt := 1.0 - who.health / who.most + (0.1 if who == me else 0.0)
		if hurt > most:
			most = hurt
			best = who
	var to := best.at - thing.at
	thing.at = battle.arena.keep(thing.at + to.limit_length() * minf(5.0, maxf(0.0, to.length() - 0.9) * 6.0) * delta, 0.3)
	if to.length_squared() > 0.1:
		thing.angle = lerp_angle(thing.angle, look_to(to), 1.0 - exp(-8.0 * delta))
	if best.playing() and to.length() < thing.radius and best.health < best.most:
		best.health = minf(best.most, best.health + 0.7 * delta)
		if int(thing.age * 1.4) != thing.count:
			thing.count = int(thing.age * 1.4)
			battle.healed.emit(best)
			if effects:
				sound("beep", -13.0, 1.6)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.05 * absf(sin(thing.age * 10.0))
	(node.find_child("Arm", true, false) as Node3D).rotation.x = 0.7 * sin(thing.age * 8.0)
