extends BattleKit
## Gocha throws a ball of violet light: its lightning leaps on to a second enemy. Her star: she opens a portal in the sky over the aimed place,
## and big snowballs fall out of it.

const THROW := {"snow": 8.5, "speed": 4.1, "load": 1.15, "pause": 0.34, "range": 8.6, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "spell_orb", "fly": 11.5, "size": 0.30, "damage": 2.25, "chain": 1}}]}
const STAR := {"need": 8.5, "aim": "spot", "reach": 7.5, "long": 1.75, "blocks": [{"do": "own"}, {"do": "own", "at": 0.50, "times": 10, "every": 0.12, "fall": true}]}
const LOOKS := {"spell_orb": ["spell_orb", 0.20, "face", ["#ffffff"]], "portal_snow": ["bigball", 0.5, "roll", ["#e6e2ff"]]}
const SPLATS := {"spell_orb": [Color("#c07bff"), "orb_zap", -14.0, 1.2]}
const CLIPS: Array[String] = ["orb_zap", "portal", "flame_puff"]
const THROW_SOUND: Array = ["orb_zap", -11.0, 0.9]
const STAR_SOUND: Array = ["portal", -2.0, 0.9]
const THROW_MOVE := "cast"
const STAR_MOVE := "open"
const FALLING := {"look": "portal_snow", "own": true, "fall": true, "fly": 9.0, "size": 0.46, "damage": 1.25, "splash": 1.15, "push": 3.5}
## The portal: metres over the snow, radius of the rain, how far behind the place it hangs (so that one sees who is under it), seconds.
const HIGH := 3.9
const AREA := 1.75
const BEHIND := Vector2(0, -1.15)
const LONG := 2.05
const BOLT := 0.22

var _spot := Vector2.ZERO
var _age := 99.0
## The last leap of the lightning: from here to there, and how long ago.
var _bolt_from := Vector2.ZERO
var _bolt_to := Vector2.ZERO
var _bolt_age := 99.0
var _door: Node3D
var _swirl: Node3D
var _rim: Node3D
var _shade: MeshInstance3D
var _bolts: Array[MeshInstance3D] = []
var _trails: Array[CPUParticles3D] = []
var _dust: CPUParticles3D
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, turn: int) -> void:
	if not block.has("fall"):
		_age = 0.0
		_spot = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.5)
		return
	var out := Vector2.from_angle(turn * 2.4 + battle.random.randf() * 0.7) * AREA * me.star_more * sqrt((turn + 0.3) / 10.0)
	var shot := battle._shoot(me, FALLING, _spot + BEHIND + out * 0.35, Vector2.ZERO, 0.56)
	shot.way = BattleShot.LOB
	shot.to = battle.arena.keep_in(_spot + out, 0.3)


func fly(shot: BattleShot, _delta: float) -> void:
	KitBits.drop(battle, shot, HIGH - 0.6)


func touched(shot: BattleShot, who: BattleFighter) -> void:
	if shot.look != "spell_orb" or shot.chain <= 0:
		return
	var next: BattleFighter = null
	var least := 5.5
	for other in enemies():  # the same one battle._leap() will find
		if other != who and other.visible and other.at.distance_to(who.at) < least:
			least = other.at.distance_to(who.at)
			next = other
	if next:
		_bolt_from = who.at
		_bolt_to = next.at
		_bolt_age = 0.0


func step(delta: float) -> void:
	_age += delta
	_bolt_age += delta


func fallen() -> void:
	_age = 99.0


# --- the pictures ---

func ready() -> void:
	_door = prop("sky_portal")
	_swirl = _door.find_child("Swirl", true, false) as Node3D
	_rim = _door.find_child("Rim", true, false) as Node3D
	_shade = piece(BattleMeshes.disc(0.0, 0.5, 26), BattleMeshes.film(Color(0.42, 0.18, 0.85, 0.42)))
	var look := BattleMeshes.film(Color.WHITE)
	for k in 2:
		_bolts.append(piece(_lightning(k), look))
	for i in 3:
		_trails.append(KitBits.trail(field, "star", 18, 0.32, 0.4))
	for drops in _trails:
		drops.color = Color("#c98bff")
	_dust = KitBits.trail(field, "star", 30, 0.55, 0.8, -4.0)
	_dust.color = Color("#cf9bff")
	_dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_dust.emission_sphere_radius = 1.0


## A crooked band of light from the origin to +Z, one metre long.
static func _lightning(kind: int) -> ArrayMesh:
	var points := PackedVector3Array()
	var wide := PackedFloat32Array()
	for i in 10:
		var side := 0.0 if i == 0 or i == 9 else (0.09 if (i + kind) % 2 == 0 else -0.09) * (1.0 + 0.5 * sin(i * 2.3 + kind))
		points.append(Vector3(side, 0.05 * sin(i * 1.7 + kind), i / 9.0))
		wide.append(0.055 if i > 0 and i < 9 else 0.02)
	return KitBits.ribbon(points, wide, [Color("#ffffff"), Color("#c98bff"), Color("#ffffff")])


func show(delta: float) -> void:
	_time += delta
	KitBits.follow(self, "spell_orb", _trails, 0.2)
	_door.visible = _age < LONG and on()
	_shade.visible = _door.visible
	_dust.emitting = _door.visible and _age < LONG - 0.5
	if _door.visible:
		var size := KitBits.pop(_age, LONG - _age, 4.0) * 1.30 * me.star_more
		_door.position = Vector3(_spot.x + BEHIND.x, HIGH, _spot.y + BEHIND.y)
		_door.rotation = Vector3(0.28 + 0.04 * sin(_time * 5.0), 0, 0.05 * sin(_time * 4.0))  # tilted to the player
		_door.scale = Vector3(size, 1.4, size)
		_swirl.rotation.y = _time * 4.5
		_rim.rotation.y = -_time * 1.6
		_shade.position = Vector3(_spot.x, 0.055, _spot.y)
		_shade.scale = Vector3(size, 1, size) * (AREA / 1.30)
		_dust.position = Vector3(_door.position.x, HIGH - 0.3, _door.position.z)
	for k in 2:
		_bolts[k].visible = _bolt_age < BOLT and int(_time * 24.0) % 2 == k and not battle.over
		if _bolts[k].visible:
			var to := _bolt_to - _bolt_from
			_bolts[k].position = Vector3(_bolt_from.x, 0.75, _bolt_from.y)
			_bolts[k].rotation.y = atan2(to.x, to.y)
			_bolts[k].scale = Vector3(minf(3.0, 1.0 + to.length() * 0.4), 1.0, maxf(0.1, to.length()))


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own":
		return
	if what.has("fall"):
		sound("throw", -15.0, 0.7, 45, _spot)
	else:
		effects.ring(_spot, AREA, Color("#b465ff"), 0.6)
		effects.puff(Vector3(me.at.x, 1.3, me.at.y), Color("#c98bff"), 0.08, 5.0, 0.7, true, 80.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"cast":  # the flame on her wing jumps up and out
			m.to(0.05, {"fwd_l": 0.2, "lift_l": 0.9, "twist": 0.35, "bend": -0.10, "flame": 1.6, "nod": -0.06}, PenguinMove.OUT)
			m.to(0.07, {"fwd_l": 1.5, "lift_l": 0.35, "twist": -0.30, "bend": 0.16, "jaw": 0.5, "flame": 0.0}, PenguinMove.OUT)
			m.wait(0.12)
			m.rest(0.26, PenguinMove.BACK)
		"open":  # she draws a circle, and the sky opens
			m.to(0.10, {"fwd_l": 1.6, "lift_l": 0.4, "squash": -0.10, "flame": 1.4, "nod": 0.05}, PenguinMove.OUT)
			for i in range(1, 7):
				var a := TAU * i / 6.0
				m.to(0.055, {"fwd_l": 1.6 + 0.6 * sin(a), "lift_l": 0.9 - 0.5 * cos(a), "tilt": 0.10 * sin(a)}, PenguinMove.LINEAR)
			m.to(0.16, {"lift": 2.1, "fwd": 0.4, "y": 0.16, "squash": 0.10, "nod": -0.28, "bend": -0.12, "tilt": 0.0, "jaw": 0.8, "joy": 1.0, "flame": 2.2}, PenguinMove.BACK)
			m.to(0.12, {"y": 0.0}, PenguinMove.IN)
			for i in 4:
				m.to(0.09, {"lift": 1.8, "squash": -0.03})
				m.to(0.09, {"lift": 2.1, "squash": 0.05})
			m.rest(0.30)
		_:
			return null
	return m
