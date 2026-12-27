extends BattleKitchen
## Lava: a drop of lava rolls over the snow, leaves a warm track and ends as a bubbling puddle nobody likes to walk through. Its star: a small
## volcano grows out of the snow where it is aimed and spits.

const THROW := {"snow": 9.0, "speed": 4.0, "load": 1.7, "pause": 0.42, "range": 7.6, "aim": "line",
	"throw": [{"do": "shots", "shot": {"look": "lava_drop", "fly": 9.0, "size": 0.33, "damage": 1.3, "roll": true, "push": 2.0, "trail": {"every": 0.1, "radius": 0.48, "seconds": 1.3, "damage": 0.35, "stick": 0.3, "look": "lava_track"},
		"leave": {"radius": 1.15, "seconds": 2.4, "damage": 0.5, "stick": 0.4, "look": "lava_pool"}}}]}
const STAR := {"need": 9.0, "aim": "spot", "reach": 6.5, "long": 0.6, "blocks": [{"do": "own"}]}
const LOOKS := {"lava_drop": ["lavablob", 0.25, "fly", ["#ffffff"]]}
const POOLS := {"lava_track": Color(1.0, 0.38, 0.06, 0.4), "lava_pool": Color(1.0, 0.38, 0.06, 0.4)}
const SPLATS := {"lava_drop": [Color("#ffb03a"), "lava_hiss", -14.0, 1.0]}
const CLIPS: Array[String] = ["lava_hiss", "volcano"]
const THROW_SOUND: Array = ["throw", -13.0, 0.7]
const STAR_SOUND: Array = ["volcano", -3.0, 1.0]
const THROW_MOVE := "stomp"
const STAR_MOVE := "raise"
const BOMB := {"look": "lava_drop", "fly": 6.5, "size": 0.30, "damage": 0.95, "splash": 1.05, "push": 3.0, "leave": {"radius": 0.7, "seconds": 1.4, "damage": 0.4, "look": "lava_track"}}
const LONG := 3.0
const RISE := 0.35
const POOL := 14

var _spot: Vector2
var _left := 0.0
var _next := 0.0
var _count := 0
var _pools: Array[Node3D] = []
var _hill: Node3D
var _sparks: CPUParticles3D
var _time := 0.0
var _smoke := 0.0


func act(_block: Dictionary, _turn: int) -> void:
	_spot = aimed()
	_left = LONG
	_next = RISE
	_count = 0


func fallen() -> void:
	_left = 0.0


func step(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	_next -= delta
	if _next > 0.0 or _left < 0.45:
		return
	_next = 0.17
	_count += 1
	if _count == 1:  # it lifts whoever stands there
		for who in enemies():
			if who.at.distance_to(_spot) < 1.7 * me.star_more:
				battle._strike(who, 1.5 * me.star_more, who.at - _spot, 9.0, me, false)
		return
	var to := _spot + Vector2.from_angle(_count * 2.4) * battle.random.randf_range(1.6, 3.4)
	var who := near(_spot, 5.0)
	if who and _count % 2 == 0:
		to = who.at + who.velocity * 0.4 + Vector2.from_angle(battle.random.randf() * TAU) * 0.5
	lob(_spot, battle.arena.keep_in(to, 0.3), BOMB, true)


func ready() -> void:
	for i in POOL:
		_pools.append(prop("lavapool"))
	_hill = prop("volcano")
	_sparks = spray(bead(Color("#ffc23a"), 0.09), 30, 0.7, 1.2, 6.0, 28.0, -11.0, 0.15)


func show(delta: float) -> void:
	_time += delta
	_smoke -= delta
	var used := 0
	for zone in battle.zones:
		if zone.alive and zone.owner == me and zone.look in POOLS and used < POOL:
			var pool := _pools[used]
			used += 1
			pool.show()
			pool.position = spot3(zone.at, 0.02)
			var size := zone.radius * grown(zone.long - zone.left, zone.long, 0.25, 0.4)
			pool.scale = Vector3(size, size * (1.0 + 0.25 * sin(_time * 9.0 + used)), size)
			pool.rotation.y = zone.at.x * 3.0
			if _smoke <= 0.0:  # it steams
				_smoke = 0.3
				effects.puff(spot3(zone.at + Vector2.from_angle(_time * 5.0) * 0.5 * zone.radius, 0.2), Color(1, 0.93, 0.86), 0.05, 1.6, 0.6, false, 25.0, Vector3.UP, 1.0)
	for i in range(used, POOL):
		_pools[i].hide()
	var on_ := _left > 0.0 and going()
	_hill.visible = on_
	var age := LONG - _left
	_sparks.emitting = on_ and age > RISE and _left > 0.5
	if on_:
		var spit := maxf(0.0, _next / 0.17) if age > RISE else 0.0
		_hill.position = spot3(_spot, 0.0)
		var size := grown(age, LONG, 0.4, 0.35)
		_hill.scale = Vector3(lerpf(0.5, 1.0, size) * (1.0 - 0.03 * spit), size * (1.0 + 0.07 * spit), lerpf(0.5, 1.0, size) * (1.0 - 0.03 * spit)) * 1.05
		_hill.rotation.z = 0.02 * sin(_time * 40.0)
		_sparks.position = spot3(_spot, 1.75)


func block(what: Dictionary, _at: Vector2) -> void:
	if what.do == "own":
		effects.ring(_spot, 1.8, Color("#ff8a3a"), 0.5)
		effects.puff(spot3(_spot, 0.2), Color.WHITE, 0.14, 6.0, 0.7, true, 80.0)


static func move(what: String) -> PenguinMove:
	return gesture(what)
