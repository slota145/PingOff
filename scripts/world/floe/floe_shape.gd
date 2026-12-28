class_name FloeShape
extends RefCounted
## Formulas of the island after the author's maps (docs/references/floe_map.jpg, floe_big_map.jpg): x to the right, z towards the viewer, metres. Only the bake tool
## uses it; the game reads the finished grid.

## Pieces of land: middle, half sizes, height of the ground.
const LANDS: Array[Array] = [
	[Vector2(4, -10), Vector2(27, 23), 3.2],  # round the mountain
	[Vector2(-19, -37), Vector2(24, 17), 3.4],  # town
	[Vector2(6, -34), Vector2(16, 14), 3.4],
	[Vector2(37, -30), Vector2(27, 20), 3.8],  # forest
	[Vector2(-50, -6), Vector2(21, 19), 2.4],  # sweets
	[Vector2(-36, 31), Vector2(24, 18), 1.5],  # pirates
	[Vector2(-10, 22), Vector2(19, 17), 2.4],
	[Vector2(22, 27), Vector2(27, 18), 2.4],  # crystals
	[Vector2(55, 5), Vector2(18, 15), 1.5],  # harbour
	[Vector2(67, 9), Vector2(7, 7), 1.6],  # lighthouse
	[Vector2(37, 2), Vector2(16, 12), 2.6],  # stairs to the harbour
	[Vector2(-97, -12), Vector2(23, 23), 2.4],  # amusement park
	[Vector2(81, 42), Vector2(24, 20), 2.0],  # volcano
	[Vector2(91, -44), Vector2(23, 20), 3.2],  # space base
]
const PEAK := Vector2(6, -13)
const PEAK_HIGH := 17.0
## The small volcano: middle, radius of its foot, how high; its top is flat, the crater lies in it.
const VOLCANO := Vector2(88, 38)
const VOLCANO_WIDE := 13.5
const VOLCANO_HIGH := 9.0
const LAKE := Vector2(38, -29)
const LAKE_WIDE := Vector2(11.5, 7.5)
const LAGOON := Vector2(-36, 30)
const LAGOON_WIDE := Vector2(12, 7.5)
## Rough snow, but flat where houses stand: middle, radius, height.
const FLATS: Array[Vector4] = [Vector4(-19, -37, 14, 3.4), Vector4(55, 5, 13, 1.5), Vector4(-52, -10, 9, 2.6), Vector4(27, 25, 11, 2.4), Vector4(50, -40, 6, 3.8), Vector4(-7, 6, 6, 3.0),
	Vector4(-97, -12, 19, 2.4), Vector4(66, 43, 9, 2.0), Vector4(81, 56, 6, 2.0), Vector4(91, -44, 17, 3.2)]


static func smooth_max(a: float, b: float, k: float) -> float:
	var h := clampf(0.5 + 0.5 * (a - b) / k, 0.0, 1.0)
	return lerpf(b, a, h) + k * h * (1.0 - h)


## How far inside the land, metres (minus = sea).
static func inside(p: Vector2) -> float:
	var warp := p + Vector2(1.6 * sin(p.y * 0.21 + 1.0) + 0.7 * sin(p.y * 0.53), 1.6 * sin(p.x * 0.19) + 0.7 * sin(p.x * 0.47 + 2.0))
	var best := -99.0
	for land in LANDS:
		var q := (warp - (land[0] as Vector2)) / (land[1] as Vector2)
		best = smooth_max(best, (1.0 - q.length()) * minf(land[1].x, land[1].y), 2.2)
	return best


static func _lake(p: Vector2, middle: Vector2, wide: Vector2) -> float:
	var a := (p - middle).angle()
	return (1.0 - ((p - middle) / wide).length() * (1.0 + 0.08 * sin(a * 3.0 + 1.0))) * minf(wide.x, wide.y)


## [height, ground]
static func at(p: Vector2) -> Array:
	var land := inside(p)
	var sum := 0.0
	var weight := 0.0001
	for one in LANDS:
		var q := (p - (one[0] as Vector2)) / (one[1] as Vector2)
		var w := exp(-2.6 * q.length_squared())
		sum += w * float(one[2])
		weight += w
	var base := sum / weight
	var ground := FloeLand.Ground.SNOW
	var rough := 0.45 * sin(p.x * 0.23 + 1.3 * sin(p.y * 0.11)) * sin(p.y * 0.27 + 0.5) + 0.25 * sin(p.x * 0.51 + p.y * 0.33)
	# snow drifts
	rough += 0.9 * pow(maxf(0.0, sin(p.x * 0.13 + 2.0) * sin(p.y * 0.17 + 0.7)), 3.0)
	var far := p.distance_to(PEAK)
	var mountain := 0.0
	if far < 26.0:
		var a := (p - PEAK).angle()
		var wide := 20.0 * (1.0 + 0.10 * sin(a * 3.0 + 0.8) + 0.05 * sin(a * 7.0))
		var t := clampf(1.0 - far / wide, 0.0, 1.0)
		# steep rocks with ridges, a gentle snow side to the south west (the way of the cable car and the best slide)
		var gentle := 0.5 + 0.5 * cos(a - 2.35)
		mountain = PEAK_HIGH * lerpf(pow(t, 1.15) * (1.0 + 0.10 * sin(a * 5.0) * t * (1.0 - t) * 4.0), smoothstep(0.0, 1.0, t) * 0.55 + t * 0.45, gentle)
		mountain = minf(mountain, PEAK_HIGH * 0.86 + 0.2 * t)  # the top is flat enough for the observatory
	for flat in FLATS:
		var d := p.distance_to(Vector2(flat.x, flat.y))
		var w := 1.0 - smoothstep(flat.z * 0.75, flat.z * 1.25, d)
		rough *= 1.0 - w * 0.95
		base = lerpf(base, flat.w, w)
	var hot := p.distance_to(VOLCANO)
	if hot < VOLCANO_WIDE + 1.0:
		var a := (p - VOLCANO).angle()
		var wide := VOLCANO_WIDE * (1.0 + 0.05 * sin(a * 5.0 + 0.6))
		var t := clampf((wide - hot) / (wide - 4.2), 0.0, 1.0)
		mountain = VOLCANO_HIGH * (t * 0.7 + smoothstep(0.0, 1.0, t) * 0.3)
		rough *= 1.0 - smoothstep(0.0, 0.3, t)
	if p.distance_to(Vector2(80, 42)) < 21.0 + 2.0 * sin(p.angle_to_point(Vector2(80, 42)) * 4.0) and land > 2.6 + 1.4 * sin(p.x * 0.4 + p.y * 0.3):
		ground = FloeLand.Ground.WARM
	var high := base + rough + mountain
	var lake := _lake(p, LAKE, LAKE_WIDE)
	if lake > -3.0:
		high = lerpf(high, 3.25, smoothstep(-3.0, 0.3, lake))
		if lake > 0.0:
			ground = FloeLand.Ground.ICE
			high = 3.25
	var lagoon := _lake(p, LAGOON, LAGOON_WIDE)
	if lagoon > -4.0:
		high = lerpf(high, 0.55, smoothstep(-4.0, -0.4, lagoon))
		if lagoon > -3.4:
			ground = FloeLand.Ground.SAND
		if lagoon > 0.0:
			high = lerpf(0.4, -1.3, smoothstep(0.0, 1.6, lagoon))
			ground = FloeLand.Ground.SAND
	if land < 1.5:  # the edge: an icy cliff into the sea
		high = lerpf(-2.6, high, smoothstep(-0.9, 0.9, land))
	if land < -0.9:
		high = -2.6
	return [high, ground]


static func place_of(p: Vector2) -> int:
	var best := 0
	var near := INF
	for i in FloeLand.PLACES.size():
		var place: Array = FloeLand.PLACES.values()[i]
		var d := p.distance_to(place[0]) / float(place[1])
		if d < near:
			near = d
			best = i
	return best
