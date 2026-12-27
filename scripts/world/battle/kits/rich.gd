extends BattleKit
## The rich one: two coins hop over the snow and jump on from enemy to enemy, harder with every jump. His star: a huge sack falls down,
## bursts, coins hop to all sides, and every fish around comes to him.

const COIN := {"look": "fishcoin", "fly": 11.0, "size": 0.34, "damage": 0.75, "hop": 0.9, "chain": 2}
const THROW := {"snow": 8.0, "speed": 4.0, "load": 1.4, "pause": 0.36, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "times": 2, "every": 0.14, "wobble": 0.03, "shot": COIN}]}
const STAR := {"need": 9.0, "aim": "spot", "reach": 7.5, "long": 1.15, "blocks": [{"do": "own"}, {"do": "magnet", "at": 1.1, "radius": 6.0}]}
const LOOKS := {"fishcoin": ["fishcoin", 0.32, "wheel", ["#ffffff"]]}
const SPLATS := {"fishcoin": [Color("#ffd84d"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["coin_hop", "sack_burst", "fall_whistle"]
const THROW_SOUND: Array = ["coin_hop", -12.0, 1.1]
const STAR_SOUND: Array = ["fall_whistle", -9.0, 1.15]
const THROW_MOVE := "flip"
const STAR_MOVE := "money"
## Seconds until the sack is down, until it bursts, until it is gone; how far it bumps.
const DOWN := 0.60
const BURST := 0.95
const GONE := 2.3
const WIDE := 2.2

var _age := 9.0
var _spot := Vector2.ZERO
var _sack: Node3D
var _heap: Node3D
var _shade: MeshInstance3D
var _fountain: CPUParticles3D
var _shown := 9.0


# --- the rules ---

func touched(shot: BattleShot, _who: BattleFighter) -> void:
	if shot.look == "fishcoin":
		shot.damage *= 1.25


func act(_block: Dictionary, _turn: int) -> void:
	_spot = battle.arena.keep(me.at + me.show_way * me.show_far, 0.6)
	_age = 0.0


func fallen() -> void:
	_age = 9.0


func step(delta: float) -> void:
	if _age > GONE:
		return
	var before := _age
	_age += delta
	if before < DOWN and _age >= DOWN:
		for who in enemies():
			if who.at.distance_to(_spot) < WIDE * me.star_more:
				battle._strike(who, 2.0 * me.star_more, who.at - _spot, 8.0, me, false)
	if before < BURST and _age >= BURST:
		for i in 11:
			var way := Vector2.from_angle(i * TAU / 11.0 + 0.2)
			battle._shoot(me, COIN, _spot + way * 0.7, way * 8.5, 0.62).from_star = true


# --- the pictures ---

func ready() -> void:
	_sack = prop("moneysack")
	_heap = _sack.find_child("Heap") as Node3D
	_shade = piece(BattleMeshes.disc(0.0, 0.45, 24), BattleMeshes.film(Color(0.16, 0.28, 0.50, 0.45)))
	_fountain = CPUParticles3D.new()
	_fountain.mesh = BattleMeshes.of("coin")
	_fountain.amount = 26
	_fountain.lifetime = 0.95
	_fountain.emitting = false
	_fountain.direction = Vector3.UP
	_fountain.spread = 28.0
	_fountain.initial_velocity_min = 4.0
	_fountain.initial_velocity_max = 7.0
	_fountain.angle_max = 360.0
	_fountain.gravity = Vector3(0, -12, 0)
	_fountain.scale_amount_min = 0.55
	_fountain.scale_amount_max = 0.9
	_fountain.particle_flag_rotate_y = true
	_fountain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	field.add_child(_fountain)


func show(_delta: float) -> void:
	var age := _age if not battle.over else 9.0
	_sack.visible = age < GONE
	_shade.visible = age < GONE
	_fountain.emitting = age > BURST and age < BURST + 0.75
	if age < GONE:
		var t := minf(1.0, age / DOWN)
		var at := Vector3(_spot.x, 0, _spot.y)
		_shade.position = at + Vector3(0, 0.05, 0)
		_shade.scale = Vector3(1, 1, 1) * lerpf(0.4, 1.35, t)
		var after := maxf(0.0, age - DOWN)
		var squash := 0.38 * exp(-7.0 * after) * cos(after * 26.0) if after > 0.0 else -0.12
		if age > BURST:  # hop, and the coins fly out
			squash -= 0.30 * exp(-6.0 * (age - BURST)) * cos((age - BURST) * 20.0)
		var gone := 1.0 - smoothstep(GONE - 0.3, GONE, age)
		_sack.position = at + Vector3(0, 9.0 * (1.0 - t * t), 0)
		_sack.scale = Vector3(1.0 + squash * 0.6, 1.0 - squash, 1.0 + squash * 0.6) * maxf(0.01, gone) * 1.05
		_sack.rotation = Vector3(0, 0.2, 0.10 * sin(after * 38.0) * float(after > 0.12 and age < BURST))
		_heap.visible = age > BURST
		_fountain.position = at + Vector3(0, 1.7, 0)
	if _shown < DOWN and age >= DOWN and age < GONE:
		effects.puff(Vector3(_spot.x, 0.1, _spot.y), Color("#f4faff"), 0.15, 6.5, 0.7, true, 86.0)
		effects.ring(_spot, WIDE, Color("#ffd84d"), 0.45)
		sound("sack_burst", -4.0, 1.0, 100, _spot)
	if _shown < BURST and age >= BURST and age < GONE:
		effects.puff(Vector3(_spot.x, 1.6, _spot.y), Color("#ffe27a"), 0.08, 6.0, 0.8, true, 70.0)
		effects.ring(_spot, 3.4, Color("#ffc63a"), 0.6)
	_shown = age


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"flip":  # flicks a coin, and another one
			for i in 2:
				m.to(0.05, {"fwd_r": 1.6, "lift_r": 0.95, "twist": 0.35, "nod": -0.08}, PenguinMove.OUT)
				m.to(0.08, {"fwd_r": 1.1, "lift_r": 0.5, "twist": 0.15}, PenguinMove.OUT)
			m.rest(0.22, PenguinMove.BACK)
		"money":  # points to the sky, then rubs his wings
			m.to(0.12, {"lift_r": 2.0, "fwd_r": 0.5, "nod": -0.35, "bend": -0.12, "jaw": 0.8}, PenguinMove.OUT)
			m.wait(0.45)
			m.to(0.10, {"lift": 1.9, "fwd": 0.3, "squash": 0.08, "nod": -0.1, "joy": 1.0}, PenguinMove.BACK)
			for i in 4:
				m.to(0.09, {"y": 0.15, "tilt": 0.10}, PenguinMove.OUT)
				m.to(0.09, {"y": 0.0, "tilt": -0.10}, PenguinMove.IN)
			m.rest(0.25)
		_:
			return null
	return m
