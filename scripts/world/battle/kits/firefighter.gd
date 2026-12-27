extends BattleKitchen
## Firefighter: a steady stream from the hose. It pushes everybody back and knocks snowballs out of the air. The star: a hydrant pops up and becomes a
## fountain; enemies are washed away, friends get clean and well.

const THROW := {"snow": 8.5, "speed": 4.1, "load": 1.7, "pause": 0.62, "range": 7.6, "aim": "line",
	"throw": [{"do": "shots", "times": 8, "every": 0.065, "shot": {"look": "hose_water", "fly": 13.0, "size": 0.24, "damage": 0.25, "push": 3.6, "smash": true, "from": 0.95}}]}
const STAR := {"need": 10.0, "aim": "spot", "reach": 6.0, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"hose_water": ["waterjet", 0.21, "fly", ["#ffffff"]]}
const POOLS := {"hydrant_water": Color(0.45, 0.80, 1.0, 0.50)}
const SPLATS := {"hose_water": [Color("#9fdcff"), "", 0.0, 1.0]}
const CLIPS: Array[String] = ["hose_spray", "hydrant_burst"]
const THROW_SOUND: Array = ["hose_spray", -11.0, 1.0]
const STAR_SOUND: Array = ["hydrant_burst", -3.0, 1.0]
const THROW_MOVE := "hold"
const STAR_MOVE := "raise"
const LONG := 3.4
const WIDE := 2.5
const WASH := {"radius": 2.5, "seconds": 3.1, "damage": 0.15, "heal": 1.3, "stick": 0.2}

var _spot: Vector2
var _left := 0.0
var _next := 0.0
var _nozzle: Node3D
var _hydrant: Node3D
var _water: Node3D
var _drops: CPUParticles3D
var _mist: CPUParticles3D
var _since := 9.0
var _time := 0.0
var _gush := 9.0


func act(_block: Dictionary, _turn: int) -> void:
	_spot = aimed()
	_left = LONG
	_next = 0.15
	battle._pour(me, _spot, WASH, "hydrant_water")


func fallen() -> void:
	_left = 0.0
	for zone in battle.zones:
		if zone.alive and zone.owner == me and zone.look == "hydrant_water":
			zone.left = minf(zone.left, 0.2)


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_next -= delta
	if _next > 0.0 or _left < 0.3:
		return
	_next = 0.6
	_gush = 0.0
	for who in enemies():
		if who.at.distance_to(_spot) < WIDE * me.star_more:
			var out := who.at - _spot
			battle._strike(who, 0.7 * me.star_more, out if out.length() > 0.15 else me.show_way, 9.0, me, false)


func ready() -> void:
	_nozzle = prop("hosenozzle")
	_hydrant = prop("hydrant")
	_water = _hydrant.find_child("Water", true, false) as Node3D
	_drops = spray(bead(Color("#8fd6ff"), 0.10), 36, 0.8, 1.3, 6.0, 55.0, -10.0, 0.15)
	_mist = spray(bead(Color("#e8f8ff"), 0.07), 18, 0.3, 1.4, 4.0, 50.0, -3.0, 0.05)


func show(delta: float) -> void:
	_time += delta
	_since += delta
	_gush += delta
	_nozzle.visible = _since < 0.72 and going()
	_mist.emitting = _since < 0.5 and going()
	if _nozzle.visible:
		var way := me.facing
		_nozzle.position = spot3(me.at + way * 0.98, 0.72 + 0.015 * sin(_time * 70.0))
		_nozzle.rotation = Vector3(-0.08, atan2(way.x, way.y), 0)
		_nozzle.scale = Vector3.ONE * minf(1.0, minf(_since * 14.0 + 0.3, (0.72 - _since) * 8.0 + 0.05))
		_mist.position = _nozzle.position + spot3(way * 0.1)
		_mist.direction = spot3(way)
	var on_ := _left > 0.0 and going()
	_hydrant.visible = on_
	_drops.emitting = on_ and _left < LONG - 0.3 and _left > 0.4
	if on_:
		var age := LONG - _left
		_hydrant.position = spot3(_spot)
		_hydrant.scale = Vector3.ONE * grown(age, LONG, 0.28, 0.25) * 1.3
		_hydrant.rotation.z = 0.04 * sin(_time * 34.0)
		var up := clampf((age - 0.22) * 5.0, 0.01, 1.0) * clampf((_left - 0.25) * 4.0, 0.01, 1.0)
		var gush := 0.22 * maxf(0.0, 1.0 - _gush * 3.0)
		_water.scale = Vector3(up * (1.05 + gush * 1.6), up * (0.95 + gush + 0.05 * sin(_time * 23.0)), up * (1.05 + gush * 1.6))
		_water.rotation.y = 0.12 * sin(_time * 5.0)
		_drops.position = spot3(_spot, 2.5)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "shots":
		if me.show_done[0] <= 1:
			_since = 0.0
	else:
		_gush = 9.0
		effects.ring(_spot, WIDE, Color("#7fd0ff"), 0.6)
		effects.puff(spot3(_spot, 0.2), Color.WHITE, 0.12, 5.0, 0.6, true, 80.0)


static func move(what: String) -> PenguinMove:
	return gesture(what)
