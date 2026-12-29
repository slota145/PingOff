extends BattleGadget
## A big rainbow umbrella: everybody under it stays dry.

const TIME := 16.0
const WHEN := "danger"
const SOUND: Array = ["pillow_puff", -5.0, 1.3]
const CLIPS: Array[String] = ["boing"]
const COLOR := Color("#ffb3e0")
const RING := 2.4
const MODEL := "gadget_umbrella"
const SIZE := 1.15

func use(_to: Vector2) -> bool:
	put(spot(me.facing * 0.6), 5.0, 2.0)
	return true


func move(thing: Thing, _delta: float) -> void:
	if swallow(thing.at, thing.radius) > 0:
		thing.marks = int(thing.age * 100.0)
		if effects:
			sound("boing", -9.0, 1.6)


func ready() -> void:  # one sees who stands under it
	super()
	(_nodes[0].find_child("Cloth", true, false) as MeshInstance3D).material_override = BattleMeshes.film(Color(1, 1, 1, 0.5))


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.rotation.y = thing.age * 1.1
	var hit := maxf(0.0, 1.0 - (thing.age - thing.marks * 0.01) * 5.0) * float(thing.marks > 0)
	(node.find_child("Cloth", true, false) as Node3D).scale = Vector3(1.0 + 0.08 * hit, 1.0 - 0.2 * hit, 1.0 + 0.08 * hit)
