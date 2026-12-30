class_name SiteWater
extends RefCounted
## Water in the holes of the building site. Every hole is one pool with one level: water that comes in runs to it and the level rises to the brim, earth that comes in
## takes its room, two holes that become one share their water. No graphics here (site_water_view.gd draws it).

signal added(pool: Pool)
signal removed(pool: Pool)

## Only what lies so deep belongs to a hole, and a hole has to be so deep in the middle.
const BRIM := -0.12
const LEAST := -0.38


class Pool:
	extends RefCounted
	var number := 0
	## Its lowest place.
	var at := Vector2.ZERO
	var volume := 0.0
	var room := 0.0
	## Where the water wants to be, and where it is just now.
	var goal := 0.0
	var level := 0.0
	var deep := 0.0
	## All points of the hole (also those that are still dry), and their heights from the lowest on.
	var cells := PackedInt32Array()
	var heights := PackedFloat32Array()
	var area := Rect2i()
	## Goes up with every new shape.
	var shape := 0

	func full() -> bool:
		return volume >= room - 0.02


var pools: Array[Pool] = []
var ground: SiteGround
## Round places that keep no water of ours: the finished swimming pool (x, z, radius).
var closed: Array[Vector3] = []
var _of := PackedInt32Array()
var _next := 0
var _wait := 0.0


func _init(ground_: SiteGround) -> void:
	ground = ground_
	_of.resize(SiteGround.NX * SiteGround.NZ)
	_of.fill(-1)


## The pool whose water is here, or null.
func pool_at(at: Vector2) -> Pool:
	if pools.is_empty():
		return null
	var c := SiteGround.cell(at)
	var x := clampi(int(c.x), 0, SiteGround.NX - 2)
	var z := clampi(int(c.y), 0, SiteGround.NZ - 2)
	var i := z * SiteGround.NX + x
	for k: int in [i, i + 1, i + SiteGround.NX, i + SiteGround.NX + 1]:
		if _of[k] >= 0:
			return _pool(_of[k])
	return null


func _pool(number: int) -> Pool:
	for pool in pools:
		if pool.number == number:
			return pool
	return null


## How deep the water is here, 0 = dry.
func depth(at: Vector2) -> float:
	var pool := pool_at(at)
	return maxf(0.0, pool.level - ground.height(at)) if pool else 0.0


## How high the water stands here, or the ground.
func top(at: Vector2) -> float:
	var pool := pool_at(at)
	var high := ground.height(at)
	return maxf(high, pool.level) if pool else high


## The hole that water from here runs into: a point of it, or -1.
func _down(at: Vector2) -> int:
	var c := SiteGround.cell(at)
	var i := clampi(roundi(c.y), 1, SiteGround.NZ - 2) * SiteGround.NX + clampi(roundi(c.x), 1, SiteGround.NX - 2)
	for k in 60:
		var best := i
		for by: int in [1, -1, SiteGround.NX, -SiteGround.NX, SiteGround.NX + 1, SiteGround.NX - 1, 1 - SiteGround.NX, -1 - SiteGround.NX]:
			var j := i + by
			if j >= 0 and j < ground.high.size() and ground.high[j] < ground.high[best] - 0.0001:
				best = j
		if best == i:
			break
		i = best
	return i if ground.high[i] < LEAST else -1


## Is there a hole here that has room for water?
func thirsty(at: Vector2) -> bool:
	var i := _down(at)
	if i < 0:
		return false
	var pool := _pool(_of[i]) if _of[i] >= 0 else null
	return pool == null or not pool.full()


## Pours so much (m3) on a place. Returns how much of it has stayed.
func pour(at: Vector2, much: float) -> float:
	var i := _down(at)
	if i < 0:
		return 0.0
	var pool := _pool(_of[i]) if _of[i] >= 0 else null
	if pool == null:
		pool = Pool.new()
		pool.number = _next
		_next += 1
		if not _shape(pool, i):
			return 0.0
		pool.level = pool.heights[0]
		pools.append(pool)
		added.emit(pool)
	var before := pool.volume
	pool.volume = minf(pool.room, pool.volume + much)
	_level(pool)
	return pool.volume - before


## Takes so much (m3) away again.
func drain(at: Vector2, much: float) -> void:
	var pool := pool_at(at)
	if pool == null:
		return
	pool.volume -= much
	if pool.volume < 0.05:
		_remove(pool)
	else:
		_level(pool)


## Finds all points of the hole. False = there is none any more.
func _shape(pool: Pool, start: int) -> bool:
	for i in pool.cells:
		if _of[i] == pool.number:
			_of[i] = -1
	var cells := PackedInt32Array([start])
	var heights := PackedFloat32Array()
	var low := start
	var from := Vector2i(start % SiteGround.NX, start / SiteGround.NX)
	var to := from
	_of[start] = pool.number
	var k := 0
	var good := true
	while k < cells.size():
		var i := cells[k]
		k += 1
		heights.append(ground.high[i])
		if ground.high[i] < ground.high[low]:
			low = i
		var x := i % SiteGround.NX
		var z := i / SiteGround.NX
		from = Vector2i(mini(from.x, x), mini(from.y, z))
		to = Vector2i(maxi(to.x, x), maxi(to.y, z))
		for by: int in [1, -1, SiteGround.NX, -SiteGround.NX]:
			var j := i + by
			if j >= 0 and j < ground.high.size() and ground.high[j] < BRIM and _of[j] != pool.number:
				if _of[j] >= 0:  # two holes have become one
					_drink(pool, _of[j])
				_of[j] = pool.number
				cells.append(j)
		for one in closed:
			good = good and SiteGround.place(x, z).distance_to(Vector2(one.x, one.y)) > one.z
	if not good or ground.high[low] > LEAST:
		for i in cells:
			_of[i] = -1
		pool.cells = PackedInt32Array()
		return false
	heights.sort()
	pool.cells = cells
	pool.heights = heights
	pool.area = Rect2i(from, to - from + Vector2i.ONE)
	pool.at = SiteGround.place(low % SiteGround.NX, low / SiteGround.NX)
	pool.room = 0.0
	for one in heights:
		pool.room += (BRIM - one) * SiteGround.STEP * SiteGround.STEP
	pool.volume = minf(pool.volume, pool.room)
	pool.shape += 1
	_level(pool)
	return true


func _drink(pool: Pool, number: int) -> void:
	var other := _pool(number)
	if other and other != pool:
		pool.volume += other.volume
		pool.level = maxf(pool.level, other.level)
		_remove(other)


func _remove(pool: Pool) -> void:
	for i in pool.cells:
		if _of[i] == pool.number:
			_of[i] = -1
	pools.erase(pool)
	removed.emit(pool)


## How high so much water stands in this hole.
func _level(pool: Pool) -> void:
	var left := pool.volume / (SiteGround.STEP * SiteGround.STEP)
	var level := pool.heights[0]
	for i in range(1, pool.heights.size() + 1):
		var next := pool.heights[i] if i < pool.heights.size() else BRIM
		var need := (next - level) * i
		if need >= left:
			level += left / i
			break
		left -= need
		level = next
	pool.goal = minf(level, BRIM)
	pool.deep = pool.goal - pool.heights[0]


func step(delta: float) -> void:
	for pool in pools:
		pool.level = lerpf(pool.level, pool.goal, 1.0 - exp(-5.0 * delta))
	_wait -= delta
	if _wait > 0.0 or not ground.moved.has_area():
		return
	_wait = 0.2
	var moved := ground.moved.grow(2)
	ground.moved = Rect2i()
	for pool: Pool in pools.duplicate():
		if not pool in pools or not moved.intersects(pool.area):
			continue
		var i := _down(pool.at)
		if i >= 0 and _of[i] >= 0 and _of[i] != pool.number:
			var other := _pool(_of[i])
			_drink(other, pool.number)
			other.volume = minf(other.volume, other.room)
			_level(other)
		elif i < 0 or not _shape(pool, i) or pool.volume < 0.02:
			_remove(pool)


## The swimming pool is finished here.
func close(at: Vector2, radius: float) -> void:
	closed.append(Vector3(at.x, at.y, radius))
	for pool: Pool in pools.duplicate():
		for i in pool.cells:
			if SiteGround.place(i % SiteGround.NX, i / SiteGround.NX).distance_to(at) < radius:
				_remove(pool)
				break


# --- the file ---

func to_save() -> Array:
	return pools.map(func(one: Pool) -> Array: return [one.at, one.volume])


func put_back(saved: Variant) -> void:
	if not saved is Array:
		return
	for one: Variant in saved:
		if one is Array and one.size() == 2 and one[0] is Vector2 and one[1] is float and one[1] > 0.0 and (one[0] as Vector2).abs().x < SiteGround.HALF.x and (one[0] as Vector2).abs().y < SiteGround.HALF.y:
			pour(one[0], one[1])
	for pool in pools:
		pool.level = pool.goal
