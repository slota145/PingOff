extends BattleKit
## Rockhopper, the rock star: his golden feather makes a sound wave that grows wider and wider and goes through every wall. His star is a solo
## on the electric guitar: rings of notes, and everybody near has to dance.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.5, "pause": 0.40, "range": 6.6, "aim": "cone", "throw": [{"do": "own", "what": "wave", "fly": 10.0}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 3.8, "long": 2.05, "blocks": [{"do": "own", "what": "solo", "at": 0.18, "times": 4, "every": 0.46}]}
const LOOKS := {"rock_wave": ["", 1.0, "fly", ["#ffffff"]], "rock_note": ["rocknote", 0.34, "face", ["#ff5fa0", "#3f8cff", "#ffb52e", "#35c7a5"]],
	"rock_notes": ["rocknotes", 0.36, "face", ["#3f8cff", "#ffb52e", "#a86bff", "#ff5fa0"]]}
const SPLATS := {"rock_note": [Color("#ffd23c"), "", 0.0, 1.0], "rock_notes": [Color("#8fc2ff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["feather_twang", "guitar_solo"]
const THROW_SOUND: Array = ["feather_twang", -11.0, 1.1]
const STAR_SOUND: Array = ["guitar_solo", -2.0, 1.0]
const THROW_MOVE := "shake"
const STAR_MOVE := "solo"
const WAVE := {"look": "rock_wave", "own": true, "soft": true, "light": true, "fly": 10.0, "size": 0.3, "damage": 1.5, "push": 3.0, "dizzy": 0.35}
const NOTES: Array[Dictionary] = [{"look": "rock_note", "fly": 8.5, "size": 0.32, "damage": 0.65, "push": 1.5, "dizzy": 1.3, "pierce": true, "over": true},
	{"look": "rock_notes", "fly": 8.5, "size": 0.32, "damage": 0.65, "push": 1.5, "dizzy": 1.3, "pierce": true, "over": true}]
const COLORS: Array[Color] = [Color("#ff5fa0"), Color("#3f8cff"), Color("#ffb52e"), Color("#35c7a5")]
## Half of the angle of a wave.
const WIDE := 0.40

var _feathers: Array[Node3D] = []
var _guitar: Node3D
var _solo := 0.0
var _beat := 9.0
var _time := 0.0


# --- the rules ---

func act(block: Dictionary, turn: int) -> void:
	if block.what == "wave":
		battle._shoot(me, WAVE, me.at, me.show_way * float(WAVE.fly), me.reach / float(WAVE.fly))
		return
	me.facing = Vector2.DOWN  # to the audience
	var far := 4.4 * me.star_more
	for i in 9:
		var what := NOTES[(i + turn) % 2]
		var out := Vector2.from_angle((i + 0.5 * (turn % 2)) * TAU / 9.0)
		battle._shoot(me, what, me.at + out * 0.4, out * float(what.fly), far / float(what.fly))
	for who in enemies():
		if who.at.distance_to(me.at) < far - 0.4:
			battle._touch_with(who, {"dizzy": 1.0})


func fly(shot: BattleShot, delta: float) -> void:
	shot.at += shot.velocity * delta
	if shot.age >= shot.life:
		battle._end(shot)
		return
	var far := shot.at.distance_to(shot.from)
	shot.radius = 0.25 + far * sin(WIDE)
	for who in enemies():
		var to := who.at - shot.from
		if not shot.marks & (1 << who.index) and absf(to.length() - far) < 0.6 and absf(shot.velocity.angle_to(to)) < WIDE + 0.05:
			shot.marks |= 1 << who.index
			battle._touch_with(who, shot.spec)
			battle._strike(who, shot.damage * lerpf(1.1, 0.75, shot.age / shot.life), shot.velocity, shot.push, me, true)


# --- the pictures ---

func ready() -> void:
	for i in 4:
		_feathers.append(prop("goldfeather"))
	_guitar = prop("rockguitar")


func show(delta: float) -> void:
	_time += delta
	_beat += delta
	_solo = maxf(0.0, _solo - delta)
	var number := 0
	for shot in battle.shots:
		if shot.alive and shot.owner == me and shot.look == "rock_wave" and number < _feathers.size():
			var feather := _feathers[number]
			number += 1
			var way := shot.velocity.normalized()
			feather.show()
			feather.position = Vector3(shot.at.x - way.x * 0.35, 0.95 + 0.12 * sin(_time * 12.0), shot.at.y - way.y * 0.35)
			feather.rotation = Vector3(-0.75, 0, -atan2(way.x, -way.y) + 0.30 * sin(_time * 22.0))
			feather.scale = Vector3.ONE * 1.05 * minf(1.0, shot.age * 12.0 + 0.2) * minf(1.0, (shot.life - shot.age) * 8.0 + 0.05)
	for i in range(number, _feathers.size()):
		_feathers[i].hide()
	_guitar.visible = _solo > 0.0 and on()
	if _guitar.visible:
		var kick := maxf(0.0, 1.0 - _beat * 5.0)
		_guitar.position = Vector3(me.at.x + 0.06, 0.95 + actor.penguin.position.y + 0.12 * kick, me.at.y + 0.62)
		_guitar.rotation = Vector3(-0.50, 0.05 * sin(_time * 30.0) * kick, 0.10 + 0.16 * sin(_time * 6.8))
		_guitar.scale = Vector3.ONE * 1.12 * minf(1.0, minf(_solo * 6.0, (2.2 - _solo) * 8.0) + 0.05) * (1.0 + 0.12 * kick)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own" or what.what != "solo":
		return
	_beat = 0.0
	if me.show_done[0] == 1:
		_solo = 2.2
	effects.ring(me.at, 4.6 * me.star_more, COLORS[me.show_done[0] % 4], 0.55)
	effects.puff(Vector3(me.at.x, 1.3, me.at.y), COLORS[(me.show_done[0] + 1) % 4], 0.08, 5.0, 0.6, true, 80.0)
	for who in enemies() + friends():
		if who != me and who.at.distance_to(me.at) < 4.6 * me.star_more:
			actor_of(who).hop(0.42, 0.34)


## The arcs shine by themselves and fade.
static func mesh(_look: String) -> Mesh:
	var out := BattleMeshes._merge(BattleModel.make("soundwave"))
	out.surface_set_material(0, BattleMeshes.film(Color.WHITE))
	return out


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"shake":  # the crest does it: the head flies forward
			m.to(0.05, {"nod": -0.45, "bend": -0.15, "lift": 0.7}, PenguinMove.OUT)
			m.to(0.07, {"nod": 0.60, "bend": 0.30, "lift": 0.9, "fwd": -0.8, "jaw": 1.0, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.07, {"cock": 0.25, "nod": 0.35}, PenguinMove.OUT)
			m.to(0.07, {"cock": -0.25}, PenguinMove.OUT)
			m.rest(0.22, PenguinMove.BACK)
		"solo":  # the left wing at the neck, the right one strums, the head bangs, and he jumps to every chord
			m.to(0.14, {"fwd_l": 1.1, "lift_l": 1.25, "fwd_r": 1.5, "lift_r": 0.4, "bend": -0.12, "joy": 1.0}, PenguinMove.OUT)
			for i in 4:
				m.to(0.10, {"y": 0.34, "nod": -0.45, "lift_r": 0.95, "jaw": 1.0, "tilt": 0.16 if i % 2 else -0.16}, PenguinMove.OUT)
				m.to(0.12, {"y": 0.0, "nod": 0.45, "lift_r": 0.25, "squash": -0.10}, PenguinMove.IN)
				m.to(0.24, {"nod": -0.1, "squash": 0.04, "lift_r": 0.6, "jaw": 0.4}, PenguinMove.SMOOTH)
			m.rest(0.25)
		_:
			return null
	return m
