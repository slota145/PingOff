extends BattleGadget
## A barrel rolls and rolls and pushes everybody aside.

const TIME := 12.0
const AIM := "enemy"
const SOUND: Array = ["sea_barrel", -4.0, 1.0]
const CLIPS: Array[String] = ["ball_roll"]
const COLOR := Color("#e0b27c")
const MODEL := "sea/barrel"
const SIZE := 0.62

func use(to: Vector2) -> bool:
	var way := to.normalized()
	put(me.at + way * 0.7, 1.7, 0.8, way * 8.0)
	return true


func used() -> void:
	super()
	sound("ball_roll", -8.0, 0.8)


func move(thing: Thing, delta: float) -> void:
	thing.at += thing.velocity * delta
	swallow(thing.at, 0.6)
	for who in enemies(thing.at, thing.radius + 0.35):
		if not thing.marks & (1 << who.index):
			thing.marks |= 1 << who.index
			battle._strike(who, 1.5, thing.velocity + (who.at - thing.at).normalized() * 6.0, 12.0, me, false)
	if battle.arena.outside(thing.at + thing.velocity.normalized() * 0.5) or battle.arena.touched(thing.at, 0.35) != -1:
		if effects:
			effects.puff(Vector3(thing.at.x, 0.5, thing.at.y), Color("#c8935a"), 0.10, 5.0, 0.6, true, 80.0)
			sound("sea_barrel", -8.0, 1.3, 45, thing.at)
		thing.left = 0.0


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	var axis := Vector3(thing.velocity.y, 0, -thing.velocity.x).normalized()
	var size := node.scale.x
	node.basis = Basis(axis, thing.age * 13.0) * Basis(Quaternion(Vector3.UP, axis)) * Basis.from_scale(Vector3.ONE * size)
	node.position.y = 0.42
	node.position -= node.basis.y * 0.5
