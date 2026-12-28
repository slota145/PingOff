class_name FloeLayout
extends RefCounted
## What stands on the island and where. The models (assets/models/floe/<kind>.glb, tools/blender/floe_*.py) keep to the sizes in KINDS, so nobody
## walks through a wall. No pictures here.

## Parts one cannot walk through, metres, from the middle of the model on the ground, +z = its front. A part is [x, z, half x, half z, low, top] or
## [x, z, radius, low, top]. "thin" = small things to be seen from near only.
const KINDS: Dictionary[String, Dictionary] = {
	"house": {"parts": [[0.0, 0.0, 2.5, 2.1, 0.0, 3.4]]},
	"igloo": {"parts": [[0.0, 0.0, 2.3, 0.0, 2.2]]},
	"fountain": {"parts": [[0.0, 0.0, 2.2, 0.0, 0.75]]},
	"fir": {"parts": [[0.0, 0.0, 0.55, 0.0, 4.6]]},
	"fir_small": {"parts": [[0.0, 0.0, 0.45, 0.0, 2.6]]},
	"heap": {"parts": [[0.0, 0.0, 1.35, 0.0, 1.25]]},
	"rock": {"parts": [[0.0, 0.0, 1.2, 0.0, 1.5]]},
	"fence": {"parts": [[0.0, 0.0, 1.5, 0.12, 0.0, 0.8]], "thin": true},
	"flags": {"parts": [[-2.5, 0.0, 0.12, 0.0, 2.6], [2.5, 0.0, 0.12, 0.0, 2.6]], "thin": true},
	"lamp": {"parts": [[0.0, 0.0, 0.16, 0.0, 2.8]], "thin": true},
	"barrel": {"parts": [[0.0, 0.0, 0.55, 0.0, 1.1]], "thin": true},
	"big_barrel": {"parts": [[-0.95, 0.0, 0.14, 1.2, 0.0, 1.9], [0.95, 0.0, 0.14, 1.2, 0.0, 1.9], [0.0, -1.2, 1.0, 0.14, 0.0, 1.9], [0.0, 0.0, 1.0, 1.25, 1.75, 2.1]]},
	"crate": {"parts": [[0.0, 0.0, 0.6, 0.6, 0.0, 1.15]]},
	"observatory": {"parts": [[0.0, 0.0, 3.0, 0.0, 4.8]]},
	"station": {"parts": [[-1.9, 0.0, 0.18, 1.5, 0.0, 2.6], [1.9, 0.0, 0.18, 1.5, 0.0, 2.6], [0.0, 0.0, 2.2, 1.7, 2.6, 3.6]]},
	"jelly": {"parts": [[0.0, 0.0, 1.3, 0.0, 0.8]]},
	"cake": {"parts": [[0.0, 0.0, 4.6, 0.0, 2.6], [0.0, 0.0, 3.2, 2.6, 5.0], [0.0, 0.0, 1.9, 5.0, 7.0]]},
	"cupcake": {"parts": [[0.0, 0.0, 1.35, 0.0, 2.1]]},
	"lollipop": {"parts": [[0.0, 0.0, 0.28, 0.0, 5.0]]},
	"cane": {"parts": [[0.0, 0.0, 0.25, 0.0, 3.0]]},
	"gumdrop": {"parts": [[0.0, 0.0, 0.95, 0.0, 1.15]]},
	"wafer": {"parts": [[0.0, 0.0, 1.5, 0.4, 0.0, 1.7]]},
	"ship": {"parts": [[0.0, 0.0, 6.2, 2.1, -1.5, 2.1], [-4.7, 0.0, 1.5, 2.1, 2.1, 3.5], [0.5, 0.0, 0.3, 2.1, 9.0]]},
	"palm": {"parts": [[0.0, 0.0, 0.32, 0.0, 4.6]]},
	"pier": {"parts": [[0.0, 0.0, 3.0, 1.1, -2.6, 0.75]]},
	"cave": {"parts": [[-3.1, 0.0, 1.3, 3.4, 0.0, 5.2], [3.1, 0.0, 1.3, 3.4, 0.0, 5.2], [0.0, 0.0, 2.0, 3.4, 3.1, 6.0]]},
	"crystal": {"parts": [[0.0, 0.0, 1.0, 0.0, 4.2]]},
	"crystal_small": {"parts": [[0.0, 0.0, 0.75, 0.0, 1.7]]},
	"container": {"parts": [[0.0, 0.0, 3.0, 1.25, 0.0, 2.5]]},
	"crane": {"parts": [[0.0, 0.0, 1.1, 0.0, 9.0]]},
	"lighthouse": {"parts": [[0.0, 0.0, 2.3, 0.0, 11.0]]},
	"bridge": {"parts": [[0.0, 0.0, 9.0, 1.7, -2.6, 0.0]]},
	"sign": {"parts": [], "thin": true},
	# amusement park (docs/references/floe_park.jpg). wheel and gondola turn round (0, 8.4, 0), radius 5.6
	"wheel_base": {"parts": [[0.0, 0.0, 4.4, 2.3, 0.0, 0.4], [-3.1, 1.7, 0.5, 0.4, 0.4, 4.0], [3.1, 1.7, 0.5, 0.4, 0.4, 4.0], [-3.1, -1.7, 0.5, 0.4, 0.4, 4.0], [3.1, -1.7, 0.5, 0.4, 0.4, 4.0]]},
	"carousel": {"parts": [[0.0, 0.0, 4.2, 0.0, 0.5], [0.0, 0.0, 1.0, 0.5, 4.0], [0.0, 0.0, 4.2, 3.7, 5.6]]},
	"slide_tower": {"parts": [[0.0, 0.0, 2.2, 0.0, 10.0]]},  # and the chute: spiral()
	"bouncy": {"parts": [[0.0, 0.0, 3.4, 3.4, 0.0, 0.5], [-3.2, 0.0, 0.45, 3.6, 0.0, 2.3], [3.2, 0.0, 0.45, 3.6, 0.0, 2.3], [0.0, -3.2, 3.6, 0.45, 0.0, 2.3], [-2.5, 3.2, 1.1, 0.45, 0.0, 2.3], [2.5, 3.2, 1.1, 0.45, 0.0, 2.3]]},
	"ice_stand": {"parts": [[0.0, 0.0, 1.9, 1.5, 0.0, 3.0]]},
	"park_gate": {"parts": [[-3.0, 0.0, 0.6, 0.0, 4.6], [3.0, 0.0, 0.6, 0.0, 4.6]]},
	"ticket": {"parts": [[0.0, 0.0, 1.6, 0.0, 3.2]]},
	"prizes": {"parts": [[0.0, 0.0, 1.5, 0.9, 0.0, 1.1], [0.0, 0.0, 0.8, 0.8, 1.1, 2.1]]},
	# volcano (docs/references/floe_volcano.jpg); the mountain itself is ground
	"crater": {"parts": [[0.0, 0.0, 2.5, -1.0, 0.06]]},
	"geyser": {"parts": [[0.0, 0.0, 1.8, -1.0, 0.35]]},
	"spring": {"parts": [[0.0, 0.0, 2.9, -1.0, 0.14]]},
	"rock_arch": {"parts": [[-2.6, 0.0, 1.0, 0.0, 3.4], [2.6, 0.0, 1.0, 0.0, 3.4], [0.0, 0.0, 3.2, 0.8, 3.2, 4.2]]},
	"basalt": {"parts": [[0.0, 1.35, 0.85, -0.5, 1.2], [-1.3, 0.0, 0.85, -0.5, 2.3], [1.3, 0.1, 0.85, -0.5, 2.6], [0.0, -1.0, 0.95, -0.5, 3.6]]},
	"bath_hut": {"parts": [[0.0, 0.0, 2.3, 2.0, 0.0, 3.2], [0.0, 0.0, 2.3, 0.7, 3.2, 3.6]]},
	"lava_rock": {"parts": [[0.0, 0.0, 1.25, 0.0, 2.2]]},
	"duck": {"parts": [[0.0, 0.0, 1.4, -0.3, 0.9], [0.0, 0.0, 0.55, 0.9, 1.9]]},
	# space base (docs/references/floe_space.jpg); the rocket stands on the pad and flies away
	"launch_pad": {"parts": [[0.0, 0.0, 4.2, -0.5, 0.5], [0.0, 0.0, 1.8, 0.5, 9.5]]},
	"service_tower": {"parts": [[0.0, 1.0, 2.4, 0.9, 0.0, 1.25, 0.5208, 0.3], [3.2, 0.0, 0.85, 1.9, 2.2, 2.5], [0.0, -1.0, 2.4, 0.9, 2.5, 3.75, -0.5208, 0.3], [-3.2, 0.0, 0.85, 1.9, 4.7, 5.0],
		[3.9, 1.7, 0.18, 0.0, 2.5], [3.9, -1.7, 0.18, 0.0, 2.5], [-3.9, 1.7, 0.18, 0.0, 5.0], [-3.9, -1.7, 0.18, 0.0, 5.0], [-3.2, -2.6, 0.7, 0.7, 0.0, 8.0]]},
	"dome": {"parts": [[0.0, 0.0, 3.5, 0.0, 2.6], [0.0, 0.0, 2.6, 2.6, 3.9], [0.0, 3.7, 1.05, 0.4, 0.0, 2.3]]},
	"dish": {"parts": [[0.0, 0.0, 1.3, 1.3, 0.0, 2.2], [0.0, 0.0, 1.6, 2.2, 5.5]]},
	"glass_tunnel": {"parts": [[-1.95, 0.0, 0.25, 4.0, 0.0, 2.6], [1.95, 0.0, 0.25, 4.0, 0.0, 2.6], [0.0, 0.0, 2.1, 4.0, 2.7, 3.3]]},
	"rover": {"parts": [[0.0, 0.0, 1.4, 1.9, 0.0, 2.1]]},
	"supply": {"parts": [[0.0, 0.0, 1.0, 0.9, 0.0, 2.3]]},
	"landing_pad": {"parts": [[0.0, 0.0, 3.6, -0.5, 0.25]]},
}
## [kind, x, z, turn in degrees, size, height above the snow or NAN]; colours of containers and gumdrops come from the number of the thing.
const THINGS: Array[Array] = [
	# town
	["fountain", -19, -36, 0], ["house", -31, -39, 40], ["house", -25, -46, 15], ["house", -12, -47, -10], ["house", -5, -42, -35],
	["igloo", -27, -28, 70], ["igloo", -13, -26, 150], ["igloo", -18, -49, 0], ["flags", -19, -33.4, 0], ["flags", -10, -34, 60], ["flags", -27, -36, 80],
	["lamp", -15, -40, 0], ["lamp", -23, -40, 0], ["lamp", -15, -32, 0], ["fence", -34, -32, 70], ["fence", -7, -29, 20], ["fence", -21, -44, 0],
	["barrel", -28.4, -42, 0], ["barrel", -9.5, -43.5, 0], ["heap", -22, -32.5, 20], ["heap", -13, -36, 90], ["jelly", -31, -33.5, 0], ["crate", -7.5, -38, 20], ["sign", -14, -21, 0],
	# mountain
	["observatory", 6, -14, 0], ["station", -7, 6, -33], ["rock", 1, 4, 0], ["rock", 15, 3, 40], ["rock", -13, -6, 90], ["heap", -2, 7, 0], ["heap", 10, 6, 0], ["heap", -12, 1, 30], ["jelly", -9, 11, 0], ["rock", 21, -8, 10], ["rock", 9, -31, 0],
	# forest
	["house", 51, -39, -40], ["fence", 46, -43, -10], ["fence", 55, -33, 60], ["sign", 25, -18, 20], ["heap", 30, -38, 0], ["heap", 47, -21, 0], ["heap", 25, -27, 0], ["barrel", 48, -37, 0], ["big_barrel", 36, -41, 160], ["crate", 54, -25, 20], ["jelly", 24, -35, 0],
	# sweets
	["cake", -53, -12, 0], ["lollipop", -62, -10, 20], ["lollipop", -44, -13, -20], ["lollipop", -60, 1, 40], ["lollipop", -40, -5, 0], ["lollipop", -55, 6, 10], ["lollipop", -46, -18, 0],
	["cane", -50, -5, 0], ["cane", -56, -5, 180], ["cane", -45, 4, 60], ["cane", -41, 1, 0], ["cupcake", -47, 1, 0], ["cupcake", -61, -5, 0], ["cupcake", -52, 5, 0], ["wafer", -46, -9, 50], ["wafer", -60, -15, 110], ["wafer", -56, 1, 10],
	["gumdrop", -49, 9, 0], ["gumdrop", -46, 8, 0], ["gumdrop", -58, 6, 0], ["gumdrop", -42, -9, 0], ["gumdrop", -65, -7, 0], ["gumdrop", -65, -3, 0], ["gumdrop", -51, -20, 0], ["jelly", -44, 5, 0],
	# pirates
	["ship", -36.5, 30.5, 12, 1.0, 0.0], ["palm", -50, 25, 0], ["palm", -51, 34, 90], ["palm", -41, 40, 40], ["palm", -24, 37, 200], ["palm", -22, 24, 120], ["palm", -37, 19, 10],
	["pier", -36, 24.6, 95, 1.0, 0.0], ["pier", -30, 38, 60, 1.0, 0.0], ["barrel", -32, 20.5, 0], ["barrel", -30.8, 20.8, 0], ["barrel", -31.4, 21.6, 0], ["crate", -26, 40, 15], ["crate", -44, 38, 40], ["big_barrel", -24, 31, -90], ["rock", -47, 20, 0], ["heap", -19, 29, 0], ["jelly", -20.5, 27, 0], ["heap", -16, 21, 40],
	# crystals
	["cave", 27, 24, 20], ["crystal", 21, 27, 0], ["crystal", 34, 27, 60], ["crystal", 18, 20, 120], ["crystal", 36, 19, 30], ["crystal", 28, 36, 80],
	["crystal_small", 22, 30, 0], ["crystal_small", 32, 31, 50], ["crystal_small", 16, 24, 90], ["crystal_small", 38, 24, 0], ["crystal_small", 24, 16, 20], ["crystal_small", 12, 33, 0], ["heap", 17, 31, 0], ["heap", 33, 13, 0], ["heap", 8, 22, 0], ["jelly", 20, 13, 0], ["rock", 5, 29, 0], ["fence", 9, 14, 40], ["fence", 0, 19, 100],
	# harbour
	["lighthouse", 67, 9, 0], ["crane", 58, -2, 0], ["container", 51, 9, 10], ["container", 52, 12.5, 10], ["container", 51.5, 10.7, 10, 1.0, 2.5], ["container", 61, 1, 100], ["container", 64, 0, 100], ["container", 47, 0, 60], ["container", 55, 3, -10],
	# amusement park
	["wheel_base", -103, -25, 18], ["slide_tower", -86, -23, 0], ["carousel", -109, -9, 0], ["bouncy", -95, 3, 12], ["park_gate", -79.5, -9.5, 84],
	["ice_stand", -90, -8, 25], ["ice_stand", -107, 3, 60], ["ticket", -84, -2, 60], ["prizes", -97, -14, 20], ["prizes", -112, -18, 70], ["prizes", -85, -13, -30],
	["flags", -92, -15, 20], ["flags", -101, -4, 80], ["flags", -88, 3, -50], ["lamp", -94, -10, 0], ["lamp", -101, -15, 0], ["lamp", -84, -7, 0], ["heap", -103, -11, 0], ["heap", -92, -29, 40], ["heap", -100, 7, 0], ["jelly", -111, -2, 0], ["jelly", -95, -22, 0], ["fence", -88, 6.5, 30], ["fence", -114, -14, 80],
	# volcano
	["crater", 88, 38, -110], ["geyser", 68, 31.5, 0], ["geyser", 76, 56, 0], ["geyser", 99, 52, 0], ["spring", 63.5, 43, 0], ["spring", 71.5, 48.5, 0], ["spring", 88, 57, 0],
	["rock_arch", 72, 38, 70], ["basalt", 66, 53, 0], ["basalt", 77, 29, 40], ["bath_hut", 73, 57, 150, 1.0], ["lava_rock", 82, 52, 0], ["lava_rock", 69.5, 43, 80], ["lava_rock", 95, 56, 30], ["duck", 67, 39, 20], ["duck", 84, 59.5, 200], ["duck", 73, 53, 100],
	# space base
	["launch_pad", 90, -52, 0], ["service_tower", 99.2, -52, 0], ["dome", 76, -48, 70], ["dome", 81, -56.5, 20], ["dish", 106, -42, -50], ["landing_pad", 98, -33, 0], ["glass_tunnel", 83, -42, 68], ["rover", 91, -41, 60], ["rover", 105, -34.5, -120],
	["supply", 88, -34, 20], ["supply", 89.6, -35.4, 70], ["supply", 103, -46.5, 10], ["supply", 78, -40, 40], ["supply", 85, -48, 0], ["heap", 96, -43, 0], ["heap", 78, -34, 50], ["heap", 84, -29, 0], ["jelly", 91, -29, 0], ["jelly", 73, -41, 0], ["lamp", 86, -45, 0], ["lamp", 94, -38, 0], ["rock", 101, -29.5, 0],
	["pier", 53, 17.5, 90, 1.0, 0.0], ["pier", 60, 16.5, 80, 1.0, 0.0], ["crate", 57, 9, 0], ["crate", 58.4, 9.6, 30], ["barrel", 47, 6, 0], ["barrel", 62, 12, 0], ["jelly", 49, 5, 0], ["heap", 43, 3, 0], ["heap", 57, 13, 0],
]
## Middle of places full of firs: middle, radius, how many.
const WOODS: Array[Array] = [[Vector2(24, -42), 9.0, 11], [Vector2(44, -44), 9.0, 10], [Vector2(56, -30), 8.0, 11], [Vector2(46, -16), 7.0, 9], [Vector2(24, -22), 6.0, 6], [Vector2(16, 6), 6.0, 6],
	[Vector2(0, -44), 6.0, 4], [Vector2(-36, -36), 4.0, 4], [Vector2(-12, 14), 5.0, 5], [Vector2(-3, 30), 6.0, 5], [Vector2(36, 8), 5.0, 4], [Vector2(-8, -24), 4.0, 4],
	[Vector2(-114, -22), 5.0, 4], [Vector2(-86, 6), 4.0, 2], [Vector2(-90, -30), 4.0, 3], [Vector2(72, -36), 4.0, 3], [Vector2(108, -52), 4.0, 3]]
## Where treasure chests may stand.
const CHESTS: Array[Vector2] = [
	Vector2(-29, -43), Vector2(-15.5, -45), Vector2(-9, -39), Vector2(-24, -25), Vector2(-20.5, -40), Vector2(-32, -35),
	Vector2(1, -14), Vector2(6, -8.5), Vector2(-7, 6.2), Vector2(17, -1), Vector2(12, -30),
	Vector2(38, -29), Vector2(48, -35), Vector2(30, -42), Vector2(56, -22), Vector2(36, -16), Vector2(43, -44),
	Vector2(-53, -5.5), Vector2(-60, -18), Vector2(-46, -2), Vector2(-57, 4), Vector2(-49, 6), Vector2(-42, -12),
	Vector2(-32, 31.5), Vector2(-28, 22), Vector2(-47, 38), Vector2(-49, 29), Vector2(-22.5, 28.3), Vector2(-20, 34),
	Vector2(27, 24), Vector2(19, 23), Vector2(34, 32), Vector2(24, 38), Vector2(10, 27), Vector2(38, 14),
	Vector2(63, 6), Vector2(49, 11), Vector2(57, 1), Vector2(66, 14), Vector2(50, -3), Vector2(37, 3), Vector2(-4, 22),
	Vector2(-103, -20.5), Vector2(-90, -20), Vector2(-109, -3.5), Vector2(-94.6, 2), Vector2(-81, -14), Vector2(-79, -4), Vector2(-116, -9), Vector2(-98, -30),
	Vector2(62, 48), Vector2(74, 33.5), Vector2(78, 51), Vector2(94, 51.5), Vector2(69, 57), Vector2(67, 48.5), Vector2(102, 47),
	Vector2(95.8, -52.6), Vector2(84.5, -52), Vector2(72, -52), Vector2(98, -33), Vector2(102, -40), Vector2(86, -37.5), Vector2(80, -31),
]
## Where the sledges with a propeller wait: [place, turn].
const SLEDGES: Array[Vector3] = [Vector3(-17, -22, 2.6), Vector3(27, -33, 0.8), Vector3(-36, 1, 1.2), Vector3(-20, 20, 0.6), Vector3(14, 22, 2.0), Vector3(44, 9, -1.0),
	Vector3(-98, -9, 1.6), Vector3(-88, 0, 0.8), Vector3(87, 51.6, -1.6), Vector3(80, -37, -1.6)]
## Bridges (to the sweets, to the park from there and from the pirates, to the volcano, to the space base): both ends.
const BRIDGES: Array[Array] = [[Vector2(-33, -4), Vector2(-16, -2)], [Vector2(-80, -8), Vector2(-64, -5.5)], [Vector2(-83, 3), Vector2(-56, 18)], [Vector2(42, 32), Vector2(63.5, 37.5)], [Vector2(57, -31), Vector2(75, -38)]]


## Puts everything on the land: the list of things {kind, at, turn, size, base, solids: [numbers]} and what is in the way.
## The masts of the cable car and its gate up at the observatory: [where, how thick].
const CABLE: Dictionary[Vector2, float] = {Vector2(-4.0, 1.4): 0.6, Vector2(2.5, -8.6): 0.6, Vector2(2.7, -11.9): 0.2, Vector2(5.4, -10.1): 0.2}


static func build(land: FloeLand) -> Array[Dictionary]:
	if land.map:
		return FloeArena.build(land)
	var out_: Array[Dictionary] = []
	for thing in THINGS:
		_put(land, out_, thing[0], Vector2(thing[1], thing[2]), deg_to_rad(thing[3]), thing[4] if thing.size() > 4 else 1.0, thing[5] if thing.size() > 5 else NAN)
	for ends in BRIDGES:
		var way: Vector2 = ends[1] - ends[0]
		_put(land, out_, "bridge", (ends[0] + ends[1]) / 2.0, -way.angle(), way.length() / 18.0, maxf(land.snow(ends[0]), land.snow(ends[1])), true)
	for thing in out_:
		if thing.kind == "slide_tower":
			_spiral(land, thing)
	for foot in CABLE:
		land.add_solid({"at": foot, "r": CABLE[foot], "low": land.snow(foot), "top": land.snow(foot) + 4.0, "kind": "cable"})
	var random := RandomNumberGenerator.new()
	random.seed = 7
	for wood in WOODS:
		var left: int = wood[2]
		for i in 200:
			if left == 0:
				break
			var at: Vector2 = (wood[0] as Vector2) + Vector2.from_angle(random.randf() * TAU) * float(wood[1]) * sqrt(random.randf())
			if land.snow(at) < 1.2 or land.made_of(at) != FloeLand.Ground.SNOW or land.slope(at).length() > 0.7 or not _free(land, at, 1.5) or CHESTS.any(func(c: Vector2) -> bool: return c.distance_to(at) < 2.2) or BRIDGES.any(func(b: Array) -> bool: return at.distance_to(Geometry2D.get_closest_point_to_segment(at, b[0] - (b[1] - b[0]).normalized() * 7.0, b[1] + (b[1] - b[0]).normalized() * 5.0)) < 4.0):
				continue
			_put(land, out_, "fir" if random.randf() < 0.7 else "fir_small", at, random.randf() * TAU, random.randf_range(0.85, 1.2))
			left -= 1
	return out_


static func _free(land: FloeLand, at: Vector2, more: float) -> bool:
	for i in land.near(at):
		if FloeLand._within(land.solids[i], at, more):
			return false
	return true


static func _put(land: FloeLand, out_: Array[Dictionary], kind: String, at: Vector2, turn: float, size := 1.0, high := NAN, fixed := false) -> void:
	var base := land.snow(at) if is_nan(high) else (high if fixed else (0.0 if high == 0.0 else land.snow(at) + high))
	if kind in ["rock", "heap", "barrel"]:  # on a slope they sit in the snow
		for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			base = minf(base, land.snow(at + way * 0.9 * size))
	put(land, out_, kind, at, turn, base, size)


## The chute round the tower: one turn and a half from the balcony at the back down to the front. Pieces that carry one along; hub keeps one in it.
static func _spiral(land: FloeLand, tower: Dictionary) -> void:
	var middle: Vector2 = tower.at
	var base: float = tower.base
	const PARTS := 27
	for i in PARTS:
		var t := (i + 0.5) / PARTS
		var a := deg_to_rad(-90.0 + 540.0 * t)
		var long := deg_to_rad(540.0 / PARTS) * CHUTE
		land.add_solid({"at": middle + Vector2.from_angle(a) * CHUTE, "turn": a + PI / 2.0, "half": Vector2(long * 0.62, 0.72), "low": base, "top": base + 6.2 - 5.85 * t, "lean": -5.85 / PARTS / long, "thick": 0.4,
			"push": Vector2.from_angle(a + PI / 2.0) * 7.5, "hub": middle, "kind": "slide"})
	land.add_solid({"at": middle + Vector2(-0.7, -3.1), "turn": 0.0, "half": Vector2(0.8, 0.9), "low": base + 5.9, "top": base + 6.2, "kind": "balcony"})
	land.lifts.append({"at": middle + Vector2(-2.75, 0), "base": base, "to": Vector3(middle.x + 0.5, base + 6.25, middle.y - 3.1)})


const CHUTE := 3.1


static func about(kind: String) -> Dictionary:
	return KINDS[kind] if KINDS.has(kind) else FloeArena.KINDS.get(kind, {"parts": [[0.0, 0.0, 0.3, 0.0, 0.6]]})


static func put(land: FloeLand, out_: Array[Dictionary], kind: String, at: Vector2, turn: float, base: float, size := 1.0) -> void:
	var numbers := PackedInt32Array()
	for part: Array in about(kind).parts:
		numbers.append(land.solids.size())
		# a turn round y of the model is a turn the other way on the map, where y goes down
		var middle := at + (Vector2(part[0], part[1]) * size).rotated(-turn)
		if part.size() == 5:
			land.add_solid({"at": middle, "r": float(part[2]) * size, "low": base + float(part[3]) * size, "top": base + float(part[4]) * size, "kind": kind})
		else:
			land.add_solid({"at": middle, "turn": -turn, "half": Vector2(part[2], part[3]) * size, "low": base + float(part[4]) * size, "top": base + float(part[5]) * size, "kind": kind})
			if part.size() > 6:
				land.solids[-1].lean = float(part[6])
			if part.size() > 7:
				land.solids[-1].thick = float(part[7]) * size
			if about(kind).has("push"):
				land.solids[-1].push = Vector2.RIGHT.rotated(-turn) * float(about(kind).push)
	out_.append({"kind": kind, "at": at, "turn": turn, "size": size, "base": base, "solids": numbers})
