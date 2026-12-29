extends BattleGadget
## A flying disc: it always comes back, and it brings a fish.

const TIME := 12.0
const AIM := "enemy"
const SOUND: Array = ["disc", -4.0, 1.0]
const CLIPS: Array[String] = ["dog_bark"]
const COLOR := Color("#ff8a80")
const MODEL := "gadget_frisbee"
const SIZE := 1.1
const WIDE := 8.0

var _fish: BattleRound.Fish

func use(to: Vector2) -> bool:
	_fish = null
	var least := WIDE
	for one in battle.fishes:
		var far := one.at.distance_to(me.at)
		if one.lying() and far < least and far > 1.0:
			least = far
			_fish = one
	var goal := _fish.at if _fish else me.at + to.normalized() * 6.0
	put(me.at, 2.6, 0.75, (goal - me.at).normalized() * 11.0).count = int(me.at.distance_to(goal) / 11.0 * 100.0)
	return true


func good(enemy: BattleFighter) -> bool:
	for one in battle.fishes:
		if one.lying() and one.at.distance_to(me.at) < WIDE and one.at.distance_to(me.at) > 2.0:
			return true
	return super(enemy)


## count = hundredths of a second until it turns back; angle above zero = on the way home.
func move(thing: Thing, delta: float) -> void:
	thing.at += thing.velocity * delta
	for who in enemies(thing.at, thing.radius):
		if not thing.marks & (1 << who.index):
			thing.marks |= 1 << who.index
			battle._strike(who, 1.2, thing.velocity, 5.0, me, false)
	if thing.angle == 0.0:
		if thing.age * 100.0 >= thing.count:
			thing.angle = 1.0
			thing.marks = 0
		return
	thing.velocity = (me.at - thing.at).normalized() * 12.0
	for one in battle.fishes:  # whatever lies on its way comes along
		if one.lying() and one.at.distance_squared_to(thing.at) < 1.0:
			one.from = one.at
			one.at = battle.arena.keep(me.at, 0.4)
			one.age = 0.0
			one.fly = 0.35
			one.high = 0.7
			battle.fish_out.emit(one)
	if thing.at.distance_squared_to(me.at) < 0.6 or not me.playing():
		thing.left = 0.0


func picture_of(node: Node3D, thing: Thing, _delta: float) -> void:
	node.position.y = 0.75
	node.rotation = Vector3(0.12, thing.age * 20.0, 0)
