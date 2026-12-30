class_name SitePlans
extends RefCounted
## The old houses (docs/references/site_houses.jpg): floors of letters, from the ground up; the first row of a floor is the back, letters go from left to right.
## Every letter is a block of 1.6 m. The game turns walls outwards by itself.

const CELL := 1.6
## letter: model, how many knocks it takes.
const PIECES: Dictionary[String, Array] = {
	"k": ["b_plank", 1], "q": ["b_plankteal", 1], "D": ["b_plankdoor", 1], "K": ["b_plankwindow", 1], "v": ["b_woodslope", 1],
	"b": ["b_brick", 2], "e": ["b_brickedge", 2], "E": ["b_brickdoor", 2], "B": ["b_brickwindow", 2], "r": ["b_slope", 1], "c": ["b_chimney", 1],
	"p": ["b_plain", 2], "w": ["b_window", 2], "x": ["b_boarded", 2], "d": ["b_door", 2], "o": ["b_balcony", 2], "f": ["b_flatside", 2], "u": ["b_flatcorner", 2], "z": ["b_flatmid", 2], "h": ["b_hut", 1],
	"g": ["b_brickgate", 2], "j": ["b_bars", 2], "S": ["b_saw", 1], "m": ["b_stackred", 2], "M": ["b_stackcream", 2], "Q": ["b_stacktop", 1],
	"l": ["b_leg", 2], "y": ["b_deck", 2], "t": ["b_tank", 2], "n": ["b_cone", 1],
	"i": ["b_ice", 1], "I": ["b_icewindow", 1], "A": ["b_icedoor", 1], "T": ["b_icetop", 1], "F": ["b_flag", 1],
}
const SLOPES := "rv"
const QUARTERS := "tnul"
const STRAIGHT := "SFchmMQy"
## A second coat of paint for houses that come again.
const COATS: Array[String] = ["#ffffff", "#dfe9ff", "#fff0d2", "#e6ffe6"]
const HOUSES: Dictionary[String, Array] = {
	"shed": [["kKk", "kDq"], ["qkk", "kkq"], ["vvv", "vvv"]],
	"brick": [["eBBe", "b  b", "B  B", "eEbe"], ["ebbe", "B  b", "b  B", "eBBe"], ["rrrr", "b  b", "b  b", "rrrr"], ["    ", "rrrr", "rrrr", "    "], ["    ", "   c", "    ", "    "]],
	"flats": [["wxw", "x p", "xdw"], ["pwx", "w x", "opw"], ["wpw", "x w", "wop"], ["xwp", "w x", "pwo"], ["pwx", "x w", "oxw"], ["ufu", "fzf", "ufu"], ["   ", " h ", "   "]],
	"works": [["bjbmm", "j   j", "b   b", "ejgge"], ["ebbMM", "b   j", "j   b", "ebjbe"], ["SSSmm", "SSSSS", "SSSSS", "SSSSS"], ["   MM"], ["   Qm"], ["    Q"]],
	"water": [["ll", "ll"], ["ll", "ll"], ["yy", "yy"], ["tt", "tt"], ["tt", "tt"], ["nn", "nn"]],
	"castle": [["iii", "i i", "iAi"], ["iIi", "I I", "iii"], ["iii", "i i", "iIi"], ["iIi", "I I", "iii"], ["TTT", "TiT", "TTT"], ["   ", " F ", "   "]],
}
## Which houses stand on a site: easy ones first, then all in turn.
const ORDER: Array = [["shed", "brick", "water"], ["castle", "shed", "flats"], ["works", "water", "brick"], ["flats", "castle", "works"], ["water", "flats", "castle"], ["brick", "works", "shed"]]
## Everything the player may choose from (docs/references/site_town_*.jpg).
const TOWN: Array[String] = ["t_pizza", "t_cupcake", "t_icecream", "t_toys", "t_fire", "t_castle", "t_lighthouse", "t_windmill", "t_rocket", "t_wheel", "t_aquarium", "t_treehouse", "t_stars", "t_museum", "t_flats", "t_play", "t_pool", "t_fountain"]
## The fourth old house of a site.
const AGAIN: Array[String] = ["water", "castle", "flats", "shed", "works", "brick"]


const STUFF := "b_stuff"
static var _breaks: Dictionary = {}


## The new buildings, cut into blocks (tools/blender/site_break.py). Their pieces are called c_<house>/<cell>.
static func breaks(id: String) -> Dictionary:
	if _breaks.is_empty():
		_breaks = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/site/breaks.json"))
	return _breaks[id]


## All models of blocks of the old houses.
static func models() -> Array[String]:
	var out: Array[String] = [STUFF]
	for letter: String in PIECES:
		if letter == "o":
			for i in 4:
				out.append(PIECES[letter][0] + str(i))
		elif not PIECES[letter][0] in out:
			out.append(PIECES[letter][0])
	return out


static func size_of(id: String) -> Vector3i:
	if not HOUSES.has(id):
		var size: Array = breaks(id).size
		return Vector3i(size[0], size[1], size[2])
	var floors: Array = HOUSES[id]
	return Vector3i((floors[0][0] as String).length(), floors.size(), (floors[0] as Array).size())


## All blocks of a house: [{cell, piece, hard, tint, color (of its crumbs; only new houses), turn (quarters round the vertical), at (from the middle of the house on the ground)}].
static func blocks(id: String, coat := 0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not HOUSES.has(id):
		var some: Dictionary = breaks(id).blocks
		for name_: String in some:
			var cell := name_.split("_")
			var one: Array = some[name_]
			if one.size() > 4:  # the very middle: bricks in the colour of the house
				out.append({"cell": Vector3i(int(cell[0]), int(cell[1]), int(cell[2])), "piece": STUFF, "hard": 2, "tint": Color(str(one[3])),
					"color": Color(str(one[3])), "turn": 0, "at": Vector3(one[0], one[1], one[2])})
				continue
			out.append({"cell": Vector3i(int(cell[0]), int(cell[1]), int(cell[2])), "piece": "c_%s/%s" % [id.trim_prefix("t_"), name_], "hard": 2, "tint": Color.WHITE,
				"color": Color(str(one[3])), "turn": 0, "at": Vector3(one[0], one[1], one[2])})
		return out
	var size := size_of(id)
	var balcony := coat
	for y in size.y:
		var rows: Array = HOUSES[id][y]
		for z in rows.size():
			var row: String = rows[z]
			for x in row.length():
				var letter := row[x]
				if letter == " ":
					continue
				var turn := 0
				if letter in QUARTERS:  # back left, back right, front left, front right
					turn = [[2, 1], [3, 0]][int(z > 0)][int(x > 0)]
				elif letter in SLOPES:
					turn = 2 if z * 2 < size.z - 1 else 0
				elif letter in STRAIGHT:
					turn = 0
				elif z == size.z - 1:
					turn = 0
				elif z == 0:
					turn = 2
				elif x == 0:
					turn = 3
				elif x == size.x - 1:
					turn = 1
				var tint := Color(COATS[coat % COATS.size()])
				var piece: String = PIECES[letter][0]
				if letter == "o":  # yellow, teal, red and blue ones
					piece += str(balcony % 4)
					balcony += 1
				out.append({"cell": Vector3i(x, y, z), "piece": piece, "hard": PIECES[letter][1], "tint": tint, "turn": turn,
					"at": Vector3((x - (size.x - 1) * 0.5) * CELL, (y + 0.5) * CELL - (0.75 if letter == "c" else 0.0), (z - (size.z - 1) * 0.5) * CELL)})
	return out
