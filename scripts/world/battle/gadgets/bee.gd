extends BattleGadget
## A hive: the little bees chase whoever comes too near.

const TIME := 16.0
const WHEN := "near"
const SOUND: Array = ["swarm", -5.0, 1.2]
const COLOR := Color("#ffd84d")
const RING := 3.4
const MODEL := "gadget_hive"
const SIZE := 1.0
const BEES := 5

var _bees: Array[Node3D] = []
var _bee_at: Array[Vector3] = []

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 0.9), 8.0, 3.4)
	return true


func move(thing: Thing, _delta: float) -> void:
	var best: BattleFighter = null
	var least := thing.radius
	for who in enemies(thing.at, thing.radius):
		if who.at.distance_to(thing.at) < least:
			least = who.at.distance_to(thing.at)
			best = who
	thing.who = best
	if best and thing.age > 0.8 + thing.count * 0.75:
		thing.count = int(thing.age / 0.75)
		battle._strike(best, 0.65, best.at - thing.at, 3.0, me, false)


func gone(thing: Thing) -> void:
	thing.who = null


func ready() -> void:
	super()
	for i in BEES:
		_bees.append(prop("beelet"))
		_bee_at.append(Vector3.ZERO)


func show(delta: float) -> void:
	super(delta)
	var on := battle != null and not battle.over and not things.is_empty()
	for i in BEES:
		_bees[i].visible = on
		if on:
			var thing := things[0]
			var middle := Vector3(thing.at.x, 0.9, thing.at.y) if thing.who == null else Vector3(thing.who.at.x, 0.9, thing.who.at.y)
			var goal := middle + Vector3(cos(_clock * 5.0 + i * 1.3), 0.4 * sin(_clock * 7.0 + i), sin(_clock * 5.0 + i * 1.3)) * 0.75
			if thing.age < 0.1:
				_bee_at[i] = middle
			var was := _bee_at[i]
			_bee_at[i] = was.lerp(goal, 1.0 - exp(-7.0 * delta))
			_bees[i].position = _bee_at[i]
			var way := _bee_at[i] - was
			_bees[i].rotation.y = atan2(way.x, way.z)
			_bees[i].scale = Vector3.ONE * minf(1.0, thing.left * 4.0 + 0.01)
