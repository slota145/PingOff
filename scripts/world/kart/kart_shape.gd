class_name KartShape
extends RefCounted
## The four kart tracks as they were drawn: a closed curve through a few points. After a change: godot --headless --path . -s res://tools/kart/bake.gd
## (writes assets/models/kart/track_<id>.json, which the game and Blender read), then build the world of the track again.

## Half of the width of the road. Wide on purpose: nobody shall feel cramped. In bends it grows by WIDER.
const HALF := 7.0
const WIDER := 1.4
## A ramp grows for RAMP metres to RAMP_HIGH and ends suddenly; behind it the road is a bit wider.
const RAMP := 10.0
const RAMP_HIGH := 1.5
## The drawing is made bigger by this much.
const BIG := 1.32

## points: x, z, height. Along the lap (0..1000 = once round): ramps, cubes (a row of presents across the road), strips (and their side).
const TRACKS: Dictionary[String, Dictionary] = {
	# round the frozen lake, over the bridge
	"town": {
		"points": [[0, 60, 0], [45, 61, 0], [88, 52, 1], [112, 22, 3], [98, -12, 4], [60, -20, 4], [34, -42, 3], [2, -64, 2], [-42, -62, 1], [-66, -36, 0], [-60, -4, 0], [-86, 22, 0], [-74, 52, 0], [-38, 60, 0]],
		"ramps": [480, 710], "cubes": [130, 380, 610, 870], "strips": [[80, 0], [320, 4], [320, -4], [560, 0], [800, 3.5]],
	},
	# on the carpet, up on books to the bed, along it and down again
	"room": {
		"points": [[0, 58, 0], [48, 60, 0], [84, 44, 0], [88, 8, 0], [62, -14, 1], [66, -48, 5], [36, -72, 9], [-14, -74, 9], [-52, -58, 7], [-58, -22, 2], [-28, 2, 0], [-44, 32, 0], [-28, 54, 0]],
		"ramps": [660, 840], "cubes": [120, 450, 710, 930], "strips": [[60, 0], [390, 0], [650, -4], [650, 4], [890, 0]],
	},
	# round the volcano, through the bones, over the river
	"dino": {
		"points": [[0, 66, 0], [44, 68, 0], [90, 60, 2], [104, 26, 5], [76, 0, 6], [92, -34, 7], [66, -66, 6], [20, -62, 4], [-12, -40, 2], [-48, -52, 1], [-86, -36, 0], [-88, 4, 0], [-62, 28, 0], [-72, 56, 0], [-38, 66, 0]],
		"ramps": [370, 590], "cubes": [120, 370, 530, 830], "strips": [[60, 0], [320, -4], [320, 4], [480, 0], [780, 0], [920, 3]],
	},
	# an eight between the planets: the road crosses above itself
	"space": {
		"points": [[0, 56, 0], [50, 56, 0], [86, 34, 2], [84, -4, 5], [50, -24, 9], [4, -26, 12], [-44, -20, 13], [-84, -34, 12], [-90, -70, 9], [-52, -88, 5], [-12, -70, 1], [-2, -30, -1], [-22, 4, -1], [-62, 18, -1], [-74, 46, 0], [-42, 58, 0]],
		"ramps": [350, 740], "cubes": [100, 320, 520, 800], "strips": [[50, 0], [280, 0], [410, -4], [410, 4], [620, 0], [860, 0]],
	},
}


## Everything the game and Blender need, one sample every metre: at (x, y, z), way (x, z), half, bend (1 / radius, plus = to the right).
static func bake(id: String) -> Dictionary:
	var shape := TRACKS[id]
	var points: Array = shape.points
	var fine := PackedVector3Array()
	for i in points.size():
		var p: Array[Vector3] = []
		for k in range(-1, 3):
			var one: Array = points[posmod(i + k, points.size())]
			p.append(Vector3(one[0] * BIG, one[2], one[1] * BIG))
		for k in 60:
			fine.append(p[1].cubic_interpolate(p[2], p[0], p[3], k / 60.0))
	# a soft pencil: the bends lose their corners
	for turn in 34:
		var soft := fine.duplicate()
		for i in fine.size():
			var sum := Vector3.ZERO
			for k in range(-9, 10):
				sum += fine[posmod(i + k, fine.size())]
			soft[i] = sum / 19.0
		fine = soft
	var long := 0.0
	for i in fine.size():
		long += fine[i].distance_to(fine[(i + 1) % fine.size()])
	var count := roundi(long)
	var step := long / count
	var line := PackedVector3Array()
	var gone := 0.0
	var next := 0.0
	for i in fine.size():
		var to := fine[(i + 1) % fine.size()]
		var far := fine[i].distance_to(to)
		while next < gone + far and line.size() < count:
			line.append(fine[i].lerp(to, (next - gone) / far))
			next += step
		gone += far
	var bends := PackedFloat32Array()
	var ways := PackedVector2Array()
	for i in count:
		var way := line[(i + 1) % count] - line[posmod(i - 1, count)]
		ways.append(Vector2(way.x, way.z).normalized())
	for i in count:
		bends.append(ways[posmod(i - 2, count)].angle_to(ways[(i + 2) % count]) / (4.0 * step))
	var samples: Array = []
	for i in count:
		var bend := 0.0
		for k in range(-8, 9):
			bend += bends[posmod(i + k, count)] / 17.0
		var wide := 0.0
		for k in range(-24, 25):
			wide += absf(bends[posmod(i + k, count)]) / 49.0
		samples.append([snappedf(line[i].x, 0.001), snappedf(line[i].y, 0.001), snappedf(line[i].z, 0.001), snappedf(ways[i].x, 0.0001), snappedf(ways[i].y, 0.0001),
			snappedf(HALF + WIDER * smoothstep(0.006, 0.022, wide), 0.01), snappedf(bend, 0.00001)])
	var ramps: Array = []
	for wish: float in shape.ramps:  # moved to the straightest place around
		var best := INF
		var place := 0
		for i in range(int(wish / 1000.0 * count) - 30, int(wish / 1000.0 * count) + 31):
			var much := 0.0
			for k in range(-14, 26):
				much += absf(bends[posmod(i + k, count)])
			if much < best:
				best = much
				place = posmod(i, count)
		ramps.append(place)
	var cubes: Array = shape.cubes.map(func(at: float) -> int: return int(at / 1000.0 * count))
	var strips: Array = shape.strips.map(func(one: Array) -> Array: return [int(one[0] / 1000.0 * count), one[1]])
	return {"id": id, "long": count, "metre": step, "samples": samples, "ramps": ramps, "ramp": [RAMP, RAMP_HIGH], "cubes": cubes, "strips": strips}
