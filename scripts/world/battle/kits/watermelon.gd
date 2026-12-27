extends BattleKit
## The watermelon penguin: a melon flies in a high arch over the walls and bursts into slices that fly to all sides. Its star: a giant melon falls
## from the sky and breaks in two; slices and seeds fly, and friends near it have a slice, too.

const SLICE := {"look": "melonslice", "fly": 8.0, "size": 0.27, "damage": 0.8}
const PIP := {"look": "melonpip", "fly": 8.5, "size": 0.15, "damage": 0.4}
const THROW := {"snow": 9.0, "speed": 3.9, "load": 1.7, "pause": 0.42, "range": 7.6, "aim": "spot",
	"throw": [{"do": "shots", "shot": {"way": "lob", "look": "wholemelon", "fly": 9.5, "size": 0.38, "damage": 1.5, "splash": 1.15, "push": 3.0}}]}
const STAR := {"need": 9.0, "aim": "spot", "reach": 7.5, "long": 0.8, "blocks": [{"do": "own"}]}
const LOOKS := {"wholemelon": ["wholemelon", 0.34, "tumble", ["#ffffff"]], "melonslice": ["melonslice", 0.30, "wheel", ["#ffffff"]], "melonpip": ["", 0.15, "fly", ["#4a2c26", "#ff5564", "#2f1d1a"]]}
const SPLATS := {"wholemelon": [Color("#ff5f6c"), "melon_splat", -7.0, 1.0], "melonslice": [Color("#ff7f86"), "", 0.0, 1.0], "melonpip": [Color("#ff9aa0"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["melon_splat", "melon_giant", "munch", "fall_whistle"]
const THROW_SOUND: Array = ["throw", -11.0, 0.8]
const STAR_SOUND: Array = ["fall_whistle", -9.0, 1.0]
const THROW_MOVE := "heave"
const STAR_MOVE := "look_up"
## Seconds until the giant is down, until it is gone; how far it bumps and how far away friends still get a slice.
const DOWN := 0.75
const GONE := 2.7
const WIDE := 2.3
const PICNIC := 4.0

var _age := 9.0
var _spot := Vector2.ZERO
var _volleys := 0
var _melon: Node3D
var _halves: Array[Node3D] = []
var _shade: MeshInstance3D
var _juice: MeshInstance3D
var _shown := 9.0


# --- the rules ---

func burst(shot: BattleShot) -> void:
	if shot.look != "wholemelon":
		return
	var at := shot.at
	var hit := 0  # whoever got the melon does not get the slices as well
	for who in battle.fighters:
		if who.at.distance_to(at) < shot.splash:
			hit |= 1 << who.index
	for i in 6:
		_piece(SLICE, at, i * TAU / 6.0 + 0.3, 2.6, shot.from_star).marks = hit


func _piece(what: Dictionary, at: Vector2, turn: float, far: float, star: bool) -> BattleShot:
	var way := Vector2.from_angle(turn)
	var one := battle._shoot(me, what, at + way * 0.3, way * float(what.fly), far / float(what.fly))
	one.from_star = star
	return one


func act(_block: Dictionary, _turn: int) -> void:
	_spot = battle.arena.keep(me.at + me.show_way * me.show_far, 0.6)
	_age = 0.0
	_volleys = 0


func fallen() -> void:
	_age = 9.0


func step(delta: float) -> void:
	if _age > GONE:
		return
	var before := _age
	_age += delta
	if before < DOWN and _age >= DOWN:
		var hit := 0
		for who in enemies():
			if who.at.distance_to(_spot) < WIDE * me.star_more:
				hit |= 1 << who.index
				battle._strike(who, 2.5 * me.star_more, who.at - _spot, 8.0, me, false)
		for who in friends():
			if who.at.distance_to(_spot) < PICNIC and who.health < who.most:
				who.health = minf(who.most, who.health + 2.0)
				battle.healed.emit(who)
		for i in 8:
			_piece(SLICE, _spot, i * TAU / 8.0, 4.6, true).marks = hit
	while _volleys < 3 and _age >= DOWN + 0.22 + 0.22 * _volleys:
		for i in 9:
			_piece(PIP, _spot, (i + 0.33 * _volleys) * TAU / 9.0, 4.2, true)
		_volleys += 1


# --- the pictures ---

func ready() -> void:
	_melon = prop("giantmelon")
	_halves.assign([_melon.find_child("HalfL"), _melon.find_child("HalfR")])
	_shade = piece(BattleMeshes.disc(0.0, 0.45, 24), BattleMeshes.film(Color(0.16, 0.28, 0.50, 0.45)))
	_juice = piece(BattleMeshes.disc(0.0, 0.14, 26), BattleMeshes.film(Color(1.0, 0.42, 0.50, 0.55)))


func show(_delta: float) -> void:
	var age := _age if not battle.over else 9.0
	_melon.visible = age < GONE
	_shade.visible = age < DOWN
	_juice.visible = age > DOWN and age < GONE
	var at := Vector3(_spot.x, 0, _spot.y)
	if _shade.visible:
		_shade.position = at + Vector3(0, 0.05, 0)
		_shade.scale = Vector3.ONE * lerpf(0.4, 1.6, age / DOWN)
	if _melon.visible:
		var t := minf(1.0, age / DOWN)
		var after := maxf(0.0, age - DOWN)
		var open := 1.0 - pow(2.0, -7.0 * minf(1.0, after * 1.5)) * cos(after * 16.0) if after > 0.0 else 0.0
		var gone := maxf(0.01, 1.0 - smoothstep(GONE - 0.3, GONE, age))
		_melon.position = at + Vector3(0, 9.0 * (1.0 - t * t) + lerpf(1.1, 0.95, minf(1.0, open)), 0)
		_melon.scale = Vector3.ONE * 1.12 * gone
		_melon.rotation = Vector3(0.35, 1.2 * (1.0 - t), 0.5 * (1.0 - t))
		for i in 2:
			var side := 1.0 if i == 0 else -1.0
			_halves[i].position = Vector3(side * 0.62 * open, 0, 0)
			_halves[i].rotation.z = -side * 0.95 * open
	if _juice.visible:
		var wide := WIDE * smoothstep(DOWN, DOWN + 0.2, age) * (1.0 - smoothstep(GONE - 0.5, GONE, age))
		_juice.position = at + Vector3(0, 0.05, 0)
		_juice.scale = Vector3(maxf(0.01, wide), 1, maxf(0.01, wide * 0.9))
	if _shown < DOWN and age >= DOWN and age < GONE:
		sound("melon_giant", -3.0, 1.0, 100, _spot)
		effects.puff(Vector3(_spot.x, 0.6, _spot.y), Color("#ff5f6c"), 0.14, 7.5, 0.85, true, 75.0)
		effects.puff(Vector3(_spot.x, 0.1, _spot.y), Color("#f4faff"), 0.14, 6.0, 0.7, true, 86.0)
		effects.ring(_spot, WIDE, Color("#ff8f97"), 0.45)
		for who in friends():
			if who.at.distance_to(_spot) < PICNIC:
				sound("munch", -14.0, 1.2, 300, who.at)
				break
	_shown = age


static func mesh(_look: String) -> Mesh:  # a seed, or a drop of juice
	return BattleMeshes.put_together([[BattleMeshes._ball(0.15), Vector3.ZERO, Vector3(0.7, 0.5, 1.15), Color.WHITE]] as Array[Array])


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"heave":  # with both wings over the head
			m.to(0.05, {"lift": 1.7, "fwd": 1.0, "bend": -0.12, "squash": 0.06, "jaw": 0.8}, PenguinMove.OUT)
			m.to(0.10, {"lift": 0.7, "fwd": 1.7, "bend": 0.26, "squash": -0.06}, PenguinMove.OUT)
			m.rest(0.26, PenguinMove.BACK)
		"look_up":  # whee, it comes! Ducks, and then licks its beak
			m.to(0.12, {"lift": 1.9, "nod": -0.45, "bend": -0.15, "jaw": 0.9}, PenguinMove.OUT)
			m.wait(0.40)
			m.to(0.12, {"squash": -0.22, "lift": 0.8, "fwd": 1.8, "nod": 0.2, "shut": 1.0}, PenguinMove.OUT)
			m.wait(0.12)
			m.to(0.14, {"squash": 0.08, "lift": 1.7, "fwd": 0.2, "nod": -0.1, "shut": 0.0, "joy": 1.0}, PenguinMove.BACK)
			for i in 3:
				m.to(0.10, {"y": 0.16}, PenguinMove.OUT)
				m.to(0.10, {"y": 0.0}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
