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

## A shortcut: half of its width, and how long it still touches the main road where it leaves and comes back.
const CUT_HALF := 4.6
const CUT_ZONE := 36

## points: x, z, height. Along the lap (0..1000 = once round): ramps, cubes (a row of presents across the road), strips (and their side).
## cut: a shortcut {from, to: samples of the lap, side: 1 leaves to the right, -1 to the left, high: heights between the two ends (none = a soft slope),
##   push: how strongly it keeps its way at the ends (0.36); along the shortcut itself, 0..1: ramps, strips (and their side), coins}.
## lifted: [from, to] samples: there the road is a bridge, the land goes on below it. jump: [from, to] samples without a road; the first ramp ends there.
## movers: big things that move on the road, see KartMover: [kind, sample] or [kind, from, to].
const TRACKS: Dictionary[String, Dictionary] = {
	# --- the snowy town ---
	# round the frozen lake, over the bridge; the shortcut runs over the ice
	"town": {
		"points": [[0, 60, 0], [45, 61, 0], [88, 52, 1], [112, 22, 3], [98, -12, 4], [60, -20, 4], [34, -42, 3], [2, -64, 2], [-42, -62, 1], [-66, -36, 0], [-60, -4, 0], [-86, 22, 0], [-74, 52, 0], [-38, 60, 0]],
		"ramps": [530, 710], "cubes": [130, 380, 610, 870], "strips": [[80, 0], [320, 4], [320, -4], [560, 0], [800, 3.5]],
		"movers": [["snowball", 300, 440]],
		"cut": {"from": 40, "to": 237, "side": -1, "high": [-0.4, -1.35, -1.35, -0.8, 1.5], "ramps": [], "strips": [[0.5, 0]], "coins": [0.36, 0.62]},
	},
	# an eight between the houses, a wooden bridge over the own road; the shortcut: up on a snowy roof and down with a jump
	"village": {
		"points": [[0, 72, 0], [46, 74, 0], [84, 58, 0], [70, 30, 1], [92, 4, 3], [62, -12, 5], [10, -18, 7], [-40, -26, 6], [-78, -48, 3], [-80, -84, 1], [-44, -106, 0], [0, -96, 0], [44, -106, 0], [78, -80, 0], [62, -48, 0], [14, -30, 0], [-22, 0, 0], [-60, 14, 0], [-88, 36, 0], [-74, 64, 0], [-38, 72, 0]],
		"ramps": [640], "cubes": [110, 330, 560, 860], "strips": [[60, 0], [300, 0], [470, 4], [470, -4], [790, 0]],
		"lifted": [[266, 310]],
		"movers": [["plow", 130, 250], ["snowball", 560, 690]],
		"cut": {"from": 345, "to": 552, "side": 1, "high": [4.6, 4.2, 2.0], "ramps": [0.62], "strips": [[0.32, 0]], "coins": [0.44]},
	},
	# hairpins up the mountain and a long wild way down; the shortcut: through the ice cave
	"mountain": {
		"points": [[0, 82, 0], [50, 82, 0], [88, 66, 1], [84, 38, 3], [42, 30, 5], [12, 14, 7], [34, -8, 9], [78, -10, 11], [92, -38, 13], [58, -52, 14], [18, -58, 15], [2, -88, 16], [-36, -102, 15], [-74, -84, 13], [-70, -52, 11], [-34, -34, 9], [-40, -4, 7], [-80, 10, 4], [-66, 40, 2], [-88, 62, 0], [-52, 82, 0]],
		"ramps": [500, 850], "cubes": [90, 300, 470, 720, 920], "strips": [[50, 0], [250, 0], [410, 0], [610, 3], [840, 0]],
		"movers": [["snowball", 480, 580], ["snowball", 790, 910], ["plow", 90, 200]],
		"cut": {"from": 585, "to": 740, "side": 1, "high": [], "ramps": [], "strips": [[0.3, 0], [0.66, 0]], "coins": [0.45]},
	},
	# --- the room of toys ---
	# on the floor round the toy train; the shortcut: through the cardboard box
	"carpet": {
		"points": [[0, 74, 0], [46, 74, 0], [84, 60, 0], [86, 30, 0], [44, 10, 0], [42, -18, 1], [84, -36, 2], [86, -70, 2], [46, -88, 1], [0, -78, 0], [-44, -90, 0], [-84, -70, 0], [-82, -36, 0], [-46, -14, 0], [-54, 18, 0], [-88, 36, 0], [-78, 66, 0], [-38, 74, 0]],
		"ramps": [430, 690], "cubes": [110, 330, 560, 840], "strips": [[55, 0], [290, 0], [480, 3.5], [640, 0], [780, 0]],
		"movers": [["train", 430], ["robot", 650]],
		"cut": {"from": 118, "to": 318, "side": 1, "high": [], "ramps": [], "strips": [[0.5, 0]], "coins": [0.34, 0.6]},
	},
	# on the carpet, up on books to the bed, along it and down again; the shortcut jumps out of a drawer
	"room": {
		"points": [[0, 58, 0], [48, 60, 0], [84, 44, 0], [88, 8, 0], [62, -14, 1], [66, -48, 5], [36, -72, 9], [-14, -74, 9], [-52, -58, 7], [-58, -22, 2], [-28, 2, 0], [-44, 32, 0], [-28, 54, 0]],
		"ramps": [660, 840], "cubes": [120, 450, 710, 930], "strips": [[60, 0], [390, 0], [650, -4], [650, 4], [890, 0]],
		"movers": [["robot", 245], ["train", 500]],
		"cut": {"from": 40, "to": 215, "side": -1, "high": [0.8, 0.8], "ramps": [0.6], "strips": [[0.35, 0]], "coins": [0.44]},
	},
	# an eight on the desk, a ruler as a bridge; the shortcut: over the keys of the toy piano
	"desk": {
		"points": [[24, 56, 0], [62, 60, 0], [100, 44, 0], [92, 12, 0], [112, -20, 1], [90, -52, 3], [48, -48, 5], [18, -18, 7], [-20, 14, 7], [-50, 46, 4], [-90, 52, 1], [-118, 24, 0], [-100, -4, 0], [-114, -36, 0], [-84, -62, 0], [-46, -50, 0], [-18, -20, 0], [2, 14, 0]],
		"ramps": [800], "cubes": [100, 270, 520, 760], "strips": [[45, 0], [215, 0], [480, 0], [600, -4], [600, 4], [870, 0]],
		"lifted": [[345, 393]],
		"movers": [["robot", 215], ["robot", 690]],
		"cut": {"from": 425, "to": 592, "side": 1, "high": [2.6, 2.0], "ramps": [], "strips": [[0.7, 0]], "coins": [0.34, 0.52]},
	},
	# --- the valley of the dinosaurs ---
	# round the pond with the stegosaurs; the shortcut: behind the waterfall
	"falls": {
		"points": [[0, 72, 0], [48, 74, 0], [86, 58, 0], [80, 26, 1], [104, 0, 2], [98, -36, 3], [64, -48, 3], [44, -22, 2], [10, -16, 1], [-16, -40, 1], [-50, -58, 1], [-84, -44, 1], [-82, -12, 0], [-50, 6, 0], [-58, 34, 0], [-90, 48, 0], [-72, 70, 0], [-36, 72, 0]],
		"ramps": [260, 780], "cubes": [90, 330, 610, 850], "strips": [[50, 0], [230, 0], [450, 0], [660, 3], [820, 0]],
		"movers": [["tricera", 130], ["egg", 470, 590]],
		"cut": {"from": 250, "to": 440, "side": 1, "high": [], "ramps": [], "strips": [[0.5, 0]], "coins": [0.34, 0.62]},
	},
	# through the bones and with a big jump over the canyon, where the own road runs below; the shortcut: over the back of the sleeping dinosaur
	"bones": {
		"points": [[0, 76, 0], [46, 78, 0], [86, 64, 1], [78, 36, 3], [92, 8, 5], [58, -8, 7], [8, -16, 7.5], [-42, -26, 7], [-80, -46, 5], [-82, -84, 3], [-44, -106, 1], [0, -96, 0], [46, -108, -1], [82, -84, -1], [66, -50, -1.5], [18, -34, -2], [-18, -4, -2], [-44, 20, -1], [-86, 22, 0], [-98, 52, 0], [-78, 76, 0], [-38, 76, 0]],
		"ramps": [257, 640], "cubes": [100, 390, 560, 740], "strips": [[50, 0], [232, 0], [470, 4], [470, -4], [690, 0], [950, 0]],
		"lifted": [[283, 312]], "jump": [284, 311],
		"movers": [["egg", 120, 240], ["tricera", 560], ["egg", 640, 730]],
		"cut": {"from": 850, "to": 1085, "side": -1, "high": [1.0, 3.6, 3.6, 2.0], "ramps": [], "strips": [[0.74, 0]], "coins": [0.45]},
	},
	# round the volcano, through the bones, over the river; the shortcut: a tunnel in the volcano
	"dino": {
		"points": [[0, 66, 0], [44, 68, 0], [90, 60, 2], [104, 26, 5], [76, 0, 6], [92, -34, 7], [66, -66, 6], [20, -62, 4], [-12, -40, 2], [-48, -52, 1], [-86, -36, 0], [-88, 4, 0], [-62, 28, 0], [-72, 56, 0], [-38, 66, 0]],
		"ramps": [360, 690], "cubes": [120, 420, 560, 830], "strips": [[60, 0], [320, -4], [320, 4], [480, 0], [780, 0], [920, 3]],
		"movers": [["tricera", 330], ["egg", 600, 690]],
		"cut": {"from": 385, "to": 585, "side": -1, "high": [], "ramps": [], "strips": [[0.5, 0]], "coins": [0.36, 0.62]},
	},
	# --- space ---
	# round the craters of the moon; the shortcut: a jump over the biggest one
	"moon": {
		"points": [[0, 68, 0], [48, 70, 0], [92, 58, 1], [98, 22, 2], [70, -4, 2], [86, -40, 3], [58, -68, 3], [18, -58, 2], [2, -26, 1], [-32, -18, 0], [-52, -48, 0], [-84, -62, 0], [-108, -36, 1], [-92, -4, 2], [-60, 14, 2], [-84, 46, 1], [-44, 66, 0]],
		"ramps": [200, 720], "cubes": [100, 320, 580, 830], "strips": [[50, 0], [260, 0], [430, 0], [640, 0], [900, 3]],
		"movers": [["asteroid", 215], ["saucer", 520], ["asteroid", 665]],
		"cut": {"from": 285, "to": 470, "side": 1, "high": [3, 3], "ramps": [0.5], "strips": [[0.2, 0], [0.36, 0], [0.74, 0]], "coins": [0.42]},
	},
	# an eight between the planets: the road crosses above itself; the shortcut: along the ring of the planet
	"space": {
		"points": [[0, 56, 0], [50, 56, 0], [86, 34, 2], [84, -4, 5], [50, -24, 9], [4, -26, 12], [-44, -20, 13], [-84, -34, 12], [-90, -70, 9], [-52, -88, 5], [-12, -70, 1], [-2, -30, -1], [-22, 4, -1], [-62, 18, -1], [-74, 46, 0], [-42, 58, 0]],
		"ramps": [350, 740], "cubes": [100, 320, 520, 800], "strips": [[50, 0], [280, 0], [410, -4], [410, 4], [620, 0], [860, 0]],
		"movers": [["asteroid", 180], ["saucer", 560]],
		"cut": {"from": 335, "to": 540, "side": 1, "high": [], "ramps": [], "strips": [[0.5, 0]], "coins": [0.36, 0.62]},
	},
	# up and down through the space station, bends between the rockets; the shortcut: the glowing portal
	"station": {
		"points": [[0, 74, 0], [48, 76, 0], [88, 60, 1], [90, 26, 3], [54, 6, 5], [16, 10, 6], [-8, -14, 8], [16, -44, 10], [60, -40, 12], [94, -58, 12], [78, -92, 12], [34, -94, 11], [-8, -78, 10], [-50, -92, 8], [-92, -88, 6], [-108, -54, 5], [-76, -34, 4], [-64, -4, 3], [-98, 14, 2], [-104, 44, 1], [-74, 62, 0], [-38, 74, 0]],
		"ramps": [520, 910], "cubes": [80, 300, 470, 670, 850], "strips": [[45, 0], [230, 0], [430, 0], [620, 0], [800, 0]],
		"movers": [["saucer", 130], ["asteroid", 400], ["saucer", 870]],
		"cut": {"from": 590, "to": 770, "side": -1, "high": [], "ramps": [], "strips": [[0.35, 0], [0.68, 0]], "coins": [0.5]},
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
	var out := {"id": id, "long": count, "metre": step, "samples": samples, "ramps": ramps, "ramp": [RAMP, RAMP_HIGH], "cubes": cubes, "strips": strips}
	if shape.has("lifted"):
		out.lifted = shape.lifted
	out.movers = shape.get("movers", [])
	if shape.has("jump"):
		out.jump = shape.jump
		out.ramps[0] = shape.jump[0]
	if shape.has("cut"):
		out.cut = _cut(shape.cut, line, ways, samples, step)
	return out


## The shortcut as an own road: it lies inside the main road at first, moves out of it in CUT_ZONE metres and comes back the same way.
## samples: [x, y, z, way x, way z, bend, s = the place of the main road that belongs to it], one every metre; open: how far (metres from the middle)
## one can drive on this side of the main road where the two are one: [sample of the main road, metres]; split and join: where the wall between them begins and ends.
static func _cut(cut: Dictionary, line: PackedVector3Array, ways: PackedVector2Array, samples: Array, step: float) -> Dictionary:
	var count := line.size()
	var from: int = cut.from
	var to: int = cut.to
	var side: int = cut.side
	var fine := PackedVector3Array()
	var on := PackedFloat32Array()
	var own := func(i: int, t: float) -> void:
		var half: float = samples[i][5]
		var u := side * (half - CUT_HALF + (2.0 * CUT_HALF + 1.2) * t * t)
		fine.append(line[i] + Vector3(-ways[i].y, 0, ways[i].x) * u)
		on.append(i)
	for k in CUT_ZONE + 1:
		own.call(from + k, float(k) / CUT_ZONE)
	var first := fine[CUT_ZONE]
	var lead := (fine[CUT_ZONE] - fine[CUT_ZONE - 3]).normalized()
	var ends := PackedVector3Array()
	var there := fine.size()
	for k in range(CUT_ZONE, -1, -1):
		own.call(to - k, float(k) / CUT_ZONE)
	var last := fine[there]
	var tail := (fine[there + 3] - fine[there]).normalized()
	ends = fine.slice(there)
	fine = fine.slice(0, there)
	# between the two ends
	var far := first.distance_to(last) * float(cut.get("push", 0.36))
	var heights: Array = [first.y] + cut.high + [last.y]
	for i in range(1, 160):
		var t := i / 160.0
		var p := first.bezier_interpolate(first + lead * far, last - tail * far, last, t)
		var part := t * (heights.size() - 1)
		var k := int(part)
		p.y = lerpf(heights[k], heights[k + 1], part - k)
		fine.append(p)
	var middle := fine.size()
	fine.append_array(ends)
	for turn in 10:  # softer up and down
		var soft := fine.duplicate()
		for i in range(CUT_ZONE + 1, middle):
			var sum := 0.0
			for k in range(-9, 10):
				sum += fine[i + k].y / 19.0
			soft[i].y = sum
		fine = soft
	# one sample every metre
	var gone := PackedFloat32Array([0.0])
	for i in range(1, fine.size()):
		gone.append(gone[i - 1] + fine[i].distance_to(fine[i - 1]))
	var before := gone[CUT_ZONE]
	var after := gone[middle]
	var long := gone[gone.size() - 1]
	var points: Array = []
	var places := PackedFloat32Array()
	var at := 0
	for m in int(long) + 1:
		while at < fine.size() - 2 and gone[at + 1] < m:
			at += 1
		var t := (m - gone[at]) / maxf(gone[at + 1] - gone[at], 0.0001)
		points.append(fine[at].lerp(fine[at + 1], t))
		var s := 0.0
		if m <= before:
			s = from + at + t
		elif m >= after:
			s = to - CUT_ZONE + (at - middle) + t
		else:
			s = lerpf(from + CUT_ZONE, to - CUT_ZONE, (m - before) / (after - before))
		places.append(s)
	var out: Array = []
	var last_ := points.size() - 1
	var way := func(i: int) -> Vector2:
		i = clampi(i, 0, last_)
		var d: Vector3 = points[mini(i + 1, last_)] - points[maxi(i - 1, 0)]
		return Vector2(d.x, d.z).normalized()
	for i in points.size():
		var bend := 0.0
		for k in range(-6, 7):
			bend += (way.call(i + k - 2) as Vector2).angle_to(way.call(i + k + 2)) / 4.0 / 13.0
		var w: Vector2 = way.call(i)
		var p: Vector3 = points[i]
		out.append([snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001), snappedf(w.x, 0.0001), snappedf(w.y, 0.0001), snappedf(bend, 0.00001), snappedf(places[i], 0.01)])
	# where the two roads are one
	var near := func(p: Vector3) -> float:
		var best := INF
		for one: Vector3 in points:
			best = minf(best, Vector2(one.x - p.x, one.z - p.z).length())
		return best
	var open: Array = []
	var split := 0
	var join := 0
	for zone: Array in [range(from, from + CUT_ZONE + 12), range(to, to - CUT_ZONE - 12, -1)]:
		for i: int in zone:
			var half: float = samples[i][5]
			var right := Vector3(-ways[i].y, 0, ways[i].x) * side
			if near.call(line[i] + right * half) > CUT_HALF:
				if absi(i - int(zone[0])) < 6:
					continue
				if zone[0] == from:
					split = i
				else:
					join = i
				break
			var u := half
			while near.call(line[i] + right * (u + 0.1)) <= CUT_HALF:
				u += 0.1
			open.append([i, snappedf(u, 0.01)])
	open.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return {"side": side, "half": CUT_HALF, "from": from, "to": to, "split": split, "join": join, "open": open, "samples": out,
		"ramps": cut.ramps.map(func(t: float) -> int: return int(t * long)), "strips": cut.strips.map(func(one: Array) -> Array: return [int(one[0] * long), one[1]]),
		"coins": cut.coins.map(func(t: float) -> int: return int(t * long))}
