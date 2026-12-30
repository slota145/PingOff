class_name SiteGround
extends RefCounted
## The ground of the building site: a net of heights that can be dug, heaped up, levelled, rolled and filled. No graphics here (site_ground_view.gd draws it).
## Places are Vector2(x, z). Loose earth slides down by itself where it is too steep.

const STEP := 0.5
const NX := 129
const NZ := 105
const HALF := Vector2(32, 26)
const DEEP := -3.2
const HIGH := 3.4
## A steeper step between two neighbours slides (metres on STEP).
const STEEP := 0.52
## What the ground looks like, four numbers 0..255 for every point.
enum Look {EARTH, SAND, ROAD, STONE}

var high := PackedFloat32Array()
var look := PackedByteArray()
## Points nobody may dig: under houses.
var firm := PackedByteArray()
## Something has changed since the last picture.
var changed := true
## All that has moved since the water last looked (SiteWater).
var moved := Rect2i()
## Parts that may still slide.
var _loose: Array[Rect2i] = []


func _init() -> void:
	high.resize(NX * NZ)
	look.resize(NX * NZ * 4)
	firm.resize(NX * NZ)


static func cell(at: Vector2) -> Vector2:
	return (at + HALF) / STEP


static func place(x: int, z: int) -> Vector2:
	return Vector2(x, z) * STEP - HALF


func height(at: Vector2) -> float:
	var c := cell(at)
	var x := clampi(int(c.x), 0, NX - 2)
	var z := clampi(int(c.y), 0, NZ - 2)
	var u := clampf(c.x - x, 0.0, 1.0)
	var v := clampf(c.y - z, 0.0, 1.0)
	var i := z * NX + x
	return lerpf(lerpf(high[i], high[i + 1], u), lerpf(high[i + NX], high[i + NX + 1], u), v)


## Is there no snow on it?
func bare(at: Vector2) -> bool:
	var c := cell(at)
	var i := (clampi(roundi(c.y), 0, NZ - 1) * NX + clampi(roundi(c.x), 0, NX - 1)) * 4
	return look[i] + look[i + 1] + look[i + 2] + look[i + 3] > 120


func box(at: Vector2, radius: float) -> Rect2i:
	var a := cell(at - Vector2.ONE * radius)
	var b := cell(at + Vector2.ONE * radius)
	var from := Vector2i(clampi(floori(a.x), 1, NX - 2), clampi(floori(a.y), 1, NZ - 2))
	return Rect2i(from, Vector2i(clampi(ceili(b.x), 1, NX - 2), clampi(ceili(b.y), 1, NZ - 2)) - from + Vector2i.ONE)


func _shift(i: int, by: float) -> float:
	var before := high[i]
	high[i] = clampf(before + by, DEEP, HIGH)
	return high[i] - before


func _tint(i: int, what: Look, much: float) -> void:
	for k in 4:
		var goal := 255.0 if k == what else 0.0
		look[i * 4 + k] = int(lerpf(look[i * 4 + k], goal, much))


func _move(area: Rect2i) -> void:
	changed = true
	moved = moved.merge(area) if moved.has_area() else area


func _touch(area: Rect2i) -> void:
	_move(area)
	_loose.append(area.grow(2).intersection(Rect2i(1, 1, NX - 2, NZ - 2)))


## A bowl is taken out. Returns how much (cubic metres).
func dig(at: Vector2, radius: float, deep: float) -> float:
	var area := box(at, radius)
	var out := 0.0
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var i := z * NX + x
			var t := place(x, z).distance_to(at) / radius
			if t >= 1.0 or firm[i]:
				continue
			out -= _shift(i, -deep * (1.0 - t * t))
			_tint(i, Look.EARTH, minf(1.0, 1.6 * (1.0 - t * t)))
	if out > 0.0:
		_touch(area)
	return out * STEP * STEP


## Pours so much on one place; what is on firm ground is lost.
func heap(at: Vector2, much: float, what := Look.EARTH, radius := 1.5) -> void:
	var area := box(at, radius)
	var whole := 0.0
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			whole += maxf(0.0, 1.0 - place(x, z).distance_to(at) / radius)
	if whole <= 0.0:
		return
	var by := much / (whole * STEP * STEP)
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var i := z * NX + x
			var t := 1.0 - place(x, z).distance_to(at) / radius
			if t > 0.0 and not firm[i]:
				_shift(i, by * t)
				_tint(i, what, minf(1.0, t * 3.0))
	_touch(area)


## The strip below a blade: hills are cut down to the level and fill what lies below it. carried = earth in front of the blade; returns what is left there.
func push(at: Vector2, way: Vector2, wide: float, carried: float, level := 0.0) -> float:
	var side := way.orthogonal()
	var area := box(at, wide * 0.5 + 0.5)
	var touched := false
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var off := place(x, z) - at
			var i := z * NX + x
			if absf(off.dot(side)) > wide * 0.5 or absf(off.dot(way)) > 0.7 or firm[i]:
				continue
			var too := high[i] - level
			if too > 0.01:
				high[i] = level
				carried += too * STEP * STEP
				touched = true
			elif too < -0.01 and carried > 0.0:
				var by := minf(-too, carried / (STEP * STEP))
				high[i] += by
				carried -= by * STEP * STEP
				touched = true
			if look[i * 4 + Look.EARTH] < 250 and look[i * 4 + Look.STONE] < 120 and look[i * 4 + Look.ROAD] < 120:
				_tint(i, Look.EARTH, 0.5)
				touched = true
	if touched:
		_touch(area)
	return carried


## Under the drum of the roller: bumps go flat; road = leaves a smooth black road.
func roll(at: Vector2, way: Vector2, wide: float, road: bool) -> bool:
	var side := way.orthogonal()
	var area := box(at, wide * 0.5 + 0.4)
	var mean := 0.0
	var many := 0
	var under := PackedInt32Array()
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var off := place(x, z) - at
			if absf(off.dot(side)) <= wide * 0.5 and absf(off.dot(way)) <= 0.6:
				under.append(z * NX + x)
				mean += high[z * NX + x]
				many += 1
	if many == 0:
		return false
	mean = lerpf(mean / many, 0.0, 0.25) if absf(mean / many) < 0.5 else mean / many
	var touched := false
	for i in under:
		if firm[i]:
			continue
		if absf(high[i] - mean) > 0.01:
			high[i] = lerpf(high[i], mean, 0.35)
			touched = true
		if road and look[i * 4 + Look.ROAD] < 240:
			_tint(i, Look.ROAD, 0.4)
			touched = true
	if touched:
		_move(area)
	return touched


## Wet concrete: runs to the lowest place and stops when it is level with the ground. Returns how much of it was needed.
func pour(at: Vector2, much: float) -> float:
	var used := 0.0
	var area := box(at, 2.6)
	for turn in 3:
		var low := 0.0
		for z in range(area.position.y, area.end.y):
			for x in range(area.position.x, area.end.x):
				if place(x, z).distance_to(at) < 2.6 and not firm[z * NX + x]:
					low = minf(low, high[z * NX + x])
		var level := minf(0.0, low + 0.12)
		for z in range(area.position.y, area.end.y):
			for x in range(area.position.x, area.end.x):
				var i := z * NX + x
				if firm[i] or place(x, z).distance_to(at) > 2.6 or used >= much:
					continue
				if high[i] < level - 0.001:
					used += (level - high[i]) * STEP * STEP
					high[i] = level
					_tint(i, Look.STONE, 0.7)
				elif high[i] < 0.12 and place(x, z).distance_to(at) < 1.5:
					_tint(i, Look.STONE, 0.12)
	_move(area)
	return used


## Loose earth slides down. Called every frame, works only where something has changed.
func settle() -> void:
	if _loose.is_empty():
		return
	var todo := _loose
	_loose = []
	while todo.size() > 1:  # what overlaps is done once
		var last: Rect2i = todo.pop_back()
		var met := false
		for k in todo.size():
			if todo[k].intersects(last):
				todo[k] = todo[k].merge(last)
				met = true
				break
		if not met:
			_slide(last)
	_slide(todo[0])


func _slide(area: Rect2i) -> void:
	var slid := false
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var i := z * NX + x
			if firm[i]:
				continue
			for by: int in [1, NX, -1, -NX]:
				var j := i + by
				var too := high[i] - high[j] - STEEP
				if too > 0.02 and not firm[j]:
					high[i] -= too * 0.3
					high[j] += too * 0.3
					var from := i * 4
					var to := j * 4
					for k in 4:
						look[to + k] = maxi(look[to + k], look[from + k]) if k == Look.EARTH else (look[to + k] * 3 + look[from + k]) / 4
					if high[i] < -0.15:
						look[from] = 255
					slid = true
	if slid:
		_move(area)
		_loose.append(area.grow(1).intersection(Rect2i(1, 1, NX - 2, NZ - 2)))


## Nothing can be dug here any more; flat = holes and heaps are gone, too.
func make_firm(area: Rect2, on := true, flat := true) -> void:
	var a := cell(area.position)
	var b := cell(area.end)
	for z in range(maxi(0, floori(a.y)), mini(NZ, ceili(b.y) + 1)):
		for x in range(maxi(0, floori(a.x)), mini(NX, ceili(b.x) + 1)):
			firm[z * NX + x] = int(on)
			if on and flat:
				high[z * NX + x] = 0.0
	_touch(Rect2i(Vector2i(maxi(1, floori(a.x)), maxi(1, floori(a.y))), Vector2i(ceili(b.x - a.x), ceili(b.y - a.y))))


## A pool as it should be: deep and round inside, level round it, whatever has been dug before.
func basin(at: Vector2, radius: float, deep: float) -> void:
	var area := box(at, radius + 2.0)
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var far := place(x, z).distance_to(at)
			var i := z * NX + x
			if far < radius:
				high[i] = minf(high[i], -deep * smoothstep(radius, radius - 1.0, far))
			elif far < radius + 1.4:
				high[i] = 0.0
			else:
				high[i] = clampf(high[i], -0.2, 0.3)
	_move(area)


## How much is missing below the ground inside a circle.
func hole(at: Vector2, radius: float) -> float:
	var area := box(at, radius)
	var out := 0.0
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			if place(x, z).distance_to(at) < radius:
				out -= minf(0.0, high[z * NX + x])
	return out * STEP * STEP


func paint(at: Vector2, radius: float, what: Look, much := 1.0) -> void:
	var area := box(at, radius)
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var t := 1.0 - place(x, z).distance_to(at) / radius
			if t > 0.0:
				_tint(z * NX + x, what, minf(1.0, t * 2.5) * much)
	changed = true


func to_bytes() -> PackedByteArray:
	var out := PackedByteArray()
	for h in high:
		out.append(clampi(roundi(h / 0.03) + 128, 0, 255))
	out.append_array(look)
	return out.compress(FileAccess.COMPRESSION_ZSTD)


func from_bytes(data: PackedByteArray) -> bool:
	var all := data.decompress(NX * NZ * 5, FileAccess.COMPRESSION_ZSTD)
	if all.size() != NX * NZ * 5:
		return false
	for i in NX * NZ:
		high[i] = (all[i] - 128) * 0.03
	look = all.slice(NX * NZ)
	changed = true
	return true
