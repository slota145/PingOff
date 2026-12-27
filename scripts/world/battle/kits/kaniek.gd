extends BattleKit
## Kaniek: a slingshot with a scarf as its band (held longer = farther and harder), and his long scarf that flies round and round:
## enemies are whirled away, friends get a big warm hug.

const THROW := {"snow": 8.0, "speed": 4.2, "load": 1.15, "pause": 0.30, "range": 8.2, "aim": "line", "draw": {"seconds": 0.65, "far": 1.4, "fly": 1.45, "damage": 1.5, "shake": 0.05},
	"throw": [{"do": "shots", "shot": {"look": "snow", "fly": 13.5, "size": 0.28, "damage": 2.0, "push": 3.0}}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 2.6, "long": 1.5, "blocks": [{"do": "own"}, {"do": "heal", "at": 0.45, "radius": 3.4, "snow": 3.0}, {"do": "shield", "at": 0.45, "radius": 3.4, "seconds": 1.6}]}
const CLIPS: Array[String] = ["bow_draw", "boing", "wing_heart", "glide"]
const THROW_SOUND: Array = ["boing", -11.0, 1.5]
const STAR_SOUND: Array = ["wing_heart", -3.0, 0.8]
const THROW_MOVE := "sling"
const STAR_MOVE := "hug"
## Seconds the scarf flies, and how far.
const LONG := 1.5
const WIDE := 3.2

var _left := 0.0
var _hit := 0
var _sling: Node3D
var _band: Node3D
var _scarf: Node3D
var _heart: MeshInstance3D
var _snap := 9.0
var _pull := 0.0
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG
	_hit = 0


func fallen() -> void:
	_left = 0.0


## How far the scarf reaches now.
func wide() -> float:
	return WIDE * me.star_more * smoothstep(0.0, 0.5, LONG - _left)


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	for who in enemies():
		if not _hit & (1 << who.index) and who.at.distance_to(me.at) < wide() + 0.3:
			_hit |= 1 << who.index
			var out := who.at - me.at
			battle._touch_with(who, {"dizzy": 1.6})
			battle._strike(who, 2.5 * me.star_more, out.rotated(0.7), 10.0, me, false)


# --- the pictures ---

func ready() -> void:
	_sling = prop("slingshot")
	_band = _sling.find_child("Band") as Node3D
	_scarf = prop("scarfring")
	_heart = piece(BattleMeshes.of("heart"))


func show(delta: float) -> void:
	_time += delta
	_snap += delta
	if me.drawing:
		_snap = 0.0
		_pull = me.draw
	_sling.visible = on() and (me.drawing or _snap < 0.28)
	if _sling.visible:
		var to := me.facing
		var kick := 0.0 if me.drawing else sin(minf(1.0, _snap / 0.28) * PI)
		_sling.position = Vector3(me.at.x + to.x * 0.62, 0.72, me.at.y + to.y * 0.62)
		_sling.rotation = Vector3(-0.15 + 0.5 * kick, atan2(to.x, to.y), 0.02 * sin(_time * 50.0) * _pull)
		_band.scale.z = lerpf(0.12, 0.55, me.draw) if me.drawing else -0.2 * kick
	_scarf.visible = _left > 0.0 and on()
	_heart.visible = _scarf.visible
	if _scarf.visible:
		var at := Vector3(me.at.x, 0, me.at.y)
		var size := maxf(0.05, wide()) * minf(1.0, _left * 5.0)
		_scarf.position = at + Vector3(0, 0.15, 0)
		_scarf.scale = Vector3(size, 1.5, size)
		_scarf.rotation.y -= delta * 9.0
		var beat := 1.0 + 0.16 * absf(sin(_time * 9.0))
		_heart.position = at + Vector3(0, 2.25 + 0.1 * sin(_time * 5.0), 0)
		_heart.scale = Vector3.ONE * 2.6 * beat * minf(1.0, minf(_left * 5.0, (LONG - _left) * 5.0) + 0.02)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		sound("glide", -6.0, 0.8)
		effects.ring(me.at, WIDE, Color("#ff6a6f"), 0.6)
		effects.puff(Vector3(me.at.x, 0.4, me.at.y), Color("#ff8f9c"), 0.09, 6.0, 0.7, true, 85.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"draw":  # one wing holds the fork, the other pulls
			m.to(0.09, {"fwd_l": 1.55, "lift_l": 0.35, "fwd_r": 1.3, "lift_r": 0.5}, PenguinMove.OUT)
			m.to(0.55, {"fwd_r": 0.5, "lift_r": 0.9, "bend": -0.16, "squash": 0.05, "twist": 0.2}, PenguinMove.OUT)
			m.wait(30.0)
		"sling":
			m.to(0.05, {"fwd_l": 1.7, "lift_l": 0.35, "fwd_r": 0.3, "lift_r": 1.5, "bend": 0.12, "jaw": 0.8, "joy": 1.0}, PenguinMove.OUT)
			m.wait(0.14)
			m.rest(0.24, PenguinMove.BACK)
		"hug":  # arms wide open, turning with the scarf
			m.to(0.12, {"squash": -0.16, "lift": 0.3, "fwd": 1.2}, PenguinMove.OUT)
			m.to(0.90, {"yaw": -TAU * 2.0, "lift": 1.7, "fwd": 0.0, "squash": 0.08, "nod": -0.2, "joy": 1.0, "jaw": 0.8}, PenguinMove.SMOOTH)
			m.to(0.12, {"fwd": 1.5, "lift": 0.8, "nod": 0.1}, PenguinMove.BACK)
			m.wait(0.2)
			m.rest(0.25)
		_:
			return null
	return m
