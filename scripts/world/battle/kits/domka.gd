extends BattleKit
## Domka throws her powder puff: it bursts into a pink cloud with hearts, and whoever breathes it staggers about. Her star: a great golden mirror
## sends a wide wave of glitter over the snow; it enchants the enemies and brings hearts to the friends.

const THROW := {"snow": 8.5, "speed": 4.2, "load": 1.25, "pause": 0.36, "range": 8.4, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "powder_puff", "fly": 11.0, "size": 0.29, "damage": 2.1, "splash": 1.2, "slow": 0.7, "dizzy": 0.7}}]}
const STAR := {"need": 9.5, "aim": "fan", "reach": 6.5, "long": 1.4, "blocks": [{"do": "own"}]}
const LOOKS := {"powder_puff": ["powder_puff", 0.22, "tumble", ["#ffffff"]]}
const SPLATS := {"powder_puff": [Color("#ffb4cf"), "poof", -13.0, 1.45]}
const CLIPS: Array[String] = ["pillow_puff", "poof", "mirror_wave"]
const THROW_SOUND: Array = ["pillow_puff", -9.0, 1.5]
const STAR_SOUND: Array = ["mirror_wave", -3.0, 1.0]
const THROW_MOVE := "puff"
const STAR_MOVE := "mirror"
## The wave: seconds before it comes, metres in a second, how far, metres to each side; seconds of staggering, snow for friends.
const BEFORE := 0.35
const FLY := 7.5
const FAR := 9.0
const WIDE := 1.75
const CHARMED := 1.7
const GIFT := 2.4
const CLOUDS := 3
const CLOUD := 0.95

var _age := 99.0
var _from := Vector2.ZERO
var _way := Vector2.RIGHT
var _met := 0
## Where the last powder puffs burst, and how long ago.
var _spots: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var _ages := PackedFloat32Array([99.0, 99.0, 99.0])
var _next := 0
var _clouds: Array[Node3D] = []
var _mirror: Node3D
var _wave: Node3D
var _dust: Array[CPUParticles3D] = []
var _charm: Array[MeshInstance3D] = []
var _time := 0.0


# --- the rules ---

func act(_block: Dictionary, _turn: int) -> void:
	_age = 0.0
	_from = me.at
	_way = me.show_way
	_met = 1 << me.index
	_give(me)


func fallen() -> void:
	_age = 99.0


func burst(shot: BattleShot) -> void:
	_spots[_next] = shot.at
	_ages[_next] = 0.0
	_next = (_next + 1) % CLOUDS


func far() -> float:
	return (_age - BEFORE) * FLY


func rolling() -> bool:
	return _age > BEFORE and far() < FAR


func step(delta: float) -> void:
	for i in CLOUDS:
		_ages[i] += delta
	_age += delta
	if not rolling():
		return
	for who in battle.fighters:
		if _met & (1 << who.index) or not who.playing():
			continue
		var to := who.at - _from
		if absf(to.dot(_way) - far()) > 0.75 or absf(to.dot(_way.orthogonal())) > WIDE * me.star_more + 0.3:
			continue
		_met |= 1 << who.index
		if who.team == me.team:
			_give(who)
		else:
			battle._touch_with(who, {"dizzy": CHARMED, "slow": CHARMED})
			battle._strike(who, 2.6 * me.star_more, _way, 3.0, me, false)


func _give(who: BattleFighter) -> void:
	if who.health < who.most:
		who.health = minf(who.most, who.health + GIFT * me.star_more)
		battle.healed.emit(who)


# --- the pictures ---

func ready() -> void:
	for i in CLOUDS:
		_clouds.append(prop("powder_cloud"))
	_mirror = prop("domka_mirror")
	_wave = prop("mirror_wave")
	for look: String in ["heart", "star"]:
		var drops := KitBits.trail(field, look, 22, 0.75, 0.8, 0.8)
		drops.emission_sphere_radius = 0.9
		_dust.append(drops)
	for i in battle.fighters.size():
		_charm.append(piece(BattleMeshes.of("heart")))


func show(delta: float) -> void:
	_time += delta
	for i in CLOUDS:
		var age := _ages[i]
		_clouds[i].visible = age < CLOUD and not battle.over
		if _clouds[i].visible:
			var size := KitBits.pop(age, CLOUD - age, 7.0) * (1.55 + 0.5 * age)
			_clouds[i].position = Vector3(_spots[i].x, 0.10 + 0.45 * age, _spots[i].y)
			_clouds[i].rotation.y = i * 2.0 + age * 1.3
			_clouds[i].scale = Vector3(size, size * (0.9 + 0.08 * sin(age * 14.0)), size)
	_mirror.visible = on() and _age < 1.5
	if _mirror.visible:  # behind her, half turned to the player, so that one sees the glass
		var place := _from - _way * 0.75
		_mirror.position = Vector3(place.x, 0.02, place.y - 0.25)
		_mirror.rotation = Vector3(0, atan2(_way.x, _way.y) * 0.5, 0.05 * sin(_age * 11.0) * maxf(0.0, 1.0 - _age))
		_mirror.scale = Vector3.ONE * KitBits.pop(_age, 1.5 - _age, 5.0) * 1.05
	_wave.visible = rolling() and on()
	for drops in _dust:
		drops.emitting = _wave.visible
	if _wave.visible:
		var at := _from + _way * far()
		var size := KitBits.pop(_age - BEFORE, (FAR - far()) / FLY, 6.0)
		_wave.position = Vector3(at.x, 0.02 + 0.06 * sin(_time * 17.0), at.y)
		_wave.rotation.y = atan2(_way.x, _way.y)
		_wave.scale = Vector3(size * me.star_more, size * (1.05 + 0.12 * sin(_time * 13.0)), size)
		for drops in _dust:
			drops.position = Vector3(at.x - _way.x * 0.5, 0.75, at.y - _way.y * 0.5)
	for who in battle.fighters:  # hearts round the heads of the charmed ones
		var heart := _charm[who.index]
		heart.visible = _met & (1 << who.index) and who.team != me.team and _age < 4.0 and who.playing() and who.dizzy > 0.0 and who.visible and not battle.over
		if heart.visible:
			var a := _time * 5.0 + who.index
			heart.position = Vector3(who.at.x + 0.5 * cos(a), 1.75 + 0.1 * sin(_time * 7.0), who.at.y + 0.5 * sin(a))
			heart.scale = Vector3.ONE * 0.9


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		effects.ring(me.at, 1.6, Color("#ff9cc2"), 0.5)
		effects.puff(Vector3(me.at.x, 1.2, me.at.y), Color("#ffc4da"), 0.10, 4.5, 0.8, true, 100.0, Vector3.UP, -3.0)


static func move(what: String) -> PenguinMove:
	var m := PenguinMove.new()
	match what:
		"puff":  # with a graceful wing, like blowing a kiss
			m.to(0.05, {"fwd_l": 2.1, "lift_l": 1.0, "nod": -0.12, "bend": -0.10, "twist": 0.25}, PenguinMove.OUT)
			m.to(0.08, {"fwd_l": 1.1, "lift_l": 0.35, "nod": 0.08, "bend": 0.14, "twist": -0.30, "jaw": 0.7, "cock": 0.14}, PenguinMove.OUT)
			m.wait(0.10)
			m.rest(0.26, PenguinMove.BACK)
		"mirror":  # one look at the mirror, then it shines for everybody
			m.to(0.14, {"lift_r": 1.9, "fwd_r": 0.4, "nod": -0.18, "squash": 0.06, "cock": 0.16, "lift_l": 0.4}, PenguinMove.BACK)
			m.wait(0.12)
			m.to(0.14, {"fwd_r": 1.5, "lift_r": 1.0, "lift_l": 1.3, "bend": 0.12, "joy": 1.0, "jaw": 0.9, "y": 0.12}, PenguinMove.OUT)
			m.to(0.12, {"y": 0.0, "squash": -0.06}, PenguinMove.IN)
			for i in 3:
				m.to(0.13, {"tilt": 0.12 if i % 2 == 0 else -0.12, "squash": 0.03, "lift_l": 1.7})
				m.to(0.09, {"squash": -0.03, "lift_l": 1.2})
			m.rest(0.28)
		_:
			return null
	return m
