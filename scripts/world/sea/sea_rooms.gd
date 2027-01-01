class_name SeaRooms
extends RefCounted
## Below the deck, the rules: which rooms a ship has, where one can walk, what there is to do and what has been cooked, thrown and found.
## The picture is in sea_below.gd, the places come from rooms.json (tools/blender/sea_rooms.py). x = along the ship, z = towards the player, metres.

const WIDE := 8.0
const HALF := 4.0
## Bigger ships have more rooms; everybody has the hold with the gold and the ladder.
const ROOMS: Dictionary[String, Array] = {"boat": ["hold"], "sloop": ["galley", "crew", "hold"], "galleon": ["cabin", "galley", "crew", "hold"], "royal": ["cabin", "galley", "crew", "hold"],
	"viking": ["crew", "hold"], "steamer": ["galley", "crew", "hold"], "icebreaker": ["cabin", "galley", "crew", "hold"], "airship": ["cabin", "galley", "crew", "hold"]}
const STEP := 0.25
const BODY := 0.34
const NEAR := 1.05
const SOUP := 4
const FIELDS := 10
const TREAT := 5
## So many treasures for every size of the heap of gold.
const HEAPS: Array[int] = [0, 3, 8, 16, 30]
## Where the hatch is on each deck: x, z and the direction (of its ladder).
const HATCH: Dictionary[String, Vector3] = {"boat": Vector3(0.0, 2.3, PI), "sloop": Vector3(0.0, 3.05, PI), "galleon": Vector3(-1.3, 0.95, PI), "royal": Vector3(-1.6, 1.0, PI),
	"viking": Vector3(0.0, 2.2, PI), "steamer": Vector3(0.0, 3.45, 0.0), "icebreaker": Vector3(0.0, 3.75, 0.0), "airship": Vector3(0.0, 0.95, PI)}

var kind := "boat"
var rooms: Array[String] = []
var deck: SeaDeck
## {name: {at: Vector2, yaw, near: Vector3, room}}
var stops: Dictionary[String, Dictionary] = {}
var stand: Array[Dictionary] = []
var at := Vector2.ZERO
var yaw := 0.0
var walks := 0.0
var path := PackedVector2Array()
var random := RandomNumberGenerator.new()
## Things thrown into the pot so far.
var soup := 0
## The game of dice: how far the player's pawn and the other one are.
var pawns: Array[int] = [0, 0]
## In which barrel somebody small hides (1..3; 0 = nowhere just now).
var hides := 0
var _hides_in := 0.0
## What has given coins already on this voyage, once each.
var _paid: Dictionary


func _init(ship: String, paid: Dictionary = {}, seed_ := 0) -> void:
	kind = ship
	_paid = paid
	random.seed = seed_ if seed_ != 0 else randi()
	rooms.assign(ROOMS.get(ship, ["hold"]))
	var w := int(rooms.size() * WIDE / STEP) + 1
	var h := 21
	var walk := {"step": STEP, "x0": -rooms.size() * WIDE / 2.0, "z0": -2.5, "w": w, "h": h, "y": []}
	var solid: Array[Rect2] = []
	for i in rooms.size():
		var x := middle(i)
		var room := written(rooms[i])
		for one: Array in room.block:
			solid.append(Rect2(x + float(one[0]), one[2], float(one[1]) - float(one[0]), float(one[3]) - float(one[2])).grow(BODY))
		for stop: String in room.stops:
			var place: Dictionary = room.stops[stop]
			stops[stop] = {"at": Vector2(x + float(place.at[0]), place.at[1]), "yaw": float(place.yaw), "near": Vector3(x + float(place.near[0]), place.near[1], place.near[2]), "room": i}
		for one: Array in room.stand:
			stand.append({"at": Vector2(x + float(one[0]), one[1]), "yaw": float(one[2]), "room": i})
	for row in h:
		for column in w:
			var place := Vector2(float(walk.x0) + column * STEP, float(walk.z0) + row * STEP)
			var free := absf(place.x) < rooms.size() * WIDE / 2.0 - 0.55 and place.y < 2.15 and place.y > -2.2
			for one in solid:
				free = free and not one.has_point(place)
			(walk.y as Array).append(0.0 if free else -99.0)
	deck = SeaDeck.new(walk)
	for stop in stops:
		stops[stop].at = deck.nearest(stops[stop].at)
	for one in stand:
		one.at = deck.nearest(one.at)
	at = stops.up.at
	yaw = 0.0
	hides = random.randi_range(1, 3)


static func written(room: String) -> Dictionary:
	return SeaKit.written("rooms", room)


func middle(room: int) -> float:
	return (room - (rooms.size() - 1) * 0.5) * WIDE


func room_of(what: String) -> int:
	return rooms.find(what)


func room_at(x: float) -> int:
	return clampi(int(floorf(x / WIDE + rooms.size() * 0.5)), 0, rooms.size() - 1)


# --- walking ---

## way: where the thumb points, 0..1; without it the captain follows its path. True = it moves.
func step(delta: float, way: Vector2) -> bool:
	if hides == 0:
		_hides_in -= delta
		if _hides_in <= 0.0:
			hides = random.randi_range(1, 3)
	var before := at
	if way.length() > 0.12:
		path.clear()
		at = deck.stroll(at, way.limit_length(1.0) * 3.6 * delta)
		yaw = atan2(way.x, way.y)
	elif not path.is_empty():
		var to := path[0] - at
		var far := 4.0 * delta
		if to.length() <= far:
			at = path[0]
			path.remove_at(0)
		else:
			at += to.normalized() * far
			yaw = atan2(to.x, to.y)
	else:
		return false
	walks += before.distance_to(at)
	return at != before or not path.is_empty()


func go_to(where: Vector2) -> void:
	path = deck.way(at, where)


## The thing to do here, or "".
func near() -> String:
	var best := ""
	var least := NEAR
	for stop in stops:
		var far := at.distance_to(stops[stop].at)
		if far < least:
			least = far
			best = stop
	return best


# --- things to do ---

## Coins for something nice, once on every voyage.
func treat(what: String) -> int:
	if _paid.get(what, false):
		return 0
	_paid[what] = true
	return TREAT


## One more thing in the pot; true = the soup is ready.
func throw_in() -> bool:
	soup += 1
	if soup >= SOUP:
		soup = 0
		return true
	return false


## who: 0 the player, 1 the friend. The little one has a little more luck.
func roll(who: int) -> int:
	var number := random.randi_range(1, 3)
	if who == 0 and number == 1:
		number = random.randi_range(1, 3)
	pawns[who] = mini(FIELDS, pawns[who] + number)
	return number


## 0 or 1 = this one is home, -1 = the game goes on.
func winner() -> int:
	return 0 if pawns[0] >= FIELDS else 1 if pawns[1] >= FIELDS else -1


func new_game() -> void:
	pawns = [0, 0]


## Looks into a barrel; true = found!
func search(barrel: int) -> bool:
	if barrel != hides:
		return false
	hides = 0
	_hides_in = 9.0
	return true


static func heap(treasures: int) -> int:
	var size := 0
	for i in HEAPS.size():
		if treasures >= HEAPS[i]:
			size = i
	return size
