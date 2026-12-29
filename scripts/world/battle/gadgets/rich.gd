extends BattleGadget
## A piggy bank: it swallows snowballs, and then it bursts with coins.

const TIME := 18.0
const AIM := "enemy"
const SOUND: Array = ["coin", -5.0, 0.8]
const CLIPS: Array[String] = ["sack_burst"]
const COLOR := Color("#ffd84d")
const MODEL := "gadget_piggy"
const SIZE := 0.95

func use(to: Vector2) -> bool:
	var pig := put(spot(to.limit_length(1.5)), 4.5, 1.5)
	pig.angle = -0.9 * signf(to.x)
	battle.baits.append(pig)
	return true


func move(thing: Thing, _delta: float) -> void:
	var got := swallow(thing.at, thing.radius)
	thing.count += got
	if got > 0:
		thing.marks = int(thing.age * 100.0)
		if effects:
			sound("coin", -9.0, 1.0 + 0.1 * minf(thing.count, 8))


func gone(thing: Thing) -> void:
	battle.baits.erase(thing)
	blast(thing.at, 2.9, minf(2.6, 1.0 + 0.3 * thing.count), 10.0)
	if effects:
		for i in 3:
			effects.puff(Vector3(thing.at.x, 0.5, thing.at.y), Color("#ffd23c") if i < 2 else Color("#fff3a8"), 0.10 + 0.02 * i, 6.0 + 1.5 * i, 0.8, true, 70.0)
		effects.ring(thing.at, 2.9, Color("#ffe14d"), 0.45)
		sound("sack_burst", -3.0, 1.0, 45, thing.at)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.scale *= 1.0 + 0.05 * minf(thing.count, 8) + 0.18 * maxf(0.0, 1.0 - (thing.age - thing.marks * 0.01) * 5.0) * float(thing.marks > 0)
	if thing.left < 0.8:
		node.position.x += 0.05 * sin(thing.age * 60.0)
