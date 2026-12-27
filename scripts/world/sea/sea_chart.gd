class_name SeaChart
extends RefCounted
## The whole sea as on the treasure map (docs/references/sea_map.jpg): where everything lies, where which weather is and what keeps ships off.
## Metres; x grows to the right and y (z in the world) downwards, as on the map; the middle of the map is (0, 0).

const FILE := "res://assets/models/sea/islands.json"
## Ships stay inside.
const EDGE := Rect2(-690, -360, 1380, 736)
## One dot of the picture with 2000 dots across.
const DOT := 0.75

## model: assets/models/sea/<model>.glb, yaw: turned by, walk: an island with a pier.
const PLACES: Dictionary[String, Dictionary] = {
	"harbor": {"model": "harbor", "at": Vector2(-150, 194), "yaw": 0.6, "walk": true},
	"palm_a": {"model": "palm_a", "at": Vector2(-412, -99), "yaw": 0.9, "walk": true},
	"palm_b": {"model": "palm_b", "at": Vector2(-368, -248), "yaw": 0.2, "walk": true},
	"palm_c": {"model": "palm_c", "at": Vector2(-188, -112), "yaw": 2.4, "walk": true},
	"palm_d": {"model": "palm_c", "at": Vector2(-190, -248), "yaw": 5.2, "walk": true},
	"palm_e": {"model": "palm_b", "at": Vector2(60, 47), "yaw": 3.6, "walk": true},
	"igloo": {"model": "igloo", "at": Vector2(240, -125), "yaw": 0.4, "walk": true},
	"temple": {"model": "temple", "at": Vector2(400, -20), "yaw": 5.6, "walk": true},
	"mushroom": {"model": "mushroom", "at": Vector2(-300, 84), "yaw": 1.2, "walk": true},
	"volcano": {"model": "volcano", "at": Vector2(-555, 160), "yaw": 1.4, "walk": true},
	"night_a": {"model": "night", "at": Vector2(345, 178), "yaw": 0.0, "walk": true},
	"night_b": {"model": "night", "at": Vector2(560, 300), "yaw": 3.9, "walk": true},
	"rocks_a": {"model": "rocks_a", "at": Vector2(-60, -40), "yaw": 0.0},
	"rocks_b": {"model": "rocks_b", "at": Vector2(165, 110), "yaw": 1.0},
	"rocks_c": {"model": "rocks_a", "at": Vector2(585, 130), "yaw": 2.0},
	"rocks_d": {"model": "rocks_b", "at": Vector2(-440, 290), "yaw": 4.0},
	"ghost": {"model": "ghost", "at": Vector2(450, 236), "yaw": 0.7},
	"arch": {"model": "arch", "at": Vector2(400, -215), "yaw": 0.8},
	"berg_a": {"model": "berg_a", "at": Vector2(300, -262), "yaw": 0.0},
	"berg_b": {"model": "berg_b", "at": Vector2(520, -120), "yaw": 1.8},
	"berg_c": {"model": "berg_a", "at": Vector2(150, -190), "yaw": 3.0},
	"shelf_a": {"model": "shelf", "at": Vector2(420, -335), "yaw": 0.0},
	"shelf_b": {"model": "shelf", "at": Vector2(545, -292), "yaw": -0.6},
	"shelf_c": {"model": "shelf", "at": Vector2(640, -200), "yaw": -1.05},
	"coral_a": {"model": "coral", "at": Vector2(-290, -170), "yaw": 0.0, "flat": true},
	"coral_b": {"model": "coral", "at": Vector2(-300, -52), "yaw": 1.9, "flat": true},
}
const HOME := "harbor"
## The player's ship begins here, next to its harbour.
const START := Vector3(-100, 235, 2.4)

## Weather: middle, half size (an ellipse) and how soft its border is. Everything else is the sunny sea.
const SEAS: Dictionary[String, Array] = {
	"ice": [Vector2(460, -250), Vector2(420, 260)],
	"sunset": [Vector2(-590, 240), Vector2(330, 210)],
	"night": [Vector2(520, 260), Vector2(300, 210)],
}

static var _shapes: Dictionary = {}


## What was written about a model: radius, outline, pier...
static func shape(model: String) -> Dictionary:
	if _shapes.is_empty() and FileAccess.file_exists(FILE):
		_shapes = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _shapes.get(model, {})


static func at(id: String) -> Vector2:
	return PLACES[id].at


static func radius(id: String) -> float:
	return float(shape(PLACES[id].model).get("radius", 30.0))


## A point of the model of a place out on the sea.
static func out_at(id: String, point: Vector2) -> Vector2:
	return PLACES[id].at + point.rotated(-float(PLACES[id].yaw))


## Where ships lie at the pier of an island: x, y and direction.
static func pier(id: String) -> Vector3:
	var one: Array = shape(PLACES[id].model).get("pier", [0.0, radius(id) + 6.0, 1.57])
	var there := out_at(id, Vector2(one[0], one[1]))
	return Vector3(there.x, there.y, float(one[2]) + float(PLACES[id].yaw))


static func islands() -> Array[String]:
	var out: Array[String] = []
	for id: String in PLACES:
		if PLACES[id].has("walk"):
			out.append(id)
	return out


## How much of each weather there is here, 0..1.
static func weather(here: Vector2) -> Dictionary[String, float]:
	var out: Dictionary[String, float] = {}
	for sea: String in SEAS:
		var far := ((here - (SEAS[sea][0] as Vector2)) / (SEAS[sea][1] as Vector2)).length()
		out[sea] = smoothstep(1.12, 0.72, far)
	return out


static func sea_at(here: Vector2) -> String:
	var now := weather(here)
	for sea in now:
		if now[sea] > 0.5:
			return sea
	return "sunny"


## Part of the map picture, 0..1.
static func on_map(here: Vector2) -> Vector2:
	return Vector2(here.x / DOT / 2000.0 + 0.5, here.y / DOT / 1125.0 + 0.5)


static func from_map(part: Vector2) -> Vector2:
	return Vector2((part.x - 0.5) * 2000.0, (part.y - 0.5) * 1125.0) * DOT
