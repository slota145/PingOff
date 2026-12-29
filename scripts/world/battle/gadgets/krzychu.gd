extends BattleGadget
## A net: whoever it falls on stays there for a moment.

const TIME := 13.0
const AIM := "enemy"
const WHEN := "chase"
const SOUND: Array = ["throw", -4.0, 0.7]
const CLIPS: Array[String] = ["creak"]
const COLOR := Color("#dcb07a")
const MODEL := "gadget_net"
const SIZE := 1.15
const FLY := 0.55

func use(to: Vector2) -> bool:
	var thing := put(me.at, 2.4, 1.35, Vector2.ZERO)
	thing.velocity = (battle.arena.keep_in(me.at + to.limit_length(6.5), 0.4) - me.at) / FLY
	return true


func move(thing: Thing, delta: float) -> void:
	if thing.age < FLY:
		thing.at += thing.velocity * delta
	elif thing.count == 0:
		thing.count = 1
		for who in enemies(thing.at, thing.radius):
			if who.safe <= 0.0:
				battle._strike(who, 0.8, Vector2.RIGHT, 0.0, me, false)
				who.rooted = maxf(who.rooted, 1.7)
				who.velocity = Vector2.ZERO
		if effects:
			effects.ring(thing.at, 1.5, Color("#ffe0b0"), 0.35)
			sound("creak", -7.0, 1.4)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var t := minf(1.0, thing.age / FLY)
	node.position.y = 0.5 + 2.6 * sin(t * PI) if t < 1.0 else 0.0
	node.rotation.y = thing.age * 7.0 if t < 1.0 else FLY * 7.0
	node.scale = Vector3(1, 1.9 if t >= 1.0 else 0.8, 1) * (0.5 + 0.65 * t) * minf(1.0, thing.left * 5.0)
