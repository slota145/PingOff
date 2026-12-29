extends BattleGadget
## A piece of his castle: a wall nobody of the others gets through.

const TIME := 15.0
const AIM := "enemy"
const WHEN := "danger"
const SOUND: Array = ["build", -4.0, 0.9]
const CLIPS: Array[String] = ["shield_dong"]
const COLOR := Color("#c9d6e4")
const MODEL := "gadget_castlewall"
const SIZE := 1.0

func use(to: Vector2) -> bool:
	var way := to.normalized()
	put(battle.arena.keep_in(me.at + way * 1.4, 0.3), 5.5, 1.65).angle = way.angle() + PI / 2.0
	return true


func move(thing: Thing, _delta: float) -> void:
	if block_way(thing, thing.radius) > 0 and effects:
		sound("shield_dong", -13.0, 1.5, 120)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:  # grows out of the ground
	node.scale = Vector3.ONE
	node.position.y = -1.4 * (1.0 - smoothstep(0.0, 0.25, minf(thing.age, thing.left)))
