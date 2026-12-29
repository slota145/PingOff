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

## The second roads are wider: half of the width, and the length of their mouths.
const WAY_HALF := 5.4
const WAY_ZONE := 44

## points: x, z, height. Along the lap (0..1000 = once round): ramps, cubes (a row of presents across the road), strips (and their side).
## cut: a shortcut {from, to: samples of the lap, side: 1 leaves to the right, -1 to the left, high: heights between the two ends (none = a soft slope),
##   push: how strongly it keeps its way at the ends (0.36); along the shortcut itself, 0..1: ramps, strips (and their side), coins}.
## ways: second roads that take as long as the main road beside them (WAYS below).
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
		"movers": [["robot", 245], ["train", 488]],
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
		"ramps": [260, 713], "cubes": [90, 330, 610, 850], "strips": [[50, 0], [230, 0], [450, 0], [660, 3], [820, 0]],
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
	# --- the land of sweets ---
	# round the lake of milk; the shortcut: over the cookies that swim in it
	"milk": {
		"points": [[0, 86, 0], [46, 87, 0], [84, 72, 1], [92, 38, 2], [66, 10, 2], [66, -20, 1], [92, -46, 0], [84, -82, 0], [44, -98, 1], [2, -86, 2], [-38, -98, 2], [-80, -84, 1], [-92, -48, 0], [-64, -20, 0], [-66, 10, 1], [-94, 36, 1], [-90, 68, 0], [-48, 86, 0]],
		"ramps": [420, 846], "cubes": [120, 300, 560, 800], "strips": [[55, 0], [250, 0], [470, 3], [640, 0], [900, 0]],
		"movers": [["jelly", 575, 715], ["donut", 775]],
		"cut": {"from": 225, "to": 458, "side": -1, "high": [], "ramps": [], "strips": [[0.32, 0], [0.7, 0]], "coins": [0.42, 0.58]},
	},
	# an eight round the chocolate fountain, a belt of sour candy as a bridge, through the giant doughnut; the shortcut: behind the falling chocolate
	"choco": {
		"points": [[0, 92, 0], [46, 93, 0], [84, 76, 1], [84, 42, 4], [52, 18, 7], [8, 0, 8], [-40, -14, 6], [-76, -42, 3], [-76, -82, 1], [-40, -110, 0], [10, -114, 0], [56, -104, 0], [84, -74, 0], [74, -36, 0], [38, -14, 0], [2, 4, 0], [-38, 20, 0], [-78, 36, 0], [-88, 70, 0], [-46, 91, 0]],
		"ramps": [130, 445], "cubes": [100, 260, 560, 860], "strips": [[50, 0], [235, 0], [400, 0], [500, 4], [500, -4], [640, 0], [800, 0]],
		"lifted": [[232, 294]],
		"movers": [["donut", 525], ["ginger", 1035]],
		"cut": {"from": 330, "to": 610, "side": 1, "high": [], "ramps": [], "strips": [[0.35, 0], [0.7, 0]], "coins": [0.5]},
	},
	# up the layers of a cake, round the birthday cake with its candles and down through the sponge; the shortcut: right through the cake
	"cake": {
		"points": [[0, 96, 0], [46, 97, 0], [86, 82, 0], [90, 48, 2], [54, 28, 4], [8, 30, 6], [-36, 20, 8], [-42, -12, 10], [-4, -26, 12], [42, -24, 13], [80, -42, 14], [82, -82, 14], [46, -106, 14], [0, -110, 14], [-46, -104, 13], [-84, -80, 11], [-94, -42, 9], [-86, -4, 6], [-94, 34, 3], [-90, 72, 1], [-48, 94, 0]],
		"ramps": [235, 640], "cubes": [90, 290, 480, 760], "strips": [[50, 0], [200, 0], [350, 0], [530, 0], [840, 4], [840, -4]],
		"movers": [["ginger", 1030], ["jelly", 470, 590]],
		"cut": {"from": 392, "to": 632, "side": -1, "high": [], "ramps": [], "strips": [[0.3, 0], [0.7, 0]], "coins": [0.5]},
	},
	# --- the land under the sea ---
	# round the lagoon of the coral reef; the shortcut: over the lagoon between the great clams with their pearls
	"reef": {
		"points": [[0, 92, 0], [44, 93, 0], [80, 78, 0], [92, 44, 1], [74, 12, 2], [52, -14, 3], [60, -50, 4], [88, -76, 4], [80, -112, 3], [42, -122, 2], [6, -104, 2], [-34, -114, 1], [-74, -104, 0], [-90, -70, 0], [-68, -36, 0], [-72, -2, 1], [-96, 30, 1], [-90, 68, 0], [-48, 90, 0]],
		"ramps": [760, 930], "cubes": [120, 260, 560, 820], "strips": [[45, 0], [215, 0], [420, 0], [620, 3], [880, 0]],
		"movers": [["crab", 235], ["puffer", 560]],
		"cut": {"from": 285, "to": 478, "side": -1, "high": [], "ramps": [], "strips": [[0.32, 0], [0.7, 0]], "coins": [0.42, 0.58]},
	},
	# round the sand where the pirate ship lies; the shortcut: through its hull
	"wreck": {
		"points": [[0, 98, 0], [46, 99, 0], [86, 84, 0], [100, 48, 1], [82, 14, 2], [44, 0, 3], [32, -32, 4], [58, -62, 4], [94, -84, 3], [90, -120, 2], [52, -136, 1], [10, -122, 0], [-24, -98, 0], [-62, -108, 1], [-96, -86, 2], [-94, -46, 2], [-60, -22, 1], [-50, 12, 0], [-82, 38, 0], [-94, 74, 0], [-50, 97, 0]],
		"ramps": [340, 560], "cubes": [120, 310, 480, 800], "strips": [[40, 0], [245, 0], [400, 0], [590, 4], [590, -4], [900, 0]],
		"movers": [["octo", 455], ["crab", 830]],
		"cut": {"from": 55, "to": 235, "side": -1, "high": [], "ramps": [], "strips": [[0.32, 0], [0.7, 0]], "coins": [0.5]},
	},
	# up the terraces of the sunken city, past the ruins and down by the tower of shells; the shortcut: through the castle of pearls
	"atlantis": {
		"points": [[0, 104, 0], [50, 105, 0], [94, 92, 0], [110, 54, 1], [90, 16, 3], [48, 8, 5], [6, 18, 7], [-34, 12, 9], [-50, -18, 11], [-26, -46, 12], [18, -46, 13], [62, -46, 14], [98, -64, 14], [102, -104, 13], [66, -128, 12], [22, -126, 11], [-20, -112, 10], [-62, -124, 8], [-100, -106, 6], [-108, -62, 4], [-94, -18, 3], [-106, 28, 2], [-102, 74, 1], [-54, 101, 0]],
		"ramps": [400, 835], "cubes": [90, 300, 470, 760], "strips": [[45, 0], [180, 0], [350, 0], [560, 0], [830, 4], [830, -4]],
		"movers": [["puffer", 880], ["octo", 460]],
		"cut": {"from": 60, "to": 300, "side": -1, "high": [], "ramps": [], "strips": [[0.3, 0], [0.7, 0]], "coins": [0.5]},
	},
	# --- the merry castle of the ghosts ---
	# round the garden of pumpkins with its maze and its laughing tree; the shortcut: over the old bridge and the pond
	"pumpkins": {
		"points": [[0, 96, 0], [42, 98, 0], [82, 88, 0], [102, 56, 0], [90, 22, 1], [64, -6, 2], [66, -42, 3], [96, -66, 3], [98, -102, 2], [66, -126, 2], [24, -124, 3], [-16, -110, 3], [-54, -122, 2], [-92, -106, 1], [-98, -68, 0], [-72, -38, 0], [-66, -4, 0], [-92, 24, 1], [-106, 60, 1], [-82, 90, 0], [-42, 96, 0]],
		"ramps": [271, 869], "cubes": [119, 327, 581, 830], "strips": [[41, 0], [256, 0], [363, 0], [601, 3], [933, 0]],
		"movers": [["jack", 577], ["spook", 822]],
		"cut": {"from": 60, "to": 250, "side": -1, "high": [], "ramps": [], "strips": [[0.32, 0], [0.7, 0]], "coins": [0.5]},
	},
	# through the rooms of the castle, up to the great hall and down again; the shortcut: up the red carpet
	"hall": {
		"points": [[0, 104, 0], [46, 105, 0], [88, 92, 0], [104, 56, 0], [84, 20, 2], [50, -4, 4], [48, -40, 6], [80, -62, 6], [104, -94, 6], [86, -130, 6], [44, -142, 6], [0, -143, 6], [-44, -142, 6], [-86, -130, 6], [-104, -94, 6], [-80, -62, 6], [-48, -40, 5], [-50, -4, 3], [-84, 20, 1], [-104, 56, 0], [-88, 92, 0], [-46, 105, 0]],
		"ramps": [264, 824], "cubes": [115, 264, 520, 736], "strips": [[37, 0], [251, 0], [467, 0], [715, 4], [715, -4], [930, 0]],
		"movers": [["knight", 565], ["spook", 880]],
		"cut": {"from": 60, "to": 262, "side": -1, "high": [], "ramps": [], "strips": [[0.32, 0], [0.7, 0]], "coins": [0.5]},
	},
	# up over the walls and towers of the castle and down again; the shortcut: over the drawbridge
	"towers": {
		"points": [[0, 108, 0], [48, 109, 0], [94, 98, 1], [116, 62, 3], [100, 24, 5], [58, 10, 6], [16, 16, 7], [-26, 20, 8], [-58, 2, 9], [-54, -34, 10], [-16, -48, 10], [26, -48, 11], [66, -60, 12], [86, -94, 12], [62, -126, 12], [18, -132, 12], [-28, -126, 11], [-72, -134, 10], [-112, -116, 8], [-120, -74, 6], [-100, -34, 5], [-108, 8, 3], [-118, 52, 2], [-98, 92, 1], [-50, 107, 0]],
		"ramps": [440, 836], "cubes": [92, 290, 481, 638], "strips": [[33, 0], [249, 0], [411, 0], [664, 0], [814, 4], [814, -4], [924, 0]],
		"movers": [["jack", 520], ["knight", 1190]],
		"cut": {"from": 70, "to": 320, "side": -1, "high": [], "ramps": [], "strips": [[0.3, 0], [0.7, 0]], "coins": [0.5]},
	},
}


## The second roads of every track. Like a shortcut (from, to, side, ramps, strips, coins), but wider, and it runs beside the main road:
## out: metres between the two middles, up: metres higher than the main road, both between the two mouths. kind: what it leads through or over (tools/blender/kart_ways.py); cubes: rows of three presents, 0..1 along it;
## quick: how much quicker everybody is on it, so that both ways take the same
## time (forwards and the other way round): tools/kart/ways_balance.gd measures it.
const WAYS: Dictionary[String, Array] = {
	"town": [
		{"kind": "jump", "from": 262, "to": 400, "side": 1, "out": [24, 24], "up": [3, 3], "ramps": [0.56], "coins": [0.32, 0.72], "strips": [[0.15, 0], [0.85, 0]], "quick": [1.15, 1.29]},
		{"kind": "cave", "from": 410, "to": 574, "side": 1, "out": [24, 28, 24], "up": [0], "cubes": [0.42], "strips": [[0.62, 0]], "quick": [1.04, 1.07]},
	],
	"village": [
		{"kind": "jump", "from": 98, "to": 232, "side": 1, "out": [21, 21], "up": [2.6, 2.6], "ramps": [0.56], "coins": [0.32, 0.72], "strips": [[0.12, 0], [0.35, 0], [0.88, 0]], "quick": [1.3, 1.3]},
		{"kind": "cave", "from": 558, "to": 688, "side": -1, "out": [18, 18], "up": [0], "cubes": [0.42], "strips": [[0.15, 0], [0.85, 0]], "quick": [1.09, 1.3]},
	],
	"mountain": [
		{"kind": "jump", "from": 84, "to": 222, "side": 1, "out": [20, 20], "up": [3, 3], "ramps": [0.56], "coins": [0.32, 0.72], "strips": [[0.12, 0], [0.35, 0], [0.85, 0]], "quick": [1.3, 1.18]},
		{"kind": "cave", "from": 378, "to": 540, "side": -1, "out": [22, 26, 22], "up": [0], "cubes": [0.42], "strips": [[0.62, 0]], "quick": [1.0, 0.88]},
	],
	"carpet": [
		{"kind": "marbles", "from": 335, "to": 515, "side": -1, "out": [28, 34, 34, 28], "up": [2.4, 5.5, 5.5, 2.4], "coins": [0.32, 0.5, 0.68], "quick": [1.03, 1.03]},
		{"kind": "xylophone", "from": 528, "to": 722, "side": -1, "out": [18, 34, 18], "up": [1.2], "cubes": [0.62], "strips": [[0.2, 0], [0.55, 0], [0.8, 0]], "quick": [1.3, 1.18]},
	],
	"room": [
		{"kind": "marbles", "from": 221, "to": 401, "side": -1, "out": [20, 31, 20], "up": [1, 2, 1], "coins": [0.32, 0.5, 0.68], "quick": [0.88, 0.88]},
		{"kind": "xylophone", "from": 407, "to": 560, "side": 1, "out": [22, 22], "up": [1], "cubes": [0.62], "strips": [[0.25, 0], [0.8, 0]], "quick": [1.05, 1.22]},
	],
	"desk": [
		{"kind": "xylophone", "from": 58, "to": 226, "side": 1, "out": [22, 20, 22], "up": [1.2], "cubes": [0.62], "strips": [[0.15, 0], [0.4, 0], [0.8, 0]], "quick": [1.23, 1.25]},
		{"kind": "marbles", "from": 598, "to": 718, "side": -1, "out": [17, 17], "up": [2.4, 2.4], "coins": [0.32, 0.5, 0.68], "strips": [[0.2, 0], [0.8, 0]], "quick": [1.19, 1.16]},
	],
	"falls": [
		{"kind": "bridge", "from": 60, "to": 222, "side": -1, "out": [21, 36, 26], "up": [1.4, 4, 2.2], "coins": [0.32, 0.5, 0.68], "strips": [[0.5, 0]], "quick": [1.05, 1.19]},
		{"kind": "trunk", "from": 470, "to": 628, "side": -1, "out": [19, 27, 19], "up": [0], "cubes": [0.42], "strips": [[0.25, 0], [0.8, 0]], "quick": [1.26, 1.05]},
	],
	"bones": [
		{"kind": "trunk", "from": 98, "to": 236, "side": 1, "out": [20, 20], "up": [0], "cubes": [0.42], "strips": [[0.15, 0], [0.62, 0], [0.85, 0]], "quick": [1.3, 1.27]},
		{"kind": "bridge", "from": 562, "to": 704, "side": -1, "out": [18, 18], "up": [3, 3], "coins": [0.32, 0.5, 0.68], "strips": [[0.2, 0], [0.8, 0]], "quick": [1.01, 1.3]},
	],
	"dino": [
		{"kind": "trunk", "from": 112, "to": 278, "side": 1, "out": [22, 28, 22], "up": [0], "cubes": [0.42], "strips": [[0.6, 0]], "quick": [1.08, 0.96]},
	],
	"moon": [
		{"kind": "glass", "from": 90, "to": 256, "side": 1, "out": [22, 24, 22], "up": [2.4, 4.4, 2.4], "coins": [0.32, 0.5, 0.68], "strips": [[0.2, 0], [0.8, 0]], "quick": [1.13, 1.2]},
		{"kind": "spiral", "from": 530, "to": 718, "side": 1, "out": [24, 30, 24], "up": [2, 3, 2], "cubes": [0.42], "strips": [[0.62, 0]], "quick": [1.09, 1.01]},
	],
	"space": [
		{"kind": "spiral", "from": 94, "to": 232, "side": 1, "out": [20, 20], "up": [0], "cubes": [0.42], "strips": [[0.15, 0], [0.62, 0], [0.85, 0]], "quick": [1.24, 1.19]},
		{"kind": "glass", "from": 568, "to": 732, "side": 1, "out": [22, 26, 22], "up": [2, 3, 2], "coins": [0.32, 0.5, 0.68], "strips": [[0.8, 0]], "quick": [0.92, 1.16]},
	],
	"milk": [
		{"kind": "lollies", "from": 42, "to": 190, "side": 1, "out": [22, 24, 22], "up": [1.5, 2.5, 1.5], "cubes": [0.42], "quick": [1.41, 1.33]},
		{"kind": "wafer", "from": 552, "to": 734, "side": 1, "out": [22, 24, 22], "up": [0], "cubes": [0.42], "quick": [1.01, 0.95]},
	],
	"choco": [
		{"kind": "donuts", "from": 622, "to": 768, "side": -1, "out": [22, 24, 22], "up": [1.5, 2, 1.5], "coins": [0.32, 0.5, 0.68], "quick": [1.28, 1.32]},
		{"kind": "house", "from": 868, "to": 1014, "side": 1, "out": [22, 24, 22], "up": [0], "cubes": [0.42], "quick": [1.5, 1.5]},
	],
	"cake": [
		{"kind": "cream", "from": 42, "to": 190, "side": 1, "out": [22, 24, 22], "up": [2.5, 3.5, 2.5], "ramps": [0.56], "coins": [0.32, 0.72], "quick": [1.37, 1.5]},
		{"kind": "macarons", "from": 765, "to": 905, "side": 1, "out": [20, 20], "up": [1.6, 1.6], "coins": [0.32, 0.5, 0.68], "quick": [0.98, 0.85]},
	],
	"reef": [
		{"kind": "kelp", "from": 30, "to": 172, "side": 1, "out": [22, 24, 22], "up": [1.5, 2.5, 1.5], "cubes": [0.42], "quick": [1.24, 1.21]},
		{"kind": "aquarium", "from": 500, "to": 650, "side": 1, "out": [22, 24, 22], "up": [0], "coins": [0.32, 0.5, 0.68], "quick": [1.1, 1.17]},
	],
	"wreck": [
		{"kind": "jellies", "from": 372, "to": 540, "side": 1, "out": [18, 21, 18], "up": [0], "cubes": [0.42], "quick": [1.4, 1.23]},
		{"kind": "gold", "from": 640, "to": 785, "side": 1, "out": [20, 22, 20], "up": [1.5, 1.5], "coins": [0.32, 0.72], "quick": [1.14, 1.04]},
	],
	"atlantis": [
		{"kind": "current", "from": 640, "to": 790, "side": 1, "out": [22, 22], "up": [1, 1], "cubes": [0.42], "quick": [1.24, 1.18]},
		{"kind": "pearls", "from": 895, "to": 1040, "side": 1, "out": [21, 21], "up": [1.6, 1.6], "coins": [0.32, 0.5, 0.68], "quick": [1.12, 1.0]},
	],
	"pumpkins": [
		{"kind": "pumpkin", "from": 392, "to": 548, "side": 1, "out": [20, 22, 20], "up": [0], "cubes": [0.42], "quick": [1.14, 0.97]},
		{"kind": "maze", "from": 640, "to": 790, "side": 1, "out": [22, 24, 22], "up": [0], "coins": [0.32, 0.5, 0.68], "quick": [0.92, 0.85]},
	],
	"hall": [
		{"kind": "library", "from": 348, "to": 505, "side": 1, "out": [22, 24, 22], "up": [0], "cubes": [0.42], "quick": [1.11, 1.1]},
		{"kind": "banquet", "from": 632, "to": 785, "side": 1, "out": [20, 22, 20], "up": [1.2, 1.2], "coins": [0.32, 0.5, 0.68], "quick": [1.1, 1.11]},
	],
	"towers": [
		{"kind": "gears", "from": 690, "to": 840, "side": 1, "out": [22, 22], "up": [0], "cubes": [0.42], "quick": [1.18, 0.95]},
		{"kind": "ghosts", "from": 930, "to": 1080, "side": 1, "out": [22, 24, 22], "up": [1.6, 2.4, 1.6], "coins": [0.32, 0.72], "quick": [1.05, 0.89]},
	],
	"station": [
		{"kind": "spiral", "from": 272, "to": 418, "side": -1, "out": [20, 20], "up": [0], "cubes": [0.42], "strips": [[0.2, 0], [0.8, 0]], "quick": [1.26, 1.0]},
		{"kind": "glass", "from": 804, "to": 932, "side": 1, "out": [18, 18], "up": [1.6, 1.6], "coins": [0.32, 0.5, 0.68], "strips": [[0.15, 0], [0.4, 0], [0.85, 0]], "quick": [1.3, 1.3]},
	],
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
	out.ways = []
	for way: Dictionary in WAYS.get(id, []):
		var spec := {"half": WAY_HALF, "zone": WAY_ZONE, "ramps": [], "strips": [], "coins": []}
		spec.merge(way, true)
		var road := _cut(spec, line, ways, samples, step)
		road.kind = way.kind
		road.longer = snappedf((road.samples.size() - 1) / ((spec.to - spec.from) * step), 0.001)
		road.quick = way.get("quick", [road.longer, road.longer])
		road.cubes = way.get("cubes", []).map(func(t: float) -> int: return int(t * road.samples.size()))
		out.ways.append(road)
	return out


## The shortcut as an own road: it lies inside the main road at first, moves out of it in CUT_ZONE metres and comes back the same way.
## samples: [x, y, z, way x, way z, bend, s = the place of the main road that belongs to it], one every metre; open: how far (metres from the middle)
## one can drive on this side of the main road where the two are one: [sample of the main road, metres]; split and join: where the wall between them begins and ends.
static func _cut(cut: Dictionary, line: PackedVector3Array, ways: PackedVector2Array, samples: Array, step: float) -> Dictionary:
	var count := line.size()
	var from: int = cut.from
	var to: int = cut.to
	var side: int = cut.side
	var broad: float = cut.get("half", CUT_HALF)
	var zone: int = cut.get("zone", CUT_ZONE)
	var fine := PackedVector3Array()
	var on := PackedFloat32Array()
	var own := func(i: int, t: float) -> void:
		var half: float = samples[i][5]
		var u := side * (half - broad + (2.0 * broad + 1.2) * t * t)
		fine.append(line[i] + Vector3(-ways[i].y, 0, ways[i].x) * u)
		on.append(i)
	for k in zone + 1:
		own.call(from + k, float(k) / zone)
	var first := fine[zone]
	var lead := (fine[zone] - fine[zone - 3]).normalized()
	var ends := PackedVector3Array()
	var there := fine.size()
	for k in range(zone, -1, -1):
		own.call(to - k, float(k) / zone)
	var last := fine[there]
	var tail := (fine[there + 3] - fine[there]).normalized()
	ends = fine.slice(there)
	fine = fine.slice(0, there)
	# between the two ends
	var far := first.distance_to(last) * float(cut.get("push", 0.36))
	var heights: Array = [first.y] + cut.get("high", []) + [last.y]
	var through := _beside(cut, line, ways, samples, zone, first, last)
	fine.append_array(through)
	for i in range(1, 160 if through.is_empty() else 0):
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
		for i in range(zone + 1, middle):
			var sum := 0.0
			for k in range(-9, 10):
				sum += fine[i + k].y / 19.0
			soft[i].y = sum
		fine = soft
	# one sample every metre
	var gone := PackedFloat32Array([0.0])
	for i in range(1, fine.size()):
		gone.append(gone[i - 1] + fine[i].distance_to(fine[i - 1]))
	var before := gone[zone]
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
			s = to - zone + (at - middle) + t
		else:
			s = lerpf(from + zone, to - zone, (m - before) / (after - before))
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
	for part: Array in [range(from, from + zone + 12), range(to, to - zone - 12, -1)]:
		for i: int in part:
			var half: float = samples[i][5]
			var right := Vector3(-ways[i].y, 0, ways[i].x) * side
			if near.call(line[i] + right * half) > broad:
				if absi(i - int(part[0])) < 6:
					continue
				if part[0] == from:
					split = i
				else:
					join = i
				break
			var u := half
			while near.call(line[i] + right * (u + 0.1)) <= broad:
				u += 0.1
			open.append([i, snappedf(u, 0.01)])
	open.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return {"side": side, "half": broad, "from": from, "to": to, "split": split, "join": join, "open": open, "samples": out,
		"ramps": cut.ramps.map(func(t: float) -> int: return int(t * long)), "strips": cut.strips.map(func(one: Array) -> Array: return [int(one[0] * long), one[1]]),
		"coins": cut.coins.map(func(t: float) -> int: return int(t * long))}



## A second road between its two mouths: it keeps away from the main road, out: metres from middle to middle, up: metres higher, both at the same distances from each other.
static func _beside(cut: Dictionary, line: PackedVector3Array, ways: PackedVector2Array, samples: Array, zone: int, first: Vector3, last: Vector3) -> PackedVector3Array:
	if not cut.has("out"):
		return PackedVector3Array()
	var from: int = cut.from + zone
	var to: int = cut.to - zone
	var broad: float = cut.half
	var steep := 2.0 * (2.0 * broad + 1.2) / zone
	var out: Array = [float(samples[from][5]) + broad + 1.2] + cut.out + [float(samples[to][5]) + broad + 1.2]
	var up: Array = [0.0] + cut.get("up", [0.0]) + [0.0]
	var p := PackedVector3Array()
	for i in range(from, to + 1):
		var t := float(i - from) / (to - from)
		var u := _bow(out, t, steep * (to - from), -steep * (to - from))
		p.append(line[i] + Vector3(-ways[i].y, 0, ways[i].x) * u * float(cut.side) + Vector3.UP * _bow(up, t, 0.0, 0.0))
	for turn in 22:  # soft bends; the mouths stay as they are
		var soft := p.duplicate()
		for i in range(1, p.size() - 1):
			var k := mini(3, mini(i, p.size() - 1 - i))
			var sum := Vector3.ZERO
			for j in range(i - k, i + k + 1):
				sum += p[j]
			soft[i] = sum / (2 * k + 1)
		p = soft
	p[0] = first
	p[-1] = last
	return p.slice(1, p.size() - 1)


## A soft curve through numbers that stand at the same distances, with the steepness at its two ends.
static func _bow(list: Array, t: float, steep: float, steep_end: float) -> float:
	var n := list.size() - 1
	var k := mini(int(t * n), n - 1)
	var x := t * n - k
	var a: float = steep / n if k == 0 else (float(list[k + 1]) - float(list[k - 1])) / 2.0
	var b: float = steep_end / n if k == n - 1 else (float(list[k + 2]) - float(list[k])) / 2.0
	return hermite(float(list[k]), a, float(list[k + 1]), b, x)


static func hermite(p: float, a: float, q: float, b: float, x: float) -> float:
	return (2.0 * x * x * x - 3.0 * x * x + 1.0) * p + (x * x * x - 2.0 * x * x + x) * a + (3.0 * x * x - 2.0 * x * x * x) * q + (x * x * x - x * x) * b
