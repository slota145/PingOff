extends BattleGadget
## A big fan: it blows snowballs and rivals away.

const TIME := 14.0
const AIM := "enemy"
const WHEN := "near"
const SOUND: Array = ["storm_blow", -6.0, 1.2]
const COLOR := Color("#bfe9ff")
const MODEL := "gadget_fan"
const SIZE := 1.05

func use(to: Vector2) -> bool:
	var way := to.normalized()
	var thing := put(spot(way * 0.8), 2.6, 5.2, way)
	thing.angle = look_to(way)
	return true


func move(thing: Thing, delta: float) -> void:
	for who in enemies(thing.at, thing.radius):
		var to := who.at - thing.at
		if absf(thing.velocity.angle_to(to)) < 0.55 and who.steady <= 0.0 and who.safe <= 0.0:
			who.push = who.push.move_toward(thing.velocity * 7.0, delta * 60.0)
			who.slow = maxf(who.slow, 0.2)
	for shot in battle.shots:
		if shot.alive and shot.team != me.team and not shot.heavy and shot.way == BattleShot.STRAIGHT and shot.at.distance_to(thing.at) < 3.6 and absf(thing.velocity.angle_to(shot.at - thing.at)) < 0.6:
			shot.alive = false
			battle.splat.emit(shot, shot.radius)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	(node.find_child("Blades", true, false) as Node3D).rotation.z = thing.age * 26.0
	if int(thing.age * 9.0) != thing.count:
		thing.count = int(thing.age * 9.0)
		var way := Vector3(thing.velocity.x, 0.05, thing.velocity.y)
		effects.puff(node.position + Vector3(0, 0.8, 0) + way * 0.5, Color("#e4f6ff"), 0.05, 9.0, 0.6, false, 16.0, way, 0.0)
