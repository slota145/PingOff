extends BattleKitchen
## Kacha hits a fried egg with her pan - bonk! - and it lies on the snow for a moment, slippery like soap. Her star: a giant pan over the aimed
## place shakes out steaming dumplings: the enemies get them on the head, the hungry friends into the beak.

const THROW := {"snow": 8.0, "speed": 4.1, "load": 1.8, "pause": 0.42, "range": 8.4, "aim": "spot",
	"throw": [{"do": "shots", "shot": {"way": "lob", "look": "kacha_egg", "fly": 9.5, "size": 0.34, "damage": 2.0, "splash": 1.3, "push": 2.0, "leave": {"radius": 1.0, "seconds": 1.9, "slip": 0.6, "look": "kacha_egg"}}}]}
const STAR := {"need": 11.0, "aim": "spot", "reach": 7.5, "long": 1.9, "blocks": [{"do": "own"}, {"do": "own", "at": 0.50, "times": 12, "every": 0.11, "fall": true}]}
const LOOKS := {"kacha_egg": ["fried_egg", 0.32, "spin", ["#ffffff"]], "kacha_dumpling": ["dumpling", 0.30, "tumble", ["#ffffff"]]}
const POOLS := {"kacha_egg": Color(1.0, 0.95, 0.70, 0.55)}
const SPLATS := {"kacha_egg": [Color("#fff4c8"), "pancake_splat", -13.0, 1.35], "kacha_dumpling": [Color("#f8e2ae"), "plop", -16.0, 1.0]}
const CLIPS: Array[String] = ["pan_bonk", "pancake_splat", "sizzle", "munch", "plop"]
const THROW_SOUND: Array = ["pan_bonk", -8.0, 1.1]
const STAR_SOUND: Array = ["pan_bonk", -2.0, 0.6]
const THROW_MOVE := "swing"
const STAR_MOVE := "serve"
const FALLING := {"look": "kacha_dumpling", "own": true, "fall": true, "fly": 9.0, "size": 0.36, "damage": 1.05, "splash": 1.1, "slow": 0.6}
const FED := {"look": "kacha_dumpling", "fly": 8.0, "size": 0.36, "damage": 0.0, "feed": 1.8}
## The pan: metres over the snow, radius of the rain, seconds.
const HIGH := 3.1
const AREA := 1.8
const LONG := 2.2

var _spot := Vector2.ZERO
var _age := 99.0
var _fed := 0
var _pan: Node3D
var _food: Node3D
var _steam: Array[CPUParticles3D] = []
var _eggs: Array[Node3D] = []
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, turn: int) -> void:
	if not block.has("fall"):
		_age = 0.0
		_fed = 0
		_spot = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.5)
		return
	if turn % 3 == 1:
		for friend in friends():
			if friend.health < friend.most - 0.3 and not _fed & (1 << friend.index):
				_fed |= 1 << friend.index
				lob(_spot, friend.at + friend.velocity * 0.5, FED, true)
				return
	var out := Vector2.from_angle(turn * 2.4 + battle.random.randf() * 0.7) * AREA * me.star_more * sqrt((turn + 0.3) / 12.0)
	var shot := battle._shoot(me, FALLING, _spot + Vector2(0, -0.45) + out * 0.4, Vector2.ZERO, 0.50)
	shot.way = BattleShot.LOB
	shot.to = battle.arena.keep_in(_spot + out, 0.3)


func fly(shot: BattleShot, _delta: float) -> void:
	KitBits.drop(battle, shot, HIGH - 0.2)


func burst(shot: BattleShot) -> void:
	if not shot.spec.has("feed"):
		return
	for friend in friends():
		if friend.at.distance_to(shot.at) < 1.4 and friend.health < friend.most:
			friend.health = minf(friend.most, friend.health + float(shot.spec.feed) * me.star_more)
			battle.healed.emit(friend)


func step(delta: float) -> void:
	_age += delta


func fallen() -> void:
	_age = 99.0


# --- the pictures ---

func ready() -> void:
	_pan = prop("dumpling_pan")
	_food = _pan.find_child("Food", true, false) as Node3D
	for i in 3:
		_eggs.append(prop("fried_egg"))
	for amount: int in [16, 12]:
		var steam := spray(bead(Color(1, 1, 1), 0.5), amount, 1.1, 0.55, 1.4, 25.0, 0.8, 0.7)
		steam.material_override = BattleMeshes.film(Color(1, 1, 1, 0.30))
		_steam.append(steam)


func show(delta: float) -> void:
	_time += delta
	_pan.visible = _age < LONG and on()
	for steam in _steam:
		steam.emitting = _pan.visible and _age < LONG - 0.4
	if _pan.visible:  # it comes flying, tips over and shakes
		var size := KitBits.pop(_age, LONG - _age, 5.0) * 1.20 * me.star_more
		var tip := smoothstep(0.25, 0.55, _age) * smoothstep(LONG, LONG - 0.35, _age)
		var shake := sin(_time * 38.0) * tip
		_pan.position = spot3(_spot + Vector2(0.10 * shake, -0.80), HIGH + 0.10 * shake)
		_pan.rotation = Vector3(0.72 * tip + 0.05 * shake, 0.35, 0.10 * sin(_time * 19.0) * tip)
		_pan.scale = Vector3.ONE * size
		_food.scale = Vector3.ONE * lerpf(1.0, 0.55, smoothstep(0.5, 1.8, _age))
		for steam in _steam:
			steam.position = _pan.position + Vector3(0, 0.5, 0)
	var used := 0
	for zone in battle.zones:  # the eggs that lie on the snow
		if used < _eggs.size() and zone.alive and zone.look == "kacha_egg" and zone.owner == me and not battle.over:
			var age := zone.long - zone.left
			var egg := _eggs[used]
			var flat := 0.30 * sin(clampf(age * 6.0, 0.0, 1.0) * PI)
			egg.position = spot3(zone.at, 0.10)
			egg.rotation = Vector3(0.10, zone.at.x * 3.0, 0)
			egg.scale = Vector3(1.0 + flat, 1.0 - flat, 1.0 + flat) * 2.1 * clampf(zone.left * 4.0, 0.01, 1.0)
			egg.show()
			used += 1
	for i in range(used, _eggs.size()):
		_eggs[i].hide()


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "shots":  # stars where the pan hits
		var at := me.at + me.show_way * 0.55
		effects.puff(spot3(at, 0.9), Color("#ffd84a"), 0.07, 4.0, 0.35, false, 85.0)
	elif what.has("fall"):
		sound("plop", -16.0, 1.3, 45, _spot)
	else:
		sound("sizzle", -6.0, 1.0)
		effects.ring(_spot, AREA, Color("#ffcf6b"), 0.6)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"swing":  # back with the pan, and bonk
			m.to(0.05, {"twist": 0.75, "fwd_l": 0.5, "lift_l": 1.25, "bend": -0.10, "squash": -0.05, "grip": 1.0}, PenguinMove.OUT)
			m.to(0.08, {"twist": -0.70, "fwd_l": 1.55, "lift_l": 0.75, "bend": 0.16, "jaw": 0.9, "joy": 1.0, "lift_r": 0.9}, PenguinMove.OUT)
			m.wait(0.12)
			m.to(0.14, {"twist": -0.45, "bend": 0.05})
			m.rest(0.26, PenguinMove.BACK)
		"serve":  # dinner is ready!
			m.to(0.10, {"squash": -0.18, "nod": 0.12, "lift_l": 0.3}, PenguinMove.OUT)
			m.to(0.16, {"y": 0.26, "squash": 0.12, "lift": 2.0, "nod": -0.22, "joy": 1.0, "jaw": 1.0}, PenguinMove.OUT)
			m.to(0.13, {"y": 0.0, "squash": -0.10}, PenguinMove.IN)
			for i in 5:
				m.to(0.10, {"lift_l": 1.5, "squash": -0.04, "tilt": 0.08 if i % 2 == 0 else -0.08})
				m.to(0.10, {"lift_l": 2.0, "squash": 0.05})
			m.rest(0.28)
		_:
			return null
	return m
