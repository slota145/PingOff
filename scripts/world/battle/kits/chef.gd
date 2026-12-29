extends BattleKitchen
## The chef: a pancake sticks to the beak of the one it hits, who staggers about and sees nothing. His star: a tower of pancakes with honey
## that serves everybody, the enemies in the face and the hungry friends into the beak.

const THROW := {"snow": 8.5, "speed": 4.2, "load": 1.4, "pause": 0.40, "range": 8.0, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "chef_pancake", "fly": 9.5, "size": 0.40, "damage": 2.15, "slow": 1.0, "dizzy": 1.1}}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 6.0, "long": 1.75, "blocks": [{"do": "own"}, {"do": "own", "at": 0.55, "times": 9, "every": 0.13, "serve": true}]}
const LOOKS := {"chef_pancake": ["pancake", 0.36, "spin", ["#ffffff"]]}
const POOLS := {"chef_honey": Color(1.0, 0.70, 0.08, 0.85)}
const SPLATS := {"chef_pancake": [Color("#ffc65a"), "pancake_splat", -13.0, 1.0]}
const CLIPS: Array[String] = ["pancake_splat", "pancake_stack", "munch"]
const THROW_SOUND: Array = ["throw", -13.0, 0.8]
const STAR_SOUND: Array = ["pancake_stack", -5.0, 1.0]
const STAR_MOVE := "raise"
const SERVED := {"look": "chef_pancake", "fly": 8.0, "size": 0.38, "damage": 1.3, "splash": 1.0, "slow": 0.8, "dizzy": 0.8}
const FED := {"look": "chef_pancake", "fly": 8.0, "size": 0.34, "damage": 0.0, "feed": 1.6}
const HONEY := {"radius": 1.6, "seconds": 2.6, "damage": 0.2, "stick": 0.6}
const STUCK := 1.1
const LONG := 2.3

var _spot: Vector2
var _left := 0.0
var _fed := 0
## Seconds a pancake still sticks to each beak.
var _stuck := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _faces: Array[Node3D] = []
var _tower: Node3D
var _cakes: Array[Node3D] = []
var _places := PackedVector3Array()
var _age := 9.0


func act(block: Dictionary, turn: int) -> void:
	if not block.has("serve"):
		_spot = battle.arena.keep(me.at + me.show_way * 1.15, 0.4)
		_left = LONG
		_fed = 0
		battle._pour(me, _spot, HONEY, "chef_honey")
		return
	if turn % 3 == 1:  # a friend is hungry
		for friend in friends():
			if friend.health < friend.most - 0.3 and not _fed & (1 << friend.index) and friend.at.distance_to(_spot) < 7.0:
				_fed |= 1 << friend.index
				lob(_spot, friend.at + friend.velocity * 0.5, FED, true)
				return
	var all := enemies().filter(func(who: BattleFighter) -> bool: return who.at.distance_to(_spot) < 7.5)
	var to := _spot + Vector2.from_angle(turn * 2.4) * 2.6
	if not all.is_empty():
		var who: BattleFighter = all[turn % all.size()]
		to = who.at + who.velocity * 0.45 + Vector2.from_angle(battle.random.randf() * TAU) * 0.5
	lob(_spot, battle.arena.keep_in(to, 0.3), SERVED, true)


func touched(_shot: BattleShot, who: BattleFighter) -> void:
	if who.playing() and who.dizzy > 0.0:
		_stuck[who.index] = STUCK


func burst(shot: BattleShot) -> void:
	if shot.spec.has("feed"):
		for friend in friends():
			if friend.at.distance_to(shot.at) < 1.4 and friend.health < friend.most:
				friend.health = minf(friend.most, friend.health + float(shot.spec.feed) * me.star_more)
				battle.healed.emit(friend)
	elif shot.splash > 0.0:
		for who in enemies():
			if who.at.distance_to(shot.at) < shot.splash and who.dizzy > 0.0:
				_stuck[who.index] = 0.8


func step(delta: float) -> void:
	_left -= delta
	for i in battle.fighters.size():
		_stuck[i] = maxf(0.0, _stuck[i] - delta) if battle.fighters[i].playing() else 0.0


func fallen() -> void:
	_left = 0.0


func ready() -> void:
	for i in battle.fighters.size():
		_faces.append(prop("pancake"))
	_tower = prop("pancaketower")
	for id: String in ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "Top"]:
		var cake := _tower.find_child(id, true, false) as Node3D
		_cakes.append(cake)
		_places.append(cake.position)


func show(delta: float) -> void:
	_age += delta
	for i in battle.fighters.size():
		var who := battle.fighters[i]
		_faces[i].visible = _stuck[i] > 0.0 and who.visible
		if _faces[i].visible:
			var slip := smoothstep(0.35, 0.0, _stuck[i])  # slides down at the end
			_faces[i].position = spot3(who.at + who.facing * (0.44 + 0.1 * slip), 1.04 - 0.75 * slip)
			_faces[i].basis = Basis(Vector3.UP, atan2(who.facing.x, who.facing.y)) * Basis(Vector3.RIGHT, PI / 2.0 - 0.3 - 0.5 * slip) * Basis.from_scale(Vector3.ONE * 0.92)
	_tower.visible = _left > 0.0 and going()
	if _tower.visible:
		_tower.scale = Vector3.ONE * clampf(_left * 4.0, 0.01, 1.0)
		_tower.rotation = Vector3(0.05 * sin(_age * 13.0), 0, 0.05 * sin(_age * 10.0))
		for i in _cakes.size():  # plop, plop, plop: one on another
			var t := clampf((_age - i * 0.065) / 0.16, 0.0, 1.0)
			_cakes[i].visible = t > 0.0
			_cakes[i].position = _places[i] + Vector3(0, 1.6 * (1.0 - t * t), 0)
			var flat := 0.35 * sin(clampf((_age - i * 0.065 - 0.16) / 0.15, 0.0, 1.0) * PI)
			_cakes[i].scale = Vector3(1.0 + flat * 0.4, 1.0 - flat, 1.0 + flat * 0.4)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own":
		return
	if what.has("serve"):
		sound("throw", -16.0, 1.2)
	else:
		_age = 0.0
		_tower.position = spot3(_spot)


static func move(what: String) -> PenguinMove:
	return gesture(what)
