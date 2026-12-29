extends BattleGadget
## A ball of wool rolls off and winds itself round somebody's feet.

const TIME := 11.0
const AIM := "enemy"
const WHEN := "chase"
const SOUND: Array = ["ball_roll", -6.0, 1.3]
const CLIPS: Array[String] = ["plush"]
const COLOR := Color("#ff7a80")
const MODEL := "gadget_wool"
const SIZE := 0.95

func use(to: Vector2) -> bool:
	put(me.at + to.normalized() * 0.6, 1.3, 0.75, to.normalized() * 8.5)
	return true


func move(thing: Thing, delta: float) -> void:
	if thing.who:  # wound round its feet
		thing.at = thing.who.at
		if not thing.who.playing():
			thing.left = 0.0
		return
	thing.at += thing.velocity * delta
	if battle.arena.touched(thing.at, 0.3) != -1:
		thing.left = minf(thing.left, 0.12)
		thing.velocity = Vector2.ZERO
	for who in enemies(thing.at, thing.radius):
		if who.safe <= 0.0:
			battle._strike(who, 1.3, thing.velocity, 2.0, me, false)
			who.rooted = maxf(who.rooted, 0.7)
			who.slow = maxf(who.slow, 2.8)
			thing.who = who
			thing.left = 2.8
			if effects:
				sound("plush", -6.0)
			return


func gone(thing: Thing) -> void:
	thing.who = null


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.42
	if thing.who:
		node.scale = Vector3(1.05, 0.45, 1.05)
		node.position.y = 0.22
		node.rotation.y = thing.age * 2.0
	else:
		node.basis = Basis(Vector3(thing.velocity.y, 0, -thing.velocity.x).normalized() if thing.velocity != Vector2.ZERO else Vector3.RIGHT, thing.age * 17.0).scaled(node.scale)
