extends BattleGadget
## A seedling: a melon grows in the snow and bursts when a rival comes near.

const TIME := 12.0
const SOUND: Array = ["plop", -5.0, 0.8]
const CLIPS: Array[String] = ["melon_splat"]
const COLOR := Color("#8fe07a")
const MODEL := "wholemelon"
const MANY := 2
const SIZE := 1.0

func use(to: Vector2) -> bool:
	if things.size() >= 2:
		things.pop_front()
	put(spot(to.normalized() * 1.1), 14.0, 1.7)
	return true


func move(thing: Thing, _delta: float) -> void:
	if thing.age > 0.9 and not enemies(thing.at, thing.radius).is_empty():
		thing.count = 1
		thing.left = 0.0


func gone(thing: Thing) -> void:
	if thing.count == 1:
		blast(thing.at, 2.5, 2.0, 9.0)
	if effects:
		var here := Vector3(thing.at.x, 0.4, thing.at.y)
		effects.puff(here, Color("#ff5f6d"), 0.14, 6.5, 0.7, true, 85.0)
		effects.puff(here, Color("#5fc254"), 0.10, 5.0, 0.6, true, 80.0)
		effects.ring(thing.at, 2.5, Color("#ff8a94"), 0.4)
		sound("melon_splat", -4.0, 1.0, 45, thing.at)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var grown := smoothstep(0.0, 1.0, thing.age)
	node.scale = Vector3.ONE * maxf(0.05, grown) * (1.05 + 0.05 * sin(thing.age * 6.0))
	node.position.y = 0.36 * grown
