extends BattleKitchen
## Bottle: squirts three times over the walls. Where the water falls the snow becomes ice: enemies slide on it, friends run. The star: a
## geyser with soap bubbles lifts everybody high into the air, two times.

const THROW := {"snow": 8.5, "speed": 4.2, "load": 1.6, "pause": 0.42, "range": 7.6, "aim": "spot", "throw": [{"do": "own", "fly": 9.5, "times": 3, "every": 0.08}]}
const STAR := {"need": 9.0, "aim": "spot", "reach": 6.8, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"bottle_squirt": ["waterdrop", 0.20, "fly", ["#ffffff"]]}
const POOLS := {"bottle_ice": Color(0.50, 0.86, 1.0, 0.75)}
const SPLATS := {"bottle_squirt": [Color("#9fe4ff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["squirt", "geyser"]
const THROW_SOUND: Array = ["squirt", -11.0, 1.0]
const STAR_SOUND: Array = ["geyser", -3.0, 1.0]
const THROW_MOVE := "hold"
const STAR_MOVE := "raise"
const SQUIRT := {"look": "bottle_squirt", "fly": 9.5, "size": 0.27, "damage": 0.84, "splash": 1.05, "push": 1.5, "leave": {"radius": 1.0, "seconds": 3.6, "slip": 0.5, "fast": 0.4, "look": "bottle_ice"}}
const LONG := 2.9
const WIDE := 2.0
## When it shoots up, in seconds.
const UP: Array[float] = [0.45, 1.65]

var _spot: Vector2
var _left := 0.0
var _done := 0
var _bottle: Node3D
var _geyser: Node3D
var _water: Node3D
var _bubbles: CPUParticles3D
var _drops: CPUParticles3D
var _shine: Array[MeshInstance3D] = []
var _since := 9.0
var _time := 0.0


func act(_block: Dictionary, turn: int) -> void:
	if me.show_star:
		_spot = aimed()
		_left = LONG
		_done = 0
	else:
		lob(me.at + me.show_way * 0.8, battle.arena.keep_in(me.at + me.show_way * maxf(1.4, me.show_far + 0.85 * (turn - 1)), 0.3), SQUIRT)


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	if _done >= UP.size() or LONG - _left < UP[_done]:
		return
	_done += 1
	for who in enemies():
		var out := who.at - _spot
		if who.safe > 0.0 or who.flying() or out.length() > WIDE * me.star_more:
			continue
		battle._strike(who, 1.6 * me.star_more, out, 0.0, me, false)
		if who.playing() and who.dash <= 0.0 and who.leap <= 0.0:  # up, up, and down again a little beside
			who.leap_from = who.at
			who.leap_to = battle.arena.keep(who.at + (out.normalized() if out.length() > 0.1 else Vector2.DOWN) * 0.9, BattleFighter.RADIUS)
			who.leap_long = 0.95
			who.leap = who.leap_long
			who.dizzy = maxf(who.dizzy, 1.5)


func ready() -> void:
	_bottle = prop("sportbottle")
	_geyser = prop("geyser")
	_water = _geyser.find_child("Water", true, false) as Node3D
	_bubbles = spray(BattleMeshes.of("bubble"), 34, 1.5, 0.75, 3.0, 60.0, 0.6, 0.6)
	_bubbles.damping_min = 1.0
	_bubbles.damping_max = 2.0
	_drops = spray(bead(Color("#9fdcff"), 0.10), 30, 0.8, 1.4, 6.5, 50.0, -10.0, 0.2)
	var star := BattleMeshes.star_shape(0.16, 0.02)
	for i in 6:  # the ice glitters
		_shine.append(piece(star, BattleMeshes.film(Color.WHITE)))


func show(delta: float) -> void:
	_time += delta
	_since += delta
	_bottle.visible = _since < 0.6 and going()
	if _bottle.visible:
		var way := me.facing
		var squeeze := 1.0 - 0.22 * absf(sin(minf(_since, 0.25) / 0.083 * PI))
		_bottle.position = spot3(me.at + way * 1.02, 1.15)
		_bottle.basis = Basis(Vector3.UP, atan2(way.x, way.y)) * Basis(Vector3.RIGHT, -0.45) * Basis.from_scale(Vector3(squeeze, squeeze, 1.0) * 1.15 * minf(1.0, minf(_since * 14.0 + 0.3, (0.6 - _since) * 8.0 + 0.05)))
	var used := 0
	for zone in battle.zones:
		if zone.alive and zone.owner == me and zone.look == "bottle_ice" and used < _shine.size():
			var t := fposmod(_time * 0.9 + used * 0.37, 1.0)
			_shine[used].show()
			_shine[used].position = spot3(zone.at + Vector2.from_angle(floorf(_time * 0.9 + used * 0.37) * 2.4 + used) * 0.55 * zone.radius, 0.12)
			_shine[used].basis = Basis(Vector3.RIGHT, -0.9) * Basis(Vector3.BACK, t) * Basis.from_scale(Vector3.ONE * (0.05 + 1.1 * sin(t * PI)))
			used += 1
	for i in range(used, _shine.size()):
		_shine[i].hide()
	var on_ := _left > 0.0 and going()
	_geyser.visible = on_
	_bubbles.emitting = on_ and _left > 0.6 and LONG - _left > UP[0]
	var age := LONG - _left
	var up := 0.05
	for from in UP:
		if age > from and age < from + 1.05:
			up = maxf(0.05, pop((age - from) / 0.2) * clampf((from + 1.05 - age) * 3.5, 0.0, 1.0))
	_drops.emitting = on_ and up > 0.5
	if on_:
		_geyser.position = spot3(_spot)
		_geyser.scale = Vector3.ONE * grown(age, LONG, 0.2, 0.3) * 1.15
		_geyser.rotation.z = 0.03 * sin(_time * 45.0) if up < 0.1 else 0.0
		_water.scale = Vector3(0.6 + 0.4 * minf(up, 1.0), up * (1.0 + 0.04 * sin(_time * 30.0)), 0.6 + 0.4 * minf(up, 1.0))
		_water.rotation.y = _time * 3.0
		_bubbles.position = spot3(_spot, 0.5 + 1.8 * minf(1.0, up))
		_drops.position = spot3(_spot, 2.3)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do != "own":
		return
	if not me.show_star:
		if me.show_done[0] <= 1:
			_since = 0.0
	else:
		effects.ring(_spot, WIDE, Color("#8fd6ff"), 0.5)
		effects.puff(spot3(_spot, 0.1), Color("#dff5ff"), 0.08, 3.0, 0.5, true, 80.0)


static func move(what: String) -> PenguinMove:
	return gesture(what)
