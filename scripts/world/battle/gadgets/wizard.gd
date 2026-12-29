extends BattleGadget
## His hat stays where he was, and he jumps out of the air a bit farther on.

const TIME := 11.0
const WHEN := "danger"
const SOUND: Array = ["poof", -4.0, 1.2]
const CLIPS: Array[String] = ["wizard_star"]
const COLOR := Color("#8fb4ff")
const MODEL := "bighat"
const SIZE := 0.62

var _from := Vector2.ZERO

func use(to: Vector2) -> bool:
	_from = me.at
	var way := to.normalized()
	for far: float in [5.0, 4.2, 3.4, 2.6]:
		var there := battle.arena.keep_in(me.at + way * far, 0.5)
		if battle.arena.roomy(there, 0.45) or far == 2.6:
			me.at = battle.arena.keep(there, BattleFighter.RADIUS)
			break
	me.push = Vector2.ZERO
	me.safe = maxf(me.safe, 0.6)
	var hat := put(_from, 2.4, 0.8)
	battle.baits.append(hat)
	return true


func gone(thing: Thing) -> void:
	battle.baits.erase(thing)


func used() -> void:
	super()
	for at: Vector2 in [_from, me.at]:
		effects.puff(Vector3(at.x, 0.8, at.y), Color("#ffe27a"), 0.09, 4.5, 0.8, true, 180.0, Vector3.UP, 0.0)
	sound("wizard_star", -8.0)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.rotation.z = 0.15 * sin(thing.age * 9.0)
