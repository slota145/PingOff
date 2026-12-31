class_name HugsField
extends RefCounted
## What stands where on the endless ground of the hug game. No pictures here (they are in hugs_land.gd). The ground is cut into squares; what lies in one is always
## the same for the same land and seed. x = to the right, y = towards the player (z of the scene).

const LANDS: Array[String] = ["meadow", "fair", "candy", "beach", "room", "moon"]
## Metres of one square, metres round the start where nothing stands.
const CELL := 14.0
const START := 7.0
## Between two things the way is this wide or there is none.
const GAP := 2.5
const SHUT := 0.55
## The widest one push_out() looks after; giants walk over everything.
const WIDEST := 1.2
const BUCKET := 3.5

## rounds: circles that stop the penguin (x, z, r), none = it walks over it. tall: metres; wide: how far the picture reaches. face: how much it may be turned
## away from the player (radians; PI = any way).
const KINDS: Dictionary[String, Dictionary] = {
	"meadow_tree": {"rounds": [Vector3(0, 0, 0.6)], "tall": 3.7, "wide": 1.4, "face": PI},
	"meadow_tree_small": {"rounds": [Vector3(0, 0, 0.45)], "tall": 2.5, "wide": 0.95, "face": PI},
	"meadow_fence": {"rounds": [Vector3(-1.4, 0, 0.35), Vector3(-0.7, 0, 0.35), Vector3(0, 0, 0.35), Vector3(0.7, 0, 0.35), Vector3(1.4, 0, 0.35)], "tall": 0.9, "wide": 1.8, "face": 0.0},
	"meadow_rock": {"rounds": [Vector3(0, 0, 0.8), Vector3(0.95, 0.4, 0.4)], "tall": 0.8, "wide": 1.4, "face": 0.6},
	"meadow_stone": {"rounds": [], "tall": 0.25, "wide": 0.4, "face": PI},
	"meadow_hump": {"rounds": [], "tall": 0.12, "wide": 1.1, "face": PI},
	"meadow_pond": {"rounds": [], "tall": 0.0, "wide": 3.4, "face": PI},
	"fair_tree": {"rounds": [Vector3(0, 0, 0.6)], "tall": 3.5, "wide": 1.3, "face": PI},
	"fair_stall_red": {"rounds": [Vector3(-0.75, 0.2, 0.85), Vector3(0, 0.2, 0.95), Vector3(0.75, 0.2, 0.85)], "tall": 2.5, "wide": 1.7, "face": 0.22},
	"fair_stall_blue": {"rounds": [Vector3(-0.75, 0.2, 0.85), Vector3(0, 0.2, 0.95), Vector3(0.75, 0.2, 0.85)], "tall": 2.5, "wide": 1.7, "face": 0.22},
	"fair_stall_wood": {"rounds": [Vector3(-0.75, 0.2, 0.85), Vector3(0, 0.2, 0.95), Vector3(0.75, 0.2, 0.85)], "tall": 2.45, "wide": 1.7, "face": 0.22},
	"fair_lamps": {"rounds": [Vector3(-2.5, 0, 0.22), Vector3(2.5, 0, 0.22)], "tall": 1.0, "wide": 2.9, "face": 0.12},
	"fair_carousel": {"rounds": [Vector3(0, 0, 2.2)], "tall": 3.4, "wide": 2.3, "face": PI},
	"fair_board": {"rounds": [Vector3(0, 0, 0.35)], "tall": 0.95, "wide": 0.4, "face": 0.3},
	"fair_crate": {"rounds": [Vector3(0, 0, 0.4)], "tall": 0.55, "wide": 0.4, "face": 0.5},
	"candy_lolly_red": {"rounds": [Vector3(0, 0, 0.4)], "tall": 3.3, "wide": 1.2, "face": 0.4},
	"candy_lolly_blue": {"rounds": [Vector3(0, 0, 0.4)], "tall": 2.7, "wide": 1.0, "face": 0.4},
	"candy_lolly_green": {"rounds": [Vector3(0, 0, 0.4)], "tall": 3.1, "wide": 1.15, "face": 0.4},
	"candy_lolly_yellow": {"rounds": [Vector3(0, 0, 0.35)], "tall": 2.3, "wide": 0.9, "face": 0.4},
	"candy_gums": {"rounds": [Vector3(0, 0, 0.62), Vector3(1.02, 0.32, 0.54), Vector3(0.35, -0.85, 0.5)], "tall": 0.95, "wide": 1.6, "face": PI},
	"candy_gums_2": {"rounds": [Vector3(0, 0, 0.58), Vector3(-0.92, 0.35, 0.48)], "tall": 0.9, "wide": 1.4, "face": PI},
	"candy_drop_red": {"rounds": [], "tall": 0.1, "wide": 0.2, "face": PI},
	"candy_drop_blue": {"rounds": [], "tall": 0.1, "wide": 0.2, "face": PI},
	"candy_drop_yellow": {"rounds": [], "tall": 0.1, "wide": 0.2, "face": PI},
	"candy_mint": {"rounds": [], "tall": 0.2, "wide": 0.4, "face": PI},
	"candy_fence": {"rounds": [Vector3(-1.4, 0, 0.35), Vector3(-0.7, 0, 0.35), Vector3(0, 0, 0.35), Vector3(0.7, 0, 0.35), Vector3(1.4, 0, 0.35)], "tall": 1.0, "wide": 1.8, "face": 0.0},
	"candy_cane": {"rounds": [Vector3(-0.3, 0, 0.35)], "tall": 2.4, "wide": 0.7, "face": 0.5},
	"candy_pond": {"rounds": [], "tall": 0.0, "wide": 3.6, "face": 0.5},
	"beach_palm": {"rounds": [Vector3(0, 0, 0.45)], "tall": 4.2, "wide": 2.0, "face": PI},
	"beach_castle": {"rounds": [Vector3(0, 0, 1.15), Vector3(-0.85, 0.6, 0.45), Vector3(0.85, 0.6, 0.45), Vector3(-0.8, -0.6, 0.45), Vector3(0.8, -0.6, 0.45)], "tall": 2.3, "wide": 1.7, "face": 0.3},
	"beach_chairs": {"rounds": [Vector3(-0.55, 0.1, 0.6), Vector3(0.55, -0.1, 0.6)], "tall": 0.85, "wide": 1.1, "face": 0.4},
	"beach_umbrella": {"rounds": [Vector3(0, 0, 0.3)], "tall": 2.1, "wide": 1.25, "face": 0.4},
	"beach_rock": {"rounds": [Vector3(0, 0, 0.8), Vector3(1.0, 0.4, 0.42)], "tall": 0.7, "wide": 1.4, "face": 0.6},
	"beach_shell": {"rounds": [], "tall": 0.1, "wide": 0.3, "face": PI},
	"beach_shell_2": {"rounds": [], "tall": 0.1, "wide": 0.3, "face": PI},
	"beach_star": {"rounds": [], "tall": 0.1, "wide": 0.3, "face": PI},
	"beach_grass": {"rounds": [], "tall": 0.6, "wide": 1.0, "face": PI},
	"beach_pool": {"rounds": [], "tall": 0.0, "wide": 3.8, "face": PI},
	"room_house": {"rounds": [Vector3(-0.4, 0, 0.6), Vector3(0.4, 0, 0.6), Vector3(1.38, 0.35, 0.62)], "tall": 1.85, "wide": 1.8, "face": 0.4},
	"room_tower": {"rounds": [Vector3(0, 0, 0.75), Vector3(-1.1, 0.45, 0.48)], "tall": 2.0, "wide": 1.5, "face": 0.4},
	"room_curve": {"rounds": [Vector3(-0.45, 0.1, 0.55), Vector3(0.35, 0.1, 0.5), Vector3(-0.45, -0.8, 0.58)], "tall": 1.05, "wide": 1.3, "face": 0.4},
	"room_brick": {"rounds": [Vector3(0, 0, 0.85)], "tall": 1.2, "wide": 1.0, "face": 0.6},
	"room_crayon_orange": {"rounds": [Vector3(-0.9, 0, 0.32), Vector3(-0.3, 0, 0.32), Vector3(0.3, 0, 0.32), Vector3(0.9, 0, 0.32)], "tall": 0.48, "wide": 1.2, "face": PI},
	"room_crayon_green": {"rounds": [Vector3(-0.9, 0, 0.32), Vector3(-0.3, 0, 0.32), Vector3(0.3, 0, 0.32), Vector3(0.9, 0, 0.32)], "tall": 0.48, "wide": 1.2, "face": PI},
	"room_crayon_pink": {"rounds": [Vector3(-0.9, 0, 0.32), Vector3(-0.3, 0, 0.32), Vector3(0.3, 0, 0.32), Vector3(0.9, 0, 0.32)], "tall": 0.48, "wide": 1.2, "face": PI},
	"room_train": {"rounds": [Vector3(-3.0, 0, 0.75), Vector3(-2.2, 0, 0.75), Vector3(-1.3, 0, 0.75), Vector3(-0.4, 0, 0.75), Vector3(0.5, 0, 0.75), Vector3(1.4, 0, 0.75), Vector3(2.2, 0, 0.75), Vector3(2.9, 0, 0.75)], "tall": 1.7, "wide": 3.6, "face": 0.0},
	"room_ball": {"rounds": [Vector3(0, 0, 0.42)], "tall": 0.84, "wide": 0.45, "face": PI},
	"room_block_blue": {"rounds": [Vector3(0, 0, 0.3)], "tall": 0.46, "wide": 0.35, "face": PI},
	"room_block_yellow": {"rounds": [Vector3(0, 0, 0.3)], "tall": 0.46, "wide": 0.35, "face": PI},
	"moon_crater": {"rounds": [Vector3(0, 0, 1.75)], "tall": 0.4, "wide": 2.2, "face": PI},
	"moon_dent": {"rounds": [], "tall": 0.04, "wide": 0.9, "face": PI},
	"moon_rock": {"rounds": [Vector3(0, 0, 0.75), Vector3(0.95, 0.4, 0.36)], "tall": 0.65, "wide": 1.3, "face": PI},
	"moon_stone": {"rounds": [], "tall": 0.2, "wide": 0.25, "face": PI},
	"moon_rocket": {"rounds": [Vector3(0, 0, 1.4)], "tall": 3.6, "wide": 1.5, "face": 0.5},
	"moon_crystal_blue": {"rounds": [Vector3(0, 0, 0.6)], "tall": 1.7, "wide": 0.8, "face": PI},
	"moon_crystal_purple": {"rounds": [Vector3(0, 0, 0.6), Vector3(-0.65, 0.35, 0.4)], "tall": 1.7, "wide": 1.0, "face": PI},
}

## Little arrangements for one square: [thing, x, z, turn], everything within 5.4 m of its middle. Half of them come mirrored.
const PLACES: Dictionary[String, Array] = {
	"meadow": [
		[["meadow_tree", -3.6, -3.4, 0.0], ["meadow_tree_small", -2.2, -2.7, 1.0], ["meadow_rock", 3.4, 3.2, 0.0]],
		[["meadow_fence", -2.4, -3.6, 0.12], ["meadow_fence", 0.7, -3.6, -0.12], ["meadow_tree", -4.7, -3.4, 0.0], ["meadow_hump", 2.0, 3.4, 0.0]],
		[["meadow_pond", 0.4, -0.6, 0.0], ["meadow_rock", 4.0, -3.2, 0.0], ["meadow_tree_small", -4.4, -3.8, 0.0], ["meadow_fence", -2.6, 4.6, 0.0]],
		[["meadow_tree", 3.8, -3.2, 0.0], ["meadow_tree", 2.6, -4.3, 2.0], ["meadow_fence", -3.6, 2.0, 1.2], ["meadow_hump", -1.0, -1.4, 0.0]],
		[["meadow_tree_small", -3.8, 2.8, 0.0], ["meadow_hump", 0.6, -0.6, 0.0], ["meadow_fence", 2.9, -3.4, -0.15]],
		[["meadow_rock", -3.4, -2.8, 0.3], ["meadow_hump", -0.4, 1.4, 0.0], ["meadow_tree", 4.2, 3.2, 0.0], ["meadow_tree_small", 3.0, 4.0, 0.0]],
	],
	"fair": [
		[["fair_stall_red", -3.2, -3.4, 0.15], ["fair_lamps", 1.4, -3.8, 0.0], ["fair_crate", -5.1, -3.0, 0.2], ["fair_tree", 4.4, 3.6, 0.0]],
		[["fair_carousel", 0.0, -1.6, 0.0], ["fair_board", 4.4, 2.6, -0.2], ["fair_tree", -4.6, 3.4, 0.0]],
		[["fair_stall_wood", 3.0, -3.3, -0.15], ["fair_tree", -3.8, -3.6, 0.0], ["fair_board", 1.1, -2.6, 0.2]],
		[["fair_lamps", 0.0, 2.9, 0.0], ["fair_tree", -4.2, -3.6, 0.0], ["fair_tree", -2.9, -4.4, 1.0]],
		[["fair_stall_blue", -3.0, -3.0, 0.1], ["fair_tree", 4.4, -3.6, 0.0], ["meadow_hump", 0.6, 1.4, 0.0], ["fair_crate", 3.6, 3.4, 0.0]],
		[["fair_tree", 4.4, 3.4, 0.0], ["meadow_hump", -0.6, 0.0, 0.0], ["fair_stall_red", -3.2, 3.0, 0.1], ["fair_board", 3.2, -3.4, -0.1]],
	],
	"candy": [
		[["candy_lolly_red", -3.4, -3.4, 0.2], ["candy_lolly_blue", -2.2, -3.8, -0.1], ["candy_gums", 3.0, 2.6, 0.0], ["candy_mint", 0.4, 0.8, 0.0]],
		[["candy_pond", 0.2, -0.4, 0.0], ["candy_gums_2", 4.1, -3.8, 0.0]],
		[["candy_fence", -2.0, -3.6, 0.1], ["candy_fence", 1.1, -3.6, -0.1], ["candy_cane", 3.4, -3.8, 0.0], ["candy_gums_2", -4.1, -3.2, 0.0]],
		[["candy_lolly_green", 3.6, -3.0, -0.2], ["candy_lolly_yellow", 2.5, -3.6, 0.2], ["candy_cane", -3.6, 2.6, 0.0], ["candy_mint", -1.0, -1.6, 0.0]],
		[["candy_gums", -3.4, -3.0, 0.0], ["candy_mint", 0.6, 1.0, 0.0], ["candy_lolly_red", 4.0, 2.8, 0.0], ["candy_lolly_yellow", 2.9, 3.4, 0.0]],
		[["candy_lolly_yellow", -3.8, 2.4, 0.0], ["candy_lolly_blue", 3.8, -3.4, 0.0], ["candy_gums_2", 3.6, 3.4, 0.0], ["candy_mint", 0.0, -1.2, 0.0]],
	],
	"beach": [
		[["beach_palm", -3.8, -3.4, 0.0], ["beach_chairs", 2.8, -3.2, 0.0], ["beach_umbrella", 4.1, -3.9, 0.0], ["beach_grass", -2.4, -4.2, 0.0]],
		[["beach_castle", 2.8, -2.8, 0.0], ["beach_shell", -1.4, 1.8, 0.0], ["beach_palm", -4.4, 3.4, 0.0]],
		[["beach_pool", 0.2, -0.4, 0.0], ["beach_rock", -4.4, -3.9, 0.0]],
		[["beach_palm", 3.8, -3.4, 0.0], ["beach_palm", 2.7, -4.2, 2.4], ["beach_rock", -3.4, 2.4, 0.0], ["beach_shell_2", -0.8, -1.4, 0.0]],
		[["beach_chairs", -3.2, 1.8, 0.2], ["beach_umbrella", -4.5, 1.2, 0.0], ["beach_star", 1.0, -0.8, 0.0], ["beach_palm", 4.2, -3.6, 0.0]],
		[["beach_rock", 3.2, -2.6, 0.0], ["beach_grass", 4.4, -3.6, 0.0], ["beach_shell", -0.8, 0.8, 0.0], ["beach_castle", -3.0, 2.6, 0.0]],
	],
	"room": [
		[["room_house", -3.4, -3.2, 0.2], ["room_crayon_orange", 2.8, 2.4, 0.5]],
		[["room_train", 0.0, -3.4, 0.0], ["room_ball", 3.0, 2.8, 0.0]],
		[["room_tower", 3.4, -3.0, -0.2], ["room_crayon_green", -3.2, -2.6, -0.5], ["room_crayon_pink", -3.3, -1.7, -0.3]],
		[["room_brick", -3.4, -2.8, 0.3], ["room_curve", 3.4, 3.0, 0.0], ["room_crayon_green", 3.0, -3.4, 0.4]],
		[["room_crayon_pink", 2.4, -2.6, 0.9], ["room_block_blue", -2.8, 1.6, 0.0], ["room_block_yellow", -3.4, 2.0, 0.7], ["room_tower", -3.0, -3.4, 0.0]],
		[["room_brick", 3.6, 3.0, 0.0], ["room_ball", -3.0, -2.8, 0.0], ["room_house", 2.2, -3.6, 0.0]],
	],
	"moon": [
		[["moon_crater", -2.8, -2.8, 0.0], ["moon_rock", 3.6, 2.8, 0.0], ["moon_dent", 1.6, -0.8, 0.0]],
		[["moon_rocket", 2.8, -2.6, -0.2], ["moon_crystal_purple", -3.4, 1.8, 0.0]],
		[["moon_crystal_blue", 3.6, -3.2, 0.0], ["moon_dent", -1.8, 1.0, 0.0], ["moon_rock", -3.6, -3.0, 0.0]],
		[["moon_crater", 2.6, 2.2, 0.0], ["moon_crystal_purple", -3.8, -3.2, 0.0]],
		[["moon_dent", -2.4, -2.0, 0.0], ["moon_dent", 2.8, 1.4, 0.0], ["moon_rock", 3.8, -3.4, 1.0]],
		[["moon_crystal_blue", -3.8, 2.8, 0.0], ["moon_dent", -0.6, -2.0, 0.0], ["moon_rock", 3.8, 2.8, 0.0]],
	],
}

## Small things strewn about: [thing, at most so many in one square].
const BITS: Dictionary[String, Array] = {
	"meadow": [["meadow_stone", 2]], "fair": [["meadow_stone", 1]], "candy": [["candy_drop_red", 2], ["candy_drop_blue", 2], ["candy_drop_yellow", 2]],
	"beach": [["beach_shell", 1], ["beach_shell_2", 1], ["beach_star", 1]], "room": [], "moon": [["moon_stone", 3]],
}

var land: String
var start_seed: int
var _cells: Dictionary[Vector2i, Array] = {}
var _buckets: Dictionary[Vector2i, PackedVector3Array] = {}
var _rnd := RandomNumberGenerator.new()


func _init(which: String, from_seed: int) -> void:
	land = which if which in LANDS else LANDS[0]
	start_seed = from_seed


## Every kind of thing this land may show.
static func kinds_of(which: String) -> Array[String]:
	var out: Array[String] = []
	for place: Array in PLACES[which]:
		for one: Array in place:
			if not one[0] in out:
				out.append(one[0])
	for bit: Array in BITS[which]:
		if not bit[0] in out:
			out.append(bit[0])
	return out


static func cell_at(at: Vector2) -> Vector2i:
	return Vector2i(floori(at.x / CELL), floori(at.y / CELL))


## The things of a square: {id, at, turn, size, r (0 = one walks over it), rounds (circles in the world: x, z, r)}.
func things(cell: Vector2i) -> Array:
	if _cells.has(cell):
		return _cells[cell]
	var out := []
	_rnd.seed = hash([land, start_seed, cell.x, cell.y])
	var middle := (Vector2(cell) + Vector2(0.5, 0.5)) * CELL
	var places := PLACES[land]
	# neighbours differ: the pattern goes on by steps, luck only shifts it
	var which := posmod(cell.x * 2 + cell.y * 3 + _rnd.randi_range(0, 1) + start_seed, places.size())
	var mirror := -1.0 if _rnd.randf() < 0.5 else 1.0
	for one: Array in places[which]:
		var kind: Dictionary = KINDS[one[0]]
		var turn := float(one[3]) * mirror
		if float(kind.face) >= 3.0:
			turn = _rnd.randf_range(-PI, PI)
		elif kind.face > 0.0:
			turn += _rnd.randf_range(-0.12, 0.12)
		_place(out, one[0], middle + Vector2(float(one[1]) * mirror, one[2]), turn, 1.0)
	for bit: Array in BITS[land]:
		for i in _rnd.randi_range(0, int(bit[1])):
			_place(out, bit[0], middle + Vector2(_rnd.randf_range(-6.0, 6.0), _rnd.randf_range(-6.0, 6.0)), _rnd.randf_range(-PI, PI), _rnd.randf_range(0.75, 1.2))
	_cells[cell] = out
	return out


## Puts it down if it leaves the start free and the ways wide enough.
func _place(out: Array, id: String, at: Vector2, turn: float, size: float) -> void:
	var kind: Dictionary = KINDS[id]
	if at.length() < START + float(kind.wide) * size:
		return
	var rounds := PackedVector3Array()
	var most := 0.0
	for one: Vector3 in kind.rounds:
		var spot := Vector2(one.x * cos(turn) + one.y * sin(turn), -one.x * sin(turn) + one.y * cos(turn)) * size + at
		rounds.append(Vector3(spot.x, spot.y, one.z * size))
		most = maxf(most, Vector2(one.x, one.y).length() * size + one.z * size)
	for other: Dictionary in out:
		if rounds.is_empty() and other.r > 0.0 and at.distance_to(other.at) < float(other.r) + float(kind.wide) * size * 0.6 and float(kind.wide) < 0.5:
			return  # a pebble inside a rock
		var near := INF
		for a in rounds:
			for b: Vector3 in other.rounds:
				near = minf(near, Vector2(a.x - b.x, a.y - b.y).length() - a.z - b.z)
		if near > SHUT and near < GAP:
			return
	out.append({"id": id, "at": at, "turn": turn, "size": size, "r": most, "rounds": rounds})


## The circles near a place, ready to be asked thousands of times.
func _near(at: Vector2) -> PackedVector3Array:
	var key := Vector2i(floori(at.x / BUCKET), floori(at.y / BUCKET))
	if _buckets.has(key):
		return _buckets[key]
	var out := PackedVector3Array()
	var box := Rect2(Vector2(key) * BUCKET, Vector2(BUCKET, BUCKET)).grow(WIDEST)
	var from := cell_at(box.position)
	var to := cell_at(box.end)
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			for thing: Dictionary in things(Vector2i(x, y)):
				for one: Vector3 in thing.rounds:
					var spot := Vector2(one.x, one.y)
					if spot.distance_to(spot.clamp(box.position, box.end)) < one.z:
						out.append(one)
	_buckets[key] = out
	return out


## Where somebody with radius r (at most WIDEST) really stands: beside the things, not inside them.
func push_out(at: Vector2, r: float) -> Vector2:
	var near := _near(at)
	if near.is_empty():
		return at
	for i in 4:
		var moved := false
		for one in near:
			var x := at.x - one.x
			var y := at.y - one.y
			var far := one.z + r
			var d := x * x + y * y
			if d >= far * far:
				continue
			moved = true
			if d < 0.0001:
				at = Vector2(one.x, one.y + far + 0.001)
				continue
			d = (far + 0.001) / sqrt(d)
			at = Vector2(one.x + x * d, one.y + y * d)
		if not moved:
			break
	return at


## Is there room for somebody with radius r?
func is_free(at: Vector2, r: float) -> bool:
	for one in _near(at):
		var far := one.z + r
		if (at.x - one.x) * (at.x - one.x) + (at.y - one.y) * (at.y - one.y) < far * far:
			return false
	return true
