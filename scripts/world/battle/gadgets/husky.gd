extends BattleGadget
## A bone in the snow! The others just have to run there and look.

const TIME := 14.0
const AIM := "enemy"
const WHEN := "chase"
const SOUND: Array = ["paw_dig", -5.0, 1.0]
const CLIPS: Array[String] = ["dog_bark"]
const COLOR := Color("#ffe9c4")
const MODEL := "dogbone"
const SIZE := 1.7

func use(to: Vector2) -> bool:
	var at := spot(to.limit_length(3.6))
	put(at, 2.6, 5.0)
	for who in enemies(at, 5.5):
		lure(who, at, 2.0)
	return true


func used() -> void:
	super()
	sound("dog_bark", -9.0, 1.2)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.55 + 0.08 * sin(thing.age * 6.0)
	node.rotation = Vector3(0, thing.age * 1.5, 0.9)
	if int(thing.age * 2.0) != thing.count:
		thing.count = int(thing.age * 2.0)
		effects.ring(thing.at, 1.6, Color("#ffe9a0"), 0.5)
