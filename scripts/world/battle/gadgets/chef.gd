extends BattleGadget
## A pot of hot soup: friends beside it get their hearts back.

const TIME := 16.0
const WHEN := "hurt"
const SOUND: Array = ["soup", -5.0, 1.0]
const COLOR := Color("#ffb35a")
const RING := 2.5
const MODEL := "gadget_soup"
const SIZE := 1.1
const POOLS := {"broth": Color(1.0, 0.78, 0.35, 0.42)}
const SMELL := {"radius": 2.4, "seconds": 6.0, "heal": 0.62, "stick": 0.0}

func use(to: Vector2) -> bool:
	var at := spot(to.normalized() * 0.9)
	put(at, 6.0, 2.4)
	battle._pour(me, at, SMELL, "broth")
	return true


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.rotation.z = 0.05 * sin(thing.age * 7.0)
	if int(thing.age * 5.0) != thing.count:
		thing.count = int(thing.age * 5.0)
		effects.puff(node.position + Vector3(0, 0.75, 0), Color(1, 1, 1, 0.8), 0.07, 1.2, 0.9, false, 25.0, Vector3.UP, 0.8)
