extends BattleGadget
## An egg hatches, and the little dino runs after the nearest rival.

const TIME := 15.0
const SOUND: Array = ["egg_crack", -3.0, 1.1]
const CLIPS: Array[String] = ["kart_roar"]
const COLOR := Color("#a8e87a")
const MODEL := "gadget_babydino"
const SIZE := 1.15

var _egg: Node3D

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 0.9), 7.0, 0.8)
	return true


func move(thing: Thing, delta: float) -> void:
	if thing.age < 0.6:
		return
	var best: BattleFighter = null
	var least := 9.0
	for who in enemies(thing.at, least):
		var far := who.at.distance_to(thing.at)
		if who.visible and far < least:
			least = far
			best = who
	var to := (best.at if best else me.at) - thing.at
	thing.velocity = thing.velocity.lerp(to.limit_length() * 5.2 if best or to.length() > 1.4 else Vector2.ZERO, 1.0 - exp(-7.0 * delta))
	thing.at = battle.arena.keep(thing.at + thing.velocity * delta, 0.3)
	if thing.velocity.length_squared() > 0.2:
		thing.angle = look_to(thing.velocity)
	thing.velocity = thing.velocity if best == null or least > 0.75 else thing.velocity * 0.6
	if best and least < 0.95 and thing.age - thing.count * 0.01 > 0.9:
		battle._strike(best, 0.9, to, 5.0, me, false)
		thing.count = int((thing.age + 0.2) * 100.0)  # not again at once
		thing.velocity = -to.normalized() * 3.0
		if effects:
			sound("kart_roar", -11.0, 1.7)


func ready() -> void:
	super()
	_egg = prop("gadget_dinoegg")


func show(delta: float) -> void:
	super(delta)
	_egg.visible = battle != null and not battle.over and not things.is_empty() and things[0].age < 0.6
	if _egg.visible:
		_egg.position = _nodes[0].position
		_egg.rotation.z = 0.25 * sin(things[0].age * 38.0)
		_nodes[0].visible = false


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.12 * absf(sin(thing.age * 13.0))
	(node.find_child("LegL", true, false) as Node3D).rotation.x = 0.8 * sin(thing.age * 13.0)
	(node.find_child("LegR", true, false) as Node3D).rotation.x = -0.8 * sin(thing.age * 13.0)
	(node.find_child("Tail", true, false) as Node3D).rotation.y = 0.5 * sin(thing.age * 9.0)
