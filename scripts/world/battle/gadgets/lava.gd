extends BattleGadget
## A camp fire: beside it the snowballs roll themselves.

const TIME := 16.0
const SOUND: Array = ["fire", -5.0, 1.1]
const COLOR := Color("#ff9a4a")
const RING := 2.6
const MODEL := "decor/campfire"
const SIZE := 1.3

func use(to: Vector2) -> bool:
	put(spot(to.normalized() * 0.9), 6.5, 2.6)
	return true


func move(thing: Thing, _delta: float) -> void:
	for who in friends(thing.at, thing.radius):
		who.load_fast = maxf(who.load_fast, 0.2)
		who.slow = 0.0
		who.frozen = 0.0


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	for flame: Node3D in node.find_children("Flame*", "Node3D", true, false):
		flame.scale = Vector3(1, 1.0 + 0.22 * sin(thing.age * 11.0 + flame.get_index() * 1.9), 1)
	if int(thing.age * 1.6) != thing.count:
		thing.count = int(thing.age * 1.6)
		effects.ring(thing.at, thing.radius, Color("#ffc46a"), 0.6)
