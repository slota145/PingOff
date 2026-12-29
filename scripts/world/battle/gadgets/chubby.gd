extends BattleGadget
## A trampoline: whoever is a friend and runs onto it flies over everything.

const TIME := 13.0
const WHEN := "chase"
const SOUND: Array = ["boing", -5.0, 0.7]
const COLOR := Color("#5fb5ff")
const MODEL := "house/minitramp"
const SIZE := 0.62

func use(to: Vector2) -> bool:
	var thing := put(me.at, 9.0, 0.8)
	thing.marks = 1 << me.index
	jump(me, to.normalized() * 4.6, 0.75)
	return true


func move(thing: Thing, _delta: float) -> void:
	for who in friends(thing.at, thing.radius):
		if who.leap <= 0.0 and who.dash <= 0.0 and who.velocity.length_squared() > 2.0 and thing.age > 0.8:
			jump(who, who.velocity.normalized() * 4.6, 0.75)
			thing.count += 1
			if effects:
				sound("boing", -7.0, 0.8)


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.scale.y *= 1.0 + 0.25 * sin(thing.age * 22.0) * exp(-thing.age * 3.0)
