extends BattleKit
## Waldek, the strongman: a heavy dumbbell rolls over the snow through everybody in its way and pushes them aside. His star: he takes a huge block
## of ice, lifts it over his head and smashes it on the ground: a shock wave, everybody bounces, and pieces of ice fly all around.

const THROW := {"snow": 10.0, "speed": 4.5, "load": 1.35, "pause": 0.45, "range": 7.8, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "waldek_dumbbell", "fly": 9.0, "size": 0.46, "damage": 2.2, "push": 8.0, "pierce": true, "roll": true}}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 3.4, "long": 1.2, "blocks": [{"do": "own"}]}
const LOOKS := {"waldek_dumbbell": ["dumbbell", 0.36, "axle", ["#ffffff"]], "waldek_ice": ["waldek_shard", 0.24, "tumble", ["#ffffff", "#d8f3ff"]]}
const SPLATS := {"waldek_dumbbell": [Color("#f4f9ff"), "iron_clang", -13.0, 1.15], "waldek_ice": [Color("#c9efff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["iron_clang", "strong_grunt", "boss_shatter", "ice_grow", "giant_roll"]
const THROW_SOUND: Array = ["iron_clang", -12.0, 0.8]
const STAR_SOUND: Array = ["strong_grunt", -3.0, 1.0]
const THROW_MOVE := "waldek_bowl"
const STAR_MOVE := "waldek_smash"
## The block is over his head, and it comes down (seconds after the button).
const UP := 0.50
const DOWN := 0.92
const WIDE := 3.5
const SHARD := {"look": "waldek_ice", "fly": 9.5, "size": 0.27, "damage": 0.7, "push": 3.0}
const SHARDS := 9

var _age := 99.0
var _way := Vector2.RIGHT
var _done := false
var _seen := true
var _at := Vector2.ZERO
var _cube: Node3D
var _shade: MeshInstance3D
var _dust := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_age = 0.0
	_done = false
	_seen = false
	_way = me.show_way


func fallen() -> void:
	if not _done:
		_age = 99.0
		_seen = true


func step(delta: float) -> void:
	_age += delta
	if _done or _age > 9.0:
		return
	me.facing = _way
	if _age >= DOWN:
		_smash()


func _smash() -> void:
	_done = true
	_at = battle.arena.keep_in(me.at + _way * 0.95, 0.4)
	for who in enemies():
		var far := who.at.distance_to(_at)
		if far < WIDE * me.star_more:
			battle._touch_with(who, {"slow": 1.4, "dizzy": 0.8})
			battle._strike(who, (2.7 if far < 1.9 else 1.9) * me.star_more, who.at - _at if far > 0.3 else _way, 12.0, me, false)
	for i in SHARDS:
		var out := Vector2.from_angle(i * TAU / SHARDS + 0.2)
		battle._shoot(me, SHARD, _at + out * 0.4, out * float(SHARD.fly), 0.45)


# --- the pictures ---

func ready() -> void:
	_cube = prop("waldek_block")
	_shade = piece(BattleMeshes.disc(0.0, 0.35, 28), BattleMeshes.film(Color(0.14, 0.27, 0.50, 0.45)))


## Where the block is: out of the snow before his feet, over his head, down again.
func _place(t: float) -> Vector3:
	var low := Vector3(_way.x * 0.95, 0.50, _way.y * 0.95)
	var high := Vector3(-_way.x * 0.05, 2.12, -_way.y * 0.05)
	if t < UP:
		var k := smoothstep(0.16, UP, t)
		return low.lerp(high, k) + Vector3(_way.x, 0, _way.y) * 0.45 * sin(k * PI)
	if t < DOWN - 0.13:
		return high + Vector3(0.03 * sin(t * 60.0), 0.05 * sin((t - UP) * 14.0), 0)
	var f := clampf((t - DOWN + 0.13) / 0.13, 0.0, 1.0)
	return high.lerp(low, f * f) + Vector3(_way.x, 0, _way.y) * 0.55 * sin(f * PI)


func show(delta: float) -> void:
	var lifting := on() and _age < DOWN
	_cube.visible = lifting
	_shade.visible = lifting
	if lifting:
		var place := _place(_age)
		var size := KitBits.pop(_age, 9.0, 7.0) * 0.92 * minf(1.15, me.star_more)
		_cube.position = Vector3(me.at.x, 0, me.at.y) + place
		_cube.rotation = Vector3(-0.10 * smoothstep(0.2, UP, _age), atan2(_way.x, _way.y), 0)
		_cube.scale = Vector3.ONE * size
		_shade.position = Vector3(_cube.position.x + 0.05, 0.05, _cube.position.z + 0.05)
		_shade.scale = Vector3(1.05, 1, 1.05) * (1.0 - 0.16 * place.y)
		if _age < 0.1:
			effects.puff(Vector3(_cube.position.x, 0.2, _cube.position.z), Color("#f4faff"), 0.10, 3.6, 0.5)
	if _done and not _seen:
		_seen = true
		if not battle.over:
			_broken()
	_dust -= delta
	if _dust > 0.0:
		return
	_dust = 0.06
	for shot in battle.shots:  # the dumbbell ploughs through the snow
		if shot.alive and shot.owner == me and shot.look == "waldek_dumbbell":
			var back := -shot.velocity.normalized()
			effects.puff(Vector3(shot.at.x + back.x * 0.3, 0.1, shot.at.y + back.y * 0.3), Color("#f4faff"), 0.075, 2.8, 0.4, false, 45.0, Vector3(back.x, 1.2, back.y))


func _broken() -> void:
	var here := Vector3(_at.x, 0.3, _at.y)
	effects.puff(here, Color("#f4faff"), 0.16, 9.0, 0.8, true, 88.0)
	effects.puff(here, Color("#9fdcf8"), 0.12, 7.5, 0.8, true, 60.0)
	for i in 3:
		effects.ring(_at, (WIDE + 0.3) * me.star_more * (1.0 - 0.22 * i), [Color.WHITE, Color("#8fd8ff"), Color.WHITE][i], 0.40 + 0.14 * i)
	sound("boss_shatter", -1.0, 1.0, 45, _at)
	sound("iron_clang", -9.0, 0.6, 45, _at)
	for one in actors:  # the ground shakes
		if one.fighter != me and one.fighter.playing() and one.fighter.at.distance_to(_at) < WIDE + 1.2:
			one.hop(0.75 if one.fighter.team != me.team else 0.3, 0.5)


func block(_what: Dictionary, _where: Vector2) -> void:
	if me.show_star:
		sound("ice_grow", -10.0, 1.4)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"waldek_bowl":  # down on one knee, and it rolls
			m.to(0.07, {"bend": 0.46, "nod": -0.10, "squash": -0.12, "fwd_r": 1.3, "lift_r": 0.3, "twist": 0.35, "fwd_l": -0.5, "lift_l": 0.7}, PenguinMove.OUT)
			m.to(0.12, {"fwd_r": 2.1, "lift_r": 0.45, "twist": 0.55, "bend": 0.34, "jaw": 0.5, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.08)
			m.rest(0.26, PenguinMove.BACK)
		"waldek_smash":
			m.to(0.12, {"bend": 0.45, "nod": -0.05, "squash": -0.18, "fwd": 1.25, "lift": 0.45}, PenguinMove.OUT)
			m.wait(0.05)
			m.to(0.30, {"bend": -0.06, "squash": 0.10, "fwd": 0.0, "lift": 2.55, "flame": 0.9, "nod": -0.20, "shut": 1.0}, PenguinMove.OUT)
			for i in 3:
				m.to(0.09, {"tilt": 0.05 if i % 2 == 0 else -0.05, "shut": 0.0, "jaw": 0.5})
			m.to(0.05, {"bend": -0.18, "squash": 0.14, "tilt": 0.0}, PenguinMove.OUT)
			m.to(0.13, {"bend": 0.62, "squash": -0.16, "fwd": 1.5, "lift": 0.5, "flame": 0.0, "nod": 0.0, "jaw": 1.0}, PenguinMove.IN)
			m.to(0.16, {"y": 0.10, "bend": 0.2, "squash": 0.05, "fwd": 0.0, "lift": 1.42, "flame": 1.8, "joy": 1.0, "jaw": 0.3}, PenguinMove.OUT)
			m.to(0.10, {"y": 0.0, "bend": -0.05}, PenguinMove.IN)
			m.wait(0.35)
			m.rest(0.25)
		_:
			return null
	return m
