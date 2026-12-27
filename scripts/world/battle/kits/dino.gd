extends BattleKit
## The dino: a sweep with a big green tail all around him, and the foot of his giant grandfather: STOMP, STOMP, the ice cracks and everybody flies.

const THROW := {"snow": 8.5, "speed": 4.7, "load": 1.5, "pause": 0.42, "range": 2.5, "aim": "around",
	"throw": [{"do": "sweep", "at": 0.05, "radius": 2.45, "angle": 4.0, "damage": 1.6, "push": 9.0}]}
const STAR := {"need": 10.0, "aim": "spot", "reach": 6.5, "long": 1.5, "blocks": [{"do": "own"}, {"do": "boom", "at": 0.6, "radius": 0.1, "damage": 0.0, "push": 0.0}, {"do": "boom", "at": 1.25, "radius": 0.1, "damage": 0.0, "push": 0.0}]}
const POOLS := {"dino_ice": Color(0.55, 0.85, 1.0, 0.25)}
const CLIPS: Array[String] = ["dino_tail", "dino_stomp"]
const THROW_SOUND: Array = ["dino_tail", -9.0, 1.0]
const STAR_SOUND: Array = ["roar", -6.0, 0.8]
const THROW_MOVE := "tail"
const STAR_MOVE := "stomp"
## Seconds after the button when the foot comes down, and how far its stomp reaches.
const STOMPS: Array[float] = [0.6, 1.25]
const WIDE := 2.4
const ICE := {"radius": 1.8, "seconds": 3.5, "slip": 0.4}

var _age := 99.0
var _done := 0
var _seen := 0  # stomps already shown
var _spots := PackedVector2Array([Vector2.ZERO, Vector2.ZERO])
var _turn := 0.0
var _tail: Node3D
var _tail_age := 9.0
var _foot: Node3D
var _shadow: MeshInstance3D
var _prints: Array[Node3D] = []
var _print_age := PackedFloat32Array([99.0, 99.0])


# --- the rules ---

func act(_block: Dictionary, _turn_: int) -> void:
	_age = 0.0
	_done = 0
	_seen = 0
	_spots[0] = battle.arena.keep_in(me.at + me.show_way * me.show_far, 0.8)
	_spots[1] = _spots[0]


func fallen() -> void:
	_age = 99.0


func step(delta: float) -> void:
	_age += delta
	if _done >= 2 or _age > 9.0:
		return
	if _done == 1 and _age - delta < STOMPS[0] + 0.12 and _age >= STOMPS[0] + 0.12:
		_spots[1] = _second()
	if _age >= STOMPS[_done]:
		_stomp(_spots[_done])
		_done += 1


## The second step goes where somebody still stands.
func _second() -> Vector2:
	var best := _spots[0] + me.show_way * 2.4
	var least := 5.0
	for who in enemies():
		var far := who.at.distance_to(_spots[0])
		if who.visible and far < least:
			least = far
			best = who.at + who.velocity * 0.3
	return battle.arena.keep_in(best, 0.8)


func _stomp(at: Vector2) -> void:
	for who in enemies():
		if who.at.distance_to(at) < WIDE * me.star_more:
			battle._touch_with(who, {"slow": 1.2})
			var out := who.at - at if who.at.distance_to(at) > 0.4 else me.show_way.rotated(0.8 * (who.index - 4))
			battle._strike(who, 1.75 * me.star_more, out, 13.0, me, false)
	battle._pour(me, at, ICE, "dino_ice")


# --- the pictures ---

func ready() -> void:
	_tail = prop("dino_tail")
	_foot = prop("dino_foot")
	_shadow = piece(BattleMeshes.disc(0.0, 0.35, 32), BattleMeshes.film(Color(0.12, 0.25, 0.48, 0.6)))
	for i in 2:
		_prints.append(prop("dino_print"))


func show(delta: float) -> void:
	_tail_age += delta
	var on := me.playing() and not battle.over
	_tail.visible = on and _tail_age < 0.46
	if _tail.visible:
		var t := _tail_age / 0.46
		var size := minf(1.0, minf(t * 8.0, (1.0 - t) * 6.0))
		_tail.position = Vector3(me.at.x, 0.05, me.at.y)
		_tail.rotation.y = _turn - 0.8 + smoothstep(0.0, 0.85, t) * (TAU + 0.8)
		_tail.scale = Vector3.ONE * maxf(0.05, size) * 1.12
	while _seen < _done:
		_down(_seen)
		_seen += 1
	_step_down(on)
	for i in 2:
		_print_age[i] += delta
		var left := float(ICE.seconds) - _print_age[i]
		_prints[i].visible = left > 0.0 and not battle.over
		if _prints[i].visible:
			_prints[i].scale = Vector3.ONE * 1.18 * minf(1.0, 0.6 + _print_age[i] * 6.0) * minf(1.0, left * 3.0 + 0.01)


## The foot falls out of the sky, stands for a moment and goes up again.
func _step_down(on: bool) -> void:
	_foot.visible = false
	_shadow.visible = false
	if not on or _age > 9.0:
		return
	for i in 2:
		var t := _age - STOMPS[i]
		if t < -0.45 or t > 0.45 or i == 1 and _done < 1:
			continue
		var at := _spots[i]
		var high := 7.0 * pow(clampf(-t / 0.30, 0.0, 1.0), 1.2) if t < 0.0 else 7.0 * pow(clampf((t - 0.20) / 0.25, 0.0, 1.0), 2.0)
		_shadow.visible = true
		_shadow.position = Vector3(at.x, 0.065, at.y)
		_shadow.scale = Vector3(1.9, 1, 1.9) * clampf(1.0 - high * 0.09, 0.2, 1.0)
		_foot.visible = high < 6.9
		_foot.position = Vector3(at.x, high, at.y - 0.2)
		_foot.rotation.y = 0.25 if i == 0 else -0.25
		var press := 0.14 * sin(clampf(t / 0.16, 0.0, 1.0) * PI)
		_foot.scale = Vector3(1.0 + press, 1.0 - press, 1.0 + press) * 0.95
		return


func _down(i: int) -> void:
	var at := _spots[i]
	_print_age[i] = 0.0
	_prints[i].position = Vector3(at.x, 0.03, at.y)
	_prints[i].rotation.y = 0.25 if i == 0 else -0.25
	var here := Vector3(at.x, 0.25, at.y)
	effects.puff(here, Color("#f2f9ff"), 0.16, 8.5, 0.8, true, 85.0)
	effects.puff(here, Color("#a9defa"), 0.11, 6.5, 0.7, true, 70.0)
	effects.ring(at, WIDE + 0.6, Color("#8fd8ff"), 0.5)
	sound("dino_stomp", -2.0, 1.0 if i == 0 else 0.88, 45, at)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "sweep":
		_tail_age = 0.0
		_turn = atan2(me.show_way.x, me.show_way.y)
		effects.ring(me.at, 2.45, Color("#b6f08e"), 0.4)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"tail":  # once round, the tail flies
			m.to(0.05, {"squash": -0.12, "bend": 0.15, "lift": 0.6}, PenguinMove.OUT)
			m.to(0.34, {"yaw": TAU, "squash": 0.04, "bend": 0.26, "lift": 1.5, "joy": 1.0, "jaw": 0.8}, PenguinMove.SMOOTH)
			m.rest(0.2, PenguinMove.BACK)
		"stomp":  # what he does, the giant foot does
			for i in 2:
				var side := "r" if i == 0 else "l"
				m.to(0.30, {side + "y": 0.42, "tilt": 0.24 if i == 0 else -0.24, "y": 0.18, "lift": 1.7, "nod": -0.2, "jaw": 1.0}, PenguinMove.OUT)
				m.wait(0.18 if i == 0 else 0.10)
				m.to(0.10, {side + "y": 0.0, "tilt": 0.0, "y": 0.0, "squash": -0.22, "lift": 0.5, "nod": 0.2, "joy": 1.0}, PenguinMove.IN)
				m.to(0.15, {"squash": 0.0}, PenguinMove.BACK)
			m.to(0.2, {"lift": 1.8, "nod": -0.2}, PenguinMove.BACK)
			m.wait(0.2)
			m.rest(0.25)
		_:
			return null
	return m
