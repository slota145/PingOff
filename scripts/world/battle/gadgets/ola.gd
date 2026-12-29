extends BattleGadget
## She tips out her bucket: a wall of foam swallows all the snowballs.

const TIME := 15.0
const AIM := "enemy"
const WHEN := "danger"
const SOUND: Array = ["foam_whirl", -5.0, 1.1]
const CLIPS: Array[String] = ["bubble_pop"]
const COLOR := Color("#e4f6ff")
const MODEL := "gadget_foamwall"
const SIZE := 1.05

func use(to: Vector2) -> bool:
	var way := to.normalized()
	put(battle.arena.keep_in(me.at + way * 1.5, 0.3), 4.2, 1.9).angle = way.angle() + PI / 2.0
	return true


func move(thing: Thing, _delta: float) -> void:
	if block_way(thing, thing.radius, false) > 0:
		thing.marks = int(thing.age * 100.0)
		if effects:
			sound("bubble_pop", -8.0, 1.0, 80)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var hit := maxf(0.0, 1.0 - (thing.age - thing.marks * 0.01) * 4.0) * float(thing.marks > 0)
	node.scale = node.scale * Vector3(1.0 + 0.02 * sin(thing.age * 5.0), 1.0 + 0.04 * sin(thing.age * 4.0) - 0.15 * hit, 1.0 + 0.2 * hit)
	if int(thing.age * 4.0) != thing.count:
		thing.count = int(thing.age * 4.0)
		var side := Vector2.from_angle(thing.angle) * thing.radius * sin(thing.count * 2.1)
		effects.puff(Vector3(thing.at.x + side.x, 1.0, thing.at.y + side.y), Color("#ffffff"), 0.05, 1.4, 0.8, false, 60.0, Vector3.UP, 0.8)
