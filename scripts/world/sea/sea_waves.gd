class_name SeaWaves
extends RefCounted
## The waves of the open sea. The same numbers as in assets/shaders/sea_waves.gdshaderinc, so that ships really float on what is drawn.

const WAVES: Array[Vector4] = [Vector4(0.105, 0.050, 0.95, 0.48), Vector4(-0.062, 0.142, 1.18, 0.33), Vector4(0.225, -0.170, 1.62, 0.17)]
## The mountains of a storm: wave number, speed, height; CROSS: the same of a second wave, turned by w.
const SWELL := Vector3(0.076, 0.60, 4.80)
const CROSS := Vector4(0.135, 0.95, 1.20, 0.80)
const SHORE := "res://assets/models/sea/shore.png"

## The storm now: middle, radius, strength 0..1, and where its waves come from.
static var storm := Vector4(0, 0, 130, 0)
static var way := Vector2(0, 1)
## The whirlpool: middle, radius, depth.
static var whirl := Vector4(0, 0, 27, 0)
static var _shore: Image


static func height(at: Vector2, time: float) -> float:
	var h := 0.0
	for w in WAVES:
		h += sin(at.x * w.x + at.y * w.y + time * w.z) * w.w
	if whirl.w > 0.0:
		var k := 1.0 - at.distance_to(Vector2(whirl.x, whirl.y)) / whirl.z
		if k > 0.0:
			k = minf(k, 0.88)
			h -= k * k * whirl.w
	var much := rough(at)
	if much > 0.0:
		h += much * (sin(at.dot(way * SWELL.x) + time * SWELL.y) * SWELL.z + sin(at.dot(way.rotated(CROSS.w) * CROSS.x) + time * CROSS.y) * CROSS.z)
	return h


## How much of the storm there is here, 0..1: nothing outside of it and nothing near land.
static func rough(at: Vector2) -> float:
	if storm.w <= 0.0:
		return 0.0
	var far := at.distance_to(Vector2(storm.x, storm.y))
	if far >= storm.z:
		return 0.0
	return storm.w * (1.0 - smoothstep(storm.z * 0.55, storm.z, far)) * smoothstep(14.0, 29.0, land(at))


## Metres to the nearest land (30 = far enough), from the same picture as the foam, softened in the same way.
static func land(at: Vector2) -> float:
	if _shore == null:
		if not ResourceLoader.exists(SHORE):
			return 30.0
		_shore = (load(SHORE) as Texture2D).get_image()
		if _shore.is_compressed():
			_shore.decompress()
	var size := _shore.get_size()
	var p := (at - SeaChart.EDGE.position) / SeaChart.EDGE.size * Vector2(size) - Vector2(0.5, 0.5)
	var a := Vector2i(p.floor())
	var k := p - p.floor()
	return lerpf(lerpf(_dot(a, size), _dot(a + Vector2i(1, 0), size), k.x), lerpf(_dot(a + Vector2i(0, 1), size), _dot(a + Vector2i(1, 1), size), k.x), k.y) * 30.0


static func _dot(at: Vector2i, size: Vector2i) -> float:
	return _shore.get_pixelv(at.clamp(Vector2i.ZERO, size - Vector2i.ONE)).r


## Height, pitch and roll of something so long and wide which lies on the water and looks along (sin yaw, cos yaw).
static func lie(at: Vector2, yaw: float, long: float, wide: float, time: float) -> Vector3:
	var ahead := Vector2(sin(yaw), cos(yaw)) * long * 0.4
	var side := Vector2(cos(yaw), -sin(yaw)) * wide * 0.5
	var front := height(at + ahead, time)
	var back := height(at - ahead, time)
	var left := height(at + side, time)
	var right := height(at - side, time)
	return Vector3((front + back + left + right) * 0.25, -atan2(front - back, long * 0.8), atan2(left - right, wide))
