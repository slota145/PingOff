class_name SiteTowns
extends RefCounted
## Whole towns that wait to be flattened: which houses stand where, the streets, the trees and lamps. The next town is always a bit bigger, up to MOST houses. No graphics here.

const COLUMNS: Array[float] = [-24.0, -8.0, 8.0, 24.0]
const ROWS: Array[float] = [-19.5, -6.5, 6.5, 19.5]
const FEWEST := 6
const MOST := 12
## The machine starts on the crossing in the middle.
const START := Vector2(0, 0)


static func many(number: int) -> int:
	return mini(FEWEST + number, MOST)


static func _luck(number: int) -> RandomNumberGenerator:
	var luck := RandomNumberGenerator.new()
	luck.seed = 4100 + number * 31
	return luck


static func _mix(some: Array, luck: RandomNumberGenerator) -> Array:
	for i in range(some.size() - 1, 0, -1):
		var k := luck.randi_range(0, i)
		var one: Variant = some[i]
		some[i] = some[k]
		some[k] = one
	return some


## [[house, where], ...]: no house twice, and the ones in the middle first, so that a small town is not scattered.
static func houses(number: int) -> Array:
	var luck := _luck(number)
	var ids := _mix(SitePlans.TOWN.duplicate(), luck)
	var spots: Array = []
	for x in COLUMNS:
		for z in ROWS:
			spots.append(Vector2(x, z))
	_mix(spots, luck)
	spots.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.length() + _off(a) < b.length() + _off(b))
	var out: Array = []
	for i in many(number):
		out.append([ids[i], spots[i]])
	return out


## Every town another shape: some places count as further away than they are.
static func _off(at: Vector2) -> float:
	return 7.0 * absf(sin(at.x * 1.7 + at.y * 2.9))


## [[thing, where, turn], ...] along the streets.
static func things(number: int) -> Array:
	var luck := _luck(number)
	var out: Array = []
	for one: Array in houses(number):
		var at: Vector2 = one[1]
		var kinds: Array = _mix(["tree", "bench", "flowers", "snowman", "pine", "flag", "letters"], luck)
		out.append([kinds[0], at + Vector2(-5.6, 4.6), 0.0])
		out.append([kinds[1], at + Vector2(5.6, 4.6), 0.0])
		if luck.randf() < 0.6:
			out.append(["lamp", at + Vector2(5.4, -4.6), 0.0])
	return out


static func streets(ground: SiteGround) -> void:
	for x: float in [-16.0, 0.0, 16.0]:
		for i in 53:
			ground.paint(Vector2(x, i - 26.0), 2.6, SiteGround.Look.ROAD)
	for z: float in [-13.0, 0.0, 13.0]:
		for i in 65:
			ground.paint(Vector2(i - 32.0, z), 2.3, SiteGround.Look.ROAD)
