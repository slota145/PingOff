extends BattleGadget
## If it fits, I sits: in a cardboard box nobody sees him.

const TIME := 12.0
const WHEN := "danger"
const SOUND: Array = ["catfish_purr", -3.0, 1.1]
const CLIPS: Array[String] = ["kitten_mew"]
const COLOR := Color("#e0b27c")
const WEAR: Array = ["gadget_catbox", 0.0, 0.0, 1.05]
const LONG := 5.0

func use(_to: Vector2) -> bool:
	me.cover = LONG
	me.veil = LONG
	me.seen = 0.0
	mend(me, 2.0)
	return true


func live(_delta: float) -> void:
	if me.veil > 0.0 and me.seen > 0.9 and me.cover < LONG - 0.1:  # thrown or hit: out of the box
		me.veil = 0.0
		me.cover = 0.0
		me.fast = maxf(me.fast, 1.2)
		if effects:
			effects.puff(Vector3(me.at.x, 0.6, me.at.y), Color("#c8935a"), 0.10, 5.0, 0.6, true, 80.0)
			sound("kitten_mew", -6.0)


func worn() -> float:
	return me.veil


func picture_worn(node: Node3D, _delta: float) -> void:
	node.rotation.y = 0.35  # the two eyes look at whoever plays
	node.position.y = 0.09 * absf(sin(_clock * 12.0)) * float(me.velocity.length_squared() > 1.0)
	node.rotation.z = 0.05 * sin(_clock * 12.0) * float(me.velocity.length_squared() > 1.0)
