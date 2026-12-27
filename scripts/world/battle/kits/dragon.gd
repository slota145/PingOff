extends BattleKitchen
## Dragon: a small flame that grows on its way, so it is best from far away. Its star: a little dragon flies up and breathes a great warm flame
## once all around.

const THROW := {"snow": 8.5, "speed": 4.2, "load": 1.2, "pause": 0.36, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "dragon_fire", "fly": 10.0, "size": 0.22, "grow": 0.66, "damage": 1.5, "push": 3.0}}]}
const STAR := {"need": 9.0, "aim": "around", "reach": 3.8, "long": 1.9, "blocks": [{"do": "own"}]}
const LOOKS := {"dragon_fire": ["dragonfire", 0.27, "fly", ["#ffffff"]]}
const SPLATS := {"dragon_fire": [Color("#ffb03a"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["flame_puff", "dragon_breath"]
const THROW_SOUND: Array = ["flame_puff", -12.0, 1.1]
const STAR_SOUND: Array = ["dragon_breath", -3.0, 1.0]
const THROW_MOVE := "blow"
const STAR_MOVE := "raise"
const LONG := 1.9
const WAIT := 0.35
const FAR := 4.5

var _left := 0.0
var _turn := 0.0
var _hit := 0
var _dragon: Node3D
var _wings: Array[Node3D] = []
var _breath: Node3D
var _sparks: CPUParticles3D
var _time := 0.0


func act(_block: Dictionary, _turn_: int) -> void:
	_left = LONG
	_turn = me.show_way.angle() - 0.5
	_hit = 0


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	for shot in battle.shots:  # the farther, the bigger, the stronger
		if shot.alive and shot.owner == me and shot.look == "dragon_fire":
			shot.damage = lerpf(1.8, 3.1, minf(1.0, shot.age / shot.life))
	if _left <= 0.0:
		return
	_left -= delta
	if LONG - _left < WAIT or _left < 0.15:
		return
	_turn += delta * (TAU + 0.9) / (LONG - WAIT - 0.15)
	for who in enemies():
		var to := who.at - me.at
		if not _hit & (1 << who.index) and to.length() < FAR * me.star_more and absf(Vector2.from_angle(_turn).angle_to(to)) < 0.38:
			_hit |= 1 << who.index
			battle._touch_with(who, {"hot": 0.7})
			battle._strike(who, 2.8 * me.star_more, to, 6.0, me, false)


func ready() -> void:
	_dragon = prop("littledragon")
	_wings.assign([_dragon.find_child("WingL", true, false), _dragon.find_child("WingR", true, false)])
	_breath = prop("dragonbreath")
	_sparks = spray(bead(Color("#ff9a2a"), 0.10), 34, 0.5, 1.6, 9.0, 16.0, 2.0, 0.2)


func show(delta: float) -> void:
	_time += delta
	var on_ := _left > 0.0 and going()
	_dragon.visible = on_
	var blows := on_ and LONG - _left > WAIT and _left > 0.12
	_breath.visible = blows
	_sparks.emitting = blows
	if not on_:
		return
	var age := LONG - _left
	var size := grown(age, LONG, 0.3, 0.2)
	var way := Vector2.from_angle(_turn)
	var yaw := atan2(way.x, way.y)
	_dragon.position = spot3(me.at, 1.45 * minf(1.0, age * 4.0) + 0.07 * sin(_time * 9.0))
	_dragon.rotation = Vector3(0.15, yaw, 0)
	_dragon.scale = Vector3.ONE * size * 1.05
	var beat := 0.55 * sin(_time * 26.0)
	_wings[0].rotation.y = beat
	_wings[1].rotation.y = -beat
	if blows:
		var mouth := spot3(me.at + way * 0.45, 2.25)
		var long := (FAR - 0.3) * me.star_more * minf(1.0, (age - WAIT) * 6.0) * minf(1.0, _left * 5.0) * (1.0 + 0.04 * sin(_time * 50.0))
		_breath.position = mouth
		_breath.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, 0.36) * Basis(Vector3.BACK, _time * 7.0) * Basis.from_scale(Vector3(2.5, 2.5, long))
		_sparks.position = mouth
		_sparks.direction = Vector3(way.x, -0.35, way.y)


static func move(what: String) -> PenguinMove:
	return gesture(what)
