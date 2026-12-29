extends BattleKit
## The hawaiian: a coconut that flies over the walls and breaks: its two halves roll on. And a party: a ukulele and a circle of flowers that goes
## with him. Friends in it get their hearts back, the others must dance and forget their snowballs.

const THROW := {"snow": 8.5, "speed": 4.2, "load": 2.0, "pause": 0.40, "range": 7.8, "aim": "spot",
	"throw": [{"do": "shots", "shot": {"way": "lob", "look": "hawaii_coconut", "fly": 10.0, "size": 0.34, "damage": 2.0, "splash": 1.15, "push": 4.0}}]}
const HALF := {"look": "hawaii_half", "fly": 7.0, "size": 0.30, "damage": 0.9, "push": 4.0, "bounce": 2, "roll": true}
const STAR := {"need": 9.0, "aim": "around", "reach": 2.8, "long": 1.0, "blocks": [{"do": "own"}]}
const LOOKS := {"hawaii_coconut": ["hawaii_coconut", 0.24, "roll", ["#ffffff"]], "hawaii_half": ["hawaii_half", 0.23, "tumble", ["#ffffff"]]}
const SPLATS := {"hawaii_coconut": [Color("#fffdf2"), "hawaii_coconut", -7.0, 1.0], "hawaii_half": [Color("#fffdf2"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["hawaii_coconut", "hawaii_strum"]
const STAR_SOUND: Array = ["hawaii_strum", -3.0, 1.0]
const STAR_MOVE := "strum"
const LONG := 3.6
const WIDE := 3.2

var _left := 0.0
var _next := 0.0
var _guitar: Node3D
var _wreath: Node3D
var _ground: MeshInstance3D
var _notes: Array[MeshInstance3D] = []
var _actors: Array[BattleActor] = []
var _dance: PenguinMove
var _danced := PackedInt32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG
	_next = 0.0


func fallen() -> void:
	_left = 0.0


func wide() -> float:
	return WIDE * me.star_more * smoothstep(0.0, 0.4, LONG - _left)


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_next -= delta
	var beat := _next <= 0.0
	if beat:
		_next = 0.6
	for who in battle.fighters:
		if not who.playing() or who.at.distance_to(me.at) > wide():
			continue
		if who.team == me.team:
			if who.health < who.most:
				who.health = minf(who.most, who.health + 0.75 * delta)
				if beat:
					battle.healed.emit(who)
		elif who.safe <= 0.0:
			who.slow = maxf(who.slow, 0.3)
			who.pause = maxf(who.pause, 0.15)  # both wings are busy
			if beat:
				battle._strike(who, 0.6 * me.star_more, (who.at - me.at).orthogonal(), 3.0, me, false)


## The halves roll on, to the left and to the right.
func burst(shot: BattleShot) -> void:
	if shot.look != "hawaii_coconut":
		return
	var near := 0
	for who in battle.fighters:
		if who.at.distance_to(shot.at) < shot.splash:
			near |= 1 << who.index
	var from := shot.at
	var ahead := shot.velocity.normalized()
	for side: float in [-0.85, 0.85]:
		var half := battle._shoot(me, HALF, from, ahead.rotated(side) * 7.0, 0.62)
		half.marks = near


# --- the pictures ---

func ready() -> void:
	_guitar = prop("hawaii_ukulele")
	_wreath = prop("hawaii_wreath")
	_ground = piece(BattleMeshes.disc(0.0, 0.25, 36), BattleMeshes.film(Color(1.0, 0.62, 0.78, 0.42)))
	for i in 9:
		_notes.append(piece(BattleMeshes.of("note"), _colored(["#ff4f8d", "#3f8cff", "#ff9d1e"][i % 3])))
	for who in battle.fighters:
		_actors.append(actor_of(who))
	_dance = _hula()


static func _colored(color: String) -> StandardMaterial3D:
	var look := BattleMeshes.paint(true)
	look.albedo_color = Color(color)
	return look


func show(delta: float) -> void:
	_time += delta
	var on := _left > 0.0 and not battle.over
	_guitar.visible = on
	_wreath.visible = on
	_ground.visible = on
	if not on:
		for note in _notes:
			note.hide()
		return
	var size := KitBits.pop(LONG - _left, _left)
	var at := Vector3(me.at.x, 0, me.at.y)
	var swing := sin(_time * 10.5)
	actor.penguin.rotation.y = 0.35 * sin(_time * 5.2)  # he sings to the player
	_guitar.position = at + Vector3(0.30, 0.42 + 0.05 * absf(swing), 0.50)
	_guitar.rotation = Vector3(-0.30, 0.1, 0.85 + 0.10 * swing)
	_guitar.scale = Vector3.ONE * size * 0.92
	var far := maxf(0.05, wide() * minf(1.0, _left * 5.0))
	_wreath.position = at
	_wreath.scale = Vector3(far, far * 0.8, far)
	_wreath.rotation.y += delta * 0.9
	_ground.position = at + Vector3(0, 0.055, 0)
	_ground.scale = Vector3(far, 1, far)
	var used := 0
	for who in battle.fighters:
		var inside := who.playing() and who.at.distance_to(me.at) <= wide() and who.team != me.team and who.safe <= 0.0
		var other := _actors[who.index]
		if inside and is_instance_valid(other) and other.visible:
			if other.penguin.doing != "hula":
				KitBits.play(other.penguin, "hula", _dance)
				other.penguin.eyes = "happy"
		if used < 9 and who.playing() and (inside or who == me):
			for k in 3:
				if used >= 9:
					break
				var t := fmod(_time * 0.8 + k / 3.0 + who.index * 0.21, 1.0)
				var note := _notes[used]
				used += 1
				note.show()
				note.position = Vector3(who.at.x + 0.45 * sin(t * 7.0 + k * 2.1), 1.35 + 1.1 * t, who.at.y)
				note.rotation = Vector3(-0.5, 0, 0.3 * sin(_time * 6.0 + k))
				note.scale = Vector3.ONE * maxf(0.01, sin(t * PI)) * 1.15
	for i in range(used, 9):
		_notes[i].hide()


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		effects.ring(me.at, WIDE, Color("#ff8fc0"), 0.6)
		effects.puff(Vector3(me.at.x, 0.4, me.at.y), Color("#ff9dc4"), 0.10, 6.5, 0.8, true, 80.0)


## Hips to the left, hips to the right.
static func _hula() -> PenguinMove:
	var m := PenguinMove.new()
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.20, {"sx": 0.10 * side, "tilt": -0.22 * side, "lift_l": 1.5 + 0.4 * side, "lift_r": 1.5 - 0.4 * side, "fwd": 0.5, "y": 0.10, "joy": 1.0, "jaw": 0.5}, PenguinMove.OUT)
		m.to(0.10, {"y": 0.0}, PenguinMove.IN)
	return m


static func move(what: String) -> PenguinMove:
	if what != "strum":
		return null
	var m := PenguinMove.new()
	m.to(0.12, {"fwd_l": 1.4, "lift_l": 0.9, "fwd_r": 1.5, "lift_r": 0.3, "joy": 1.0, "jaw": 0.8, "squash": -0.06}, PenguinMove.BACK)
	for i in 11:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.075, {"lift_r": 0.75, "tilt": 0.10 * side, "y": 0.09, "nod": -0.12}, PenguinMove.OUT)
		m.to(0.075, {"lift_r": 0.10, "y": 0.0, "nod": 0.06}, PenguinMove.IN)
		m.to(0.15, {"lift_r": 0.45, "jaw": 0.3 + 0.5 * float(i % 2)})
	m.rest(0.25)
	return m
