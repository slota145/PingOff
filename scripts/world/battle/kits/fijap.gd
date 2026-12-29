extends BattleKit
## The washing machine: wet striped socks shoot out of its door, stick to a head for a moment and slow it down. Its star: a huge round door opens
## in the snow, and a whirl of foam, bubbles and socks pulls the others in, turns them round and spits them out: clean!

const THROW := {"snow": 9.0, "speed": 4.2, "load": 1.1, "pause": 0.34, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "sock", "fly": 12.0, "size": 0.35, "damage": 2.3, "push": 1.0, "slow": 1.3}}]}
const STAR := {"need": 8.0, "aim": "around", "reach": 3.0, "long": 2.4, "blocks": [{"do": "own"}]}
const LOOKS := {"sock": ["sock", 0.27, "wheel", ["#ffffff"]]}
const SPLATS := {"sock": [Color("#d9f3ff"), "sock_splat", -9.0, 1.0]}
const CLIPS: Array[String] = ["sock_splat", "foam_whirl", "plop"]
const THROW_SOUND: Array = ["plop", -10.0, 1.3]
const STAR_SOUND: Array = ["foam_whirl", -3.0, 1.0]
const THROW_MOVE := "sock"
const STAR_MOVE := "wash"
## Seconds the whirl turns, and how wide it is.
const LONG := 2.4
const WIDE := 3.1
## Seconds a sock stays on a head.
const STUCK := 1.2
const SOCKS := 4

var _left := 0.0
var _spot := Vector2.ZERO
var _tick := 0.0
## Who wears a sock, and how long.
var _worn := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
var _hatch: Node3D
var _door: Node3D
var _water: Node3D
var _lather: Node3D
var _socks: Array[Node3D] = []
var _hats: Array[Node3D] = []
var _foam: CPUParticles3D
var _bubbles: CPUParticles3D
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_left = LONG
	_spot = me.at
	_tick = 0.35


func fallen() -> void:
	_left = 0.0


func touched(shot: BattleShot, who: BattleFighter) -> void:
	if shot.look == "sock" and who.playing():
		_worn[who.index] = STUCK


func step(delta: float) -> void:
	for i in _worn.size():
		_worn[i] = maxf(0.0, _worn[i] - delta)
	if _left <= 0.0:
		return
	_left -= delta
	_tick -= delta
	me.safe = maxf(me.safe, 0.1)  # nothing gets through the foam
	var strike := _tick <= 0.0
	if strike:
		_tick = 0.5
	var wide := WIDE * me.star_more * smoothstep(0.0, 0.35, LONG - _left)
	for who in enemies():
		var to := _spot - who.at
		if to.length() > wide + 0.2 or who.safe > 0.0:
			continue
		if _left <= 0.0:
			battle._touch_with(who, {"dizzy": 1.2})
			battle._strike(who, 1.5 * me.star_more, -to, 12.0, me, false)
			continue
		# round and round, and inwards until the middle is near
		who.push = to.normalized().rotated(lerpf(1.50, 0.85, smoothstep(0.7, 1.8, to.length()))) * 6.2
		who.slow = maxf(who.slow, 0.2)
		who.dizzy = maxf(who.dizzy, 0.5)
		if strike:
			battle._strike(who, 0.7 * me.star_more, Vector2.ZERO, 0.0, me, false)


# --- the pictures ---

func ready() -> void:
	_hatch = prop("washhatch")
	_door = _hatch.find_child("Door") as Node3D
	_water = _hatch.find_child("Water") as Node3D
	_lather = _hatch.find_child("Foam") as Node3D
	for i in SOCKS:
		_socks.append(prop("sock"))
	for who in battle.fighters:
		_hats.append(prop("sock"))
	_foam = (field as BattleShows)._foam(BattleMeshes.of("snow"), 34, 1.5, 0.8)
	_foam.initial_velocity_max = 3.2
	_foam.gravity = Vector3(0, -4.5, 0)
	_foam.emission_sphere_radius = 1.6
	_bubbles = (field as BattleShows)._foam(BattleMeshes.of("bubble"), 18, 0.55, 1.4)
	_bubbles.emission_sphere_radius = 1.8


func show(delta: float) -> void:
	_time += delta
	for who in battle.fighters:
		var hat := _hats[who.index]
		var other := actors[who.index] if who.index < actors.size() else null
		hat.visible = _worn[who.index] > 0.0 and who.playing() and who.visible and not battle.over and is_instance_valid(other)
		if hat.visible:  # hangs over one eye and drips
			var age := STUCK - _worn[who.index]
			hat.position = other.position + Vector3(0.06, other.penguin.position.y + BattleActor.TALL * 0.95 - 0.12 * age, 0) + Vector3(0, 0, 0.52).rotated(Vector3.UP, other.penguin.rotation.y)
			hat.rotation = Vector3(-0.45, 0.2, -0.30 + 0.25 * sin(_time * 11.0) * exp(-2.0 * age))
			hat.scale = Vector3.ONE * 1.25 * KitBits.pop(age, _worn[who.index], 9.0)
	var on := _left > 0.0 and not battle.over
	_hatch.visible = on
	for one in _socks:
		one.visible = on
	_foam.emitting = on and _left > 0.5
	_bubbles.emitting = _foam.emitting
	if not on:
		return
	var age := LONG - _left
	var size := maxf(0.02, WIDE * me.star_more * KitBits.pop(age, _left, 5.0))
	var at := Vector3(_spot.x, 0.03, _spot.y)
	_hatch.position = at
	_hatch.scale = Vector3(size, minf(size, WIDE) * 0.62, size)
	_door.rotation.z = 2.25 * (smoothstep(0.10, 0.45, age) + 0.12 * sin(minf(1.0, maxf(0.0, age - 0.45) * 2.5) * PI) - smoothstep(0.35, 0.0, _left))
	_water.rotation.y = -_time * 7.0
	_lather.rotation.y = -_time * 7.0 + 0.10 * sin(_time * 9.0)
	_lather.position.y = 0.03 * sin(_time * 8.0)
	_foam.position = at + Vector3(0, 0.25, 0)
	_bubbles.position = at + Vector3(0, 0.5, 0)
	for i in SOCKS:
		var turn := -_time * 4.6 + i * TAU / SOCKS
		var wide := size * (0.52 + 0.16 * sin(_time * 3.0 + i * 1.9))
		_socks[i].position = at + Vector3(cos(turn) * wide, 0.65 + 0.35 * sin(_time * 5.0 + i * 1.7), sin(turn) * wide)
		_socks[i].rotation = Vector3(-0.6, 0.5 * sin(_time * 4.0 + i), -_time * 6.0 + i)
		_socks[i].scale = Vector3.ONE * 1.35 * minf(1.0, size / WIDE)
	for who in enemies():
		var other := actors[who.index] if who.index < actors.size() else null
		if is_instance_valid(other) and who.at.distance_to(_spot) < WIDE * me.star_more and who.safe <= 0.0:
			other.penguin.position.y = 0.16 + 0.10 * sin(_time * 9.0 + who.index)
			other.penguin.rotation.y = -_time * 9.0


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		effects.ring(me.at, WIDE, Color("#d9f3ff"), 0.5)
		effects.puff(Vector3(me.at.x, 0.4, me.at.y), Color.WHITE, 0.12, 6.0, 0.8, true, 85.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"sock":  # the belly spits it out
			m.to(0.05, {"squash": -0.12, "sz": -0.05, "bend": -0.20, "lift": 1.4, "jaw": 0.8, "joy": 1.0}, PenguinMove.OUT)
			m.to(0.09, {"squash": 0.08, "sz": 0.05, "bend": -0.08, "lift": 1.0}, PenguinMove.OUT)
			m.rest(0.24, PenguinMove.BACK)
		"wash":  # spin cycle
			m.to(0.10, {"squash": -0.14, "lift": 0.2}, PenguinMove.OUT)
			m.also(0.0, 2.1, {"spin": TAU * 12.0}, PenguinMove.SMOOTH)
			for i in 26:
				var side := 1.0 if i % 2 == 0 else -1.0
				m.to(0.075, {"roll": 0.11 * side, "y": 0.10 if i % 2 == 0 else 0.02, "twist": 0.10 * side, "squash": 0.04 * side, "cock": -0.12 * side, "lift_l": 1.3 if i % 2 else 0.7,
					"lift_r": 0.7 if i % 2 else 1.3, "jaw": 0.6, "joy": 1.0})
			m.rest(0.25)
		_:
			return null
	return m
