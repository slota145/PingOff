class_name Decor
extends Node3D
## Decorations of the bay from eggs. Every one has its own script (scripts/world/decor/<id>.gd), model (assets/models/decor/<id>.glb,
## tools/blender/decor.py and decor_2.py) and finds a place by itself: the child does not have to arrange anything. Not all of them fit at
## once (Catalog.THING_ROOM): the player chooses in the album, those put away only wait out of sight.

## The places of the first ten, for the bay 0, 1 and 2 (the last one also for all bigger bays): x, z and the turn; w > 0 = on an ice floe.
## They were chosen so that all ways stay open and nothing hides the egg, the care, the toys or the bridges (tests/test_decor.gd checks it).
const SPOTS: Dictionary[String, Array] = {
	"snowman": [Vector4(3.95, 3.75, -0.2, 1), Vector4(8.45, -2.05, -0.1, 0)],
	"flags": [Vector4(1.42, -4.08, 0.0, 0), Vector4(7.1, -3.3, 0.0, 0)],
	"sign": [Vector4(4.72, 0.45, 0.0, 0), Vector4(4.7, 1.05, 0.0, 0)],
	"mailbox": [Vector4(3.1, -1.9, -0.65, 0)],
	"lights": [Vector4(-6.85, -2.1, 0.896, 0), Vector4(-6.85, -2.1, 0.896, 0), Vector4(-7.4, -2.75, 0.0, 0)],
	"lantern": [Vector4(6.45, 1.0, -0.5, 0), Vector4(6.72, 1.3, -0.5, 0)],
	"campfire": [Vector4(-7.15, -0.4, 0.0, 0), Vector4(-7.15, -0.4, 0.0, 0), Vector4(-7.9, -1.5, 0.0, 0)],
	"statue": [Vector4(-0.65, -1.95, 0.2, 0)],
	"snowflake": [Vector4(6.15, 2.9, -0.2, 1), Vector4(5.3, 3.7, -0.2, 1)],
	"arch": [Vector4(-4.7, 0.0, 0.6, 0)],
}
## Places for all, for the bay 0, 1 and 2 and bigger. Those named like one of the first ten are the same place as in SPOTS (only a little
## better for others); in one place stands only one decoration. S, M, L = how big it may be there.
const SLOTS: Array[Dictionary] = [
	{
		"sign": [Vector4(4.5, 0.05, 0.0, 0), L], "campfire": [Vector4(-7.2, -0.32, 0.25, 0), M], "flags": [Vector4(1.35, -3.42, 0.0, 0), L],
		"hill": [Vector4(-1.65, -3.42, 0.1, 0), L], "meadow": [Vector4(6.95, -0.62, -0.25, 0), M], "lantern": [Vector4(6.35, 0.95, -0.2, 0), M],
		"statue": [Vector4(-0.6, -2.0, 0.1, 0), M], "mailbox": [Vector4(3.1, -1.9, -0.2, 0), S], "lights": [Vector4(-7.15, -1.75, 0.4, 0), S],
		"north_west": [Vector4(-6.4, -5.7, 0.35, 1), L], "north": [Vector4(3.45, -5.8, -0.1, 1), L], "north_east": [Vector4(8.15, -4.55, -0.3, 1), L],
		"snowflake": [Vector4(6.15, 2.9, -0.2, 1), L], "snowman": [Vector4(3.95, 3.75, -0.2, 1), L],
	},
	{
		"back": [Vector4(1.35, -3.42, 0.0, 0), L], "hill": [Vector4(-1.6, -3.4, 0.1, 0), L], "front": [Vector4(11.9, 1.62, -0.1, 0), M],
		"campfire": [Vector4(-7.12, -0.38, 0.25, 0), M], "sign": [Vector4(4.6, 0.6, 0.0, 0), M], "snowman": [Vector4(9.2, -1.6, -0.1, 0), L],
		"flags": [Vector4(7.2, -3.0, 0.0, 0), M], "statue": [Vector4(-0.6, -2.0, 0.1, 0), M],
		"front_right": [Vector4(13.2, 1.4, -0.2, 0), M], "lantern": [Vector4(6.72, 1.3, -0.2, 0), S], "stumps": [Vector4(8.3, 0.85, -0.1, 0), M],
		"mailbox": [Vector4(3.1, -1.9, -0.2, 0), S], "lights": [Vector4(-7.15, -1.75, 0.4, 0), S],
		"north_west": [Vector4(-6.4, -5.7, 0.35, 1), L], "north": [Vector4(3.45, -5.8, -0.1, 1), L], "north_east": [Vector4(8.1, -5.85, -0.2, 1), L],
		"snowflake": [Vector4(5.3, 3.7, -0.2, 1), L], "south_east": [Vector4(12.3, 4.0, -0.1, 1), L],
	},
	{
		"hill": [Vector4(-1.6, -3.4, 0.1, 0), L], "south_west": [Vector4(-13.2, 3.0, 0.25, 0), M], "right": [Vector4(14.2, -1.6, -0.3, 0), M],
		"front_right": [Vector4(13.8, 1.8, -0.25, 0), M], "campfire": [Vector4(-7.8, -0.4, 0.2, 0), L], "snowman": [Vector4(9.2, -1.6, -0.1, 0), L],
		"rink": [Vector4(-10.6, 3.2, 0.1, 0), M], "sign": [Vector4(4.4, 0.6, 0.0, 0), M], "front": [Vector4(11.0, 1.6, -0.1, 0), M],
		"north_spring": [Vector4(-11.6, -3.0, 0.2, 0), M], "flags": [Vector4(7.0, -3.0, 0.0, 0), M], "statue": [Vector4(-0.6, -2.2, 0.1, 0), M],
		"crate": [Vector4(-7.6, 3.2, 0.1, 0), M], "stumps": [Vector4(8.4, 1.0, -0.1, 0), M], "west_back": [Vector4(-15.0, -0.6, 0.4, 0), S],
		"lights": [Vector4(-7.4, -2.65, 0.2, 0), M], "lantern": [Vector4(6.8, 0.8, -0.2, 0), S], "mailbox": [Vector4(3.1, -1.9, -0.2, 0), S],
		"north_west": [Vector4(-7.2, -5.9, 0.3, 1), L], "north": [Vector4(3.75, -5.75, -0.1, 1), L], "north_east": [Vector4(8.1, -5.85, -0.2, 1), L],
		"far_west": [Vector4(-13.6, -5.9, 0.35, 1), L], "far_east": [Vector4(15.4, -5.8, -0.3, 1), L], "snowflake": [Vector4(5.3, 3.7, -0.2, 1), L],
		"south_east": [Vector4(12.3, 4.0, -0.1, 1), L], "far_south": [Vector4(-13.3, 5.35, 0.35, 1), L],
	},
]
const S := 0
const M := 1
const L := 2
## Radius in metres of what stands there: S, M, L.
const WIDE: Array[float] = [0.42, 0.58, 0.80]
## How much room each needs, and the places it likes best (in the bay 0, 1, 2). The first ten like their own place.
const SIZES: Dictionary[String, int] = {
	"snowman": M, "flags": L, "sign": S, "mailbox": S, "lights": L, "lantern": S, "campfire": M, "statue": M, "snowflake": S, "arch": L,
	"bench": L, "fountain": L, "presents": M, "sled": M, "cocoa": L, "fort": L, "pinwheel": S, "birdhouse": S, "fishchest": M, "balloon": L,
	"gramophone": M, "disco": M, "gnome": S, "chimes": L, "lollipop": S, "balloonpal": S, "telescope": M, "windmill": L, "totem": S, "mushrooms": M,
}
const LIKES: Dictionary[String, Array] = {
	"bench": ["flags", "hill", "front_right"], "fountain": ["sign", "north_east", "north_east"], "presents": ["campfire", "front_right", "flags"],
	"sled": ["hill", "campfire", "right"], "cocoa": ["flags", "back", "campfire"], "fort": ["sign", "snowman", "snowman"],
	"pinwheel": ["lantern", "lantern", "west_back"], "birdhouse": ["mailbox", "stumps", "stumps"], "fishchest": ["statue", "sign", "sign"],
	"balloon": ["snowflake", "snowflake", "snowflake"], "gramophone": ["statue", "statue", "statue"], "disco": ["hill", "front", "front"],
	"gnome": ["lights", "lights", "crate"], "chimes": ["north_west", "north_west", "far_east"], "lollipop": ["meadow", "front", "south_west"],
	"balloonpal": ["snowman", "south_east", "far_south"], "telescope": ["meadow", "stumps", "north_spring"], "windmill": ["north", "north", "far_west"],
	"totem": ["campfire", "sign", "rink"], "mushrooms": ["meadow", "front_right", "stumps"],
}
## Penguins do something right beside these: not on a floe.
const ON_LAND: Array[String] = ["sled", "cocoa", "telescope", "lollipop"]
## Its rope needs more ground than there is anywhere: only on a floe.
const ON_WATER: Array[String] = ["balloon"]

var enclosure: Enclosure
## Those that are out.
var pieces: Dictionary[String, DecorPiece] = {}
## Put away: out of sight, but never deleted while the bay lives (a penguin or a flying fish may still remember one).
var _shelf: Dictionary[String, DecorPiece] = {}
## Which place each of them has got (names of SLOTS, or its own name), and for which bay.
var _slots: Dictionary[String, String] = {}
var _planned := -1
## The map the pieces have been marked on: the treasure and a bigger bay bring a new one.
var _marked: BayMap
var _next_look := 0.0
var _next_visit := 20.0


func _ready() -> void:
	refresh()
	for who in enclosure.residents:  # they were here before the decorations
		if _in_the_way(who.position):
			who.position = enclosure.map.free_near(who.position)


## Puts out everything the player has chosen, also after the bay has grown.
func refresh() -> void:
	var here := Save.out_things("decor")
	_plan(here)
	for id: String in pieces.keys():
		if not id in here:
			_put_away(id)
	for id in here:
		if not SIZES.has(id):
			continue
		var spot := spot_of(id)
		if pieces.has(id):
			if pieces[id].spot != spot:  # a better place in the bigger bay
				pieces[id].stand(spot)
				pieces[id].pop()
		elif _shelf.has(id):
			var piece := _shelf[id]
			_shelf.erase(id)
			pieces[id] = piece
			piece.come_back()
			piece.stand(spot)
			piece.pop()
		else:
			var piece := DecorPiece.make(id, self)
			pieces[id] = piece
			add_child(piece)
			piece.stand(spot)
	_mark()
	_move_treasure()


## The player has put something away or taken it out.
func choose() -> void:
	var before := pieces.keys()
	refresh()
	if pieces.keys().any(func(id: String) -> bool: return not id in before):
		_make_room(true)
	enclosure.toys.refresh()  # the land is measured anew
	_free_land()


## Gone in a cloud of snow. Whoever sits on it or is busy with it finds itself on the snow again.
func _put_away(id: String) -> void:
	var piece := pieces[id]
	pieces.erase(id)
	_slots.erase(id)
	Puff.burst(self, piece.home + Vector3(0, 0.5, 0), 40, 70.0, 3.6, Color.WHITE, 0.08)
	for who in enclosure.toys.users(id):
		var up := who.away or not enclosure.map.is_free(who.position)
		who.stop()
		if up and not who.held:
			who.steps.append({"jump": enclosure.map.free_near(who.position), "high": 0.6})
	piece.go_away()
	_shelf[id] = piece


## Penguins may walk again where something stood. A new map, because the old one does not know what else is in the way.
func _free_land() -> void:
	enclosure.map = BayMap.new(Save.bay)
	enclosure.toys.refresh()
	var treasure := enclosure.treasure
	if is_instance_valid(treasure) and treasure.is_here():
		enclosure.map.block(treasure.position, Treasure.RADIUS)
	_mark()


# --- who stands where ---

## Gives everything that is out a place: whoever has one keeps it, the first ten get their own one if it is free, all others the first free
## one of those they like. When only a wrong one is left, somebody moves (as few as possible).
func _plan(here: Array[String]) -> void:
	var bay := enclosure.map.bay
	if _planned != bay:
		_planned = bay
		_slots.clear()
	for id: String in _slots.keys():
		if not id in here:
			_slots.erase(id)
	var waiting := here.filter(func(id: String) -> bool: return SIZES.has(id) and not _slots.has(id))
	for own: bool in [true, false]:
		for id: String in waiting:
			if not _slots.has(id) and SPOTS.has(id) == own:
				for slot in _choice(id):
					if (not own or slot == id) and _slots.find_key(slot) == null:
						_slots[id] = slot
						break
	for id: String in waiting:
		if not _slots.has(id):
			_push_in(id, {})


## Takes a place from somebody who can stand somewhere else.
func _push_in(id: String, asked: Dictionary) -> bool:
	for slot in _choice(id):
		if asked.has(slot):
			continue
		asked[slot] = true
		var other: Variant = _slots.find_key(slot)
		if other == null or _push_in(other as String, asked):
			_slots[id] = slot
			return true
	return false


## The places good for this one, the best first.
func _choice(id: String) -> Array[String]:
	var all: Array[String] = []
	var slots := SLOTS[enclosure.map.bay]
	if SPOTS.has(id):
		all.append(id)
		if id == "arch":  # it needs the way through it
			return all
	else:
		all.append(LIKES[id][enclosure.map.bay])
	for size in [M, L] if SIZES[id] == M else [L] if SIZES[id] == L else [S, M, L]:
		for slot: String in slots:
			var wet := (slots[slot][0] as Vector4).w > 0.0
			if slots[slot][1] == size and not slot in all and not (id in ON_LAND and wet) and not (id in ON_WATER and not wet):
				all.append(slot)
	return all


## The decoration under the finger, or "".
func at_point(camera: Camera3D, point: Vector2) -> String:
	var best := ""
	var nearest := 1.0
	for id in pieces:
		var off := pieces[id].miss(camera, point)
		if off < nearest:
			nearest = off
			best = id
	return best


## Tapped: it does something nice.
func play(id: String) -> void:
	if pieces.has(id) and is_inside_tree():
		pieces[id].press()
		pieces[id].play()


## Fresh from an egg: comes to its place in a nice way (the camera is already looking there).
func arrive(id: String) -> void:
	refresh()
	if pieces.has(id):
		pieces[id].fall()
		_make_room(true)


## Where it stands.
func place_of(id: String) -> Vector3:
	if pieces.has(id):
		return pieces[id].home
	var spot := spot_of(id)
	return Vector3(spot.x, 0.0, spot.y)


## Its place in the bay of this size.
func spot_of(id: String) -> Vector4:
	if not _slots.has(id):
		_plan(Save.out_things("decor"))
	var bay := enclosure.map.bay
	var slot: String = _slots.get(id, id)
	if SPOTS.has(id) and slot == id:
		return SPOTS[id][mini(bay, SPOTS[id].size() - 1)]
	return SLOTS[bay][slot][0] if SLOTS[bay].has(slot) else Vector4.ZERO


func _process(delta: float) -> void:
	if _marked != enclosure.map:
		refresh()
	_next_look -= delta
	if _next_look <= 0.0:
		_next_look = 0.5
		var middle := enclosure.looking_at()
		for id in pieces:
			pieces[id].seen = pieces[id].position.distance_to(middle) < 19.0
		_make_room(false)
	if pieces.is_empty() or enclosure.egg.active or enclosure.building or enclosure.care.who != null:
		return
	_next_visit -= delta
	if _next_visit <= 0.0:
		_next_visit = randf_range(18.0, 32.0)
		(pieces.values().pick_random() as DecorPiece).visit()


# --- ways ---

## Penguins walk round the decorations. All of them at once: the land is searched only one time.
func _mark() -> void:
	var map := enclosure.map
	_marked = map
	var grid := map._grid
	for id in pieces:
		for block in pieces[id].blocks():
			var from := map._to_cell(Vector3(block.x - block.z - 0.6, 0, block.y - block.z - 0.6))
			var to := map._to_cell(Vector3(block.x + block.z + 0.6, 0, block.y + block.z + 0.6))
			for x in range(from.x, to.x + 1):
				for y in range(from.y, to.y + 1):
					var at := map._to_world(Vector2i(x, y))
					if grid.is_in_bounds(x, y) and Vector2(at.x - block.x, at.z - block.y).length() < block.z + 0.25:
						grid.set_point_solid(Vector2i(x, y))
	map._find_land()
	# corners that are cut off now: whoever stands there walks out over the nearest snow
	var land := {}
	for cells in map._land:
		for cell: Vector2i in cells:
			land[cell] = true
	for x in grid.region.size.x:
		for y in grid.region.size.y:
			if not land.has(Vector2i(x, y)):
				grid.set_point_solid(Vector2i(x, y))
	_reroute()


## Who is on a way that leads through a decoration thinks of another one.
func _reroute() -> void:
	for who in enclosure.residents:
		if not is_instance_valid(who) or not who.walking() or enclosure.island.at(who.position) != null:
			continue
		var from := who.position
		for to: Vector3 in (who.steps[0].way as PackedVector3Array).slice(who._index if who._started else 0):
			var parts := ceili(from.distance_to(to) / 0.3)
			if range(1, parts + 1).any(func(i: int) -> bool: return _in_the_way(from.lerp(to, i / float(parts)))):
				who.stop()
				break
			from = to


## Whether a penguin standing here would stand in a decoration.
func _in_the_way(at: Vector3) -> bool:
	for id in pieces:
		for block in pieces[id].blocks():
			if Vector2(at.x - block.x, at.z - block.y).length() < block.z + 0.12:
				return true
	return false


## Nobody stays where a decoration stands. everybody = also those watching the egg.
func _make_room(everybody: bool) -> void:
	for who in enclosure.residents:
		if not is_instance_valid(who) or who.away or (who.held and (not everybody or who == enclosure.care.who)) or not _in_the_way(who.position):
			continue
		var to := _aside(who)
		if who.held:
			var from := who.position
			who.create_tween().tween_method(func(t: float) -> void: who.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * 0.7, 0.0, 1.0, 0.45)
		elif who.steps.is_empty() or who.steps[0].has("wait") or who.steps[0].has("trick"):
			who.stop()
			who.steps.append({"jump": to, "high": 0.7})


## The nearest free snow without another penguin on it.
func _aside(who: Resident) -> Vector3:
	var best := enclosure.map.free_near(who.position)
	var nearest := INF
	for at in enclosure.map.places(enclosure.map.land_at(who.position)):
		var far := at.distance_squared_to(who.position)
		if far < nearest and not enclosure.residents.any(func(other: Resident) -> bool:
				return is_instance_valid(other) and other != who and (other.position.distance_to(at) < 0.9 or _going_to(other).distance_to(at) < 0.9)):
			nearest = far
			best = at
	return best


func _going_to(who: Resident) -> Vector3:
	return who.steps[0].jump if not who.steps.is_empty() and who.steps[0].has("jump") else who.position


## The treasure of the day does not lie under a decoration: it digs itself in somewhere else.
func _move_treasure() -> void:
	var treasure := enclosure.treasure
	if not is_instance_valid(treasure) or not treasure.is_here() or treasure.digging:
		return
	for id in pieces:
		for block in pieces[id].blocks():
			if Vector2(treasure.position.x - block.x, treasure.position.z - block.y).length() < block.z + Treasure.RADIUS + 0.15:
				Puff.burst(self, treasure.position + Vector3(0, 0.3, 0), 30, 60.0, 3.4, Color.WHITE, 0.08)
				enclosure.map = BayMap.new(Save.bay)
				enclosure.toys.refresh()
				_mark()
				treasure.position = treasure._place()
				treasure.settle()
				return


# --- help for the pieces ---

## Free penguins near a decoration (with both feet on the snow), the nearest first.
func friends(at: Vector3, count: int, reach := 7.0, land := -1) -> Array[Resident]:
	var out := enclosure._free_friends().filter(func(who: Resident) -> bool:
		return is_instance_valid(who) and not who.is_queued_for_deletion() and _going_to(who) == who.position and who.position.distance_to(at) < reach and (land < 0 or enclosure.map.land_at(who.position) == land))
	out.sort_custom(func(a: Resident, b: Resident) -> bool: return a.position.distance_squared_to(at) < b.position.distance_squared_to(at))
	return out.slice(0, count)
