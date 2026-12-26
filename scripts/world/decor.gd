class_name Decor
extends Node3D
## Decorations of the bay from eggs. Every one has its own script (scripts/world/decor/<id>.gd), model (assets/models/decor/<id>.glb,
## tools/blender/decor.py) and place: the child does not have to arrange anything, and everything won can always be seen.

## Places for the bay 0, 1 and 2 (the last one also for all bigger bays): x, z and the turn; w > 0 = on an ice floe. They were chosen so that all
## ways stay open and nothing hides the egg, the care, the toys or the bridges (tests/test_decor.gd checks it).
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

var enclosure: Enclosure
var pieces: Dictionary[String, DecorPiece] = {}
## The map the pieces have been marked on: the treasure and a bigger bay bring a new one.
var _marked: BayMap
var _next_look := 0.0
var _next_visit := 20.0


func _ready() -> void:
	refresh()
	for who in enclosure.residents:  # they were here before the decorations
		if _in_the_way(who.position):
			who.position = enclosure.map.free_near(who.position)


## Puts out everything the player has, also after the bay has grown.
func refresh() -> void:
	for id in Save.owned("decor"):
		if not SPOTS.has(id):
			continue
		var spot := spot_of(id)
		if pieces.has(id):
			if pieces[id].spot != spot:  # a better place in the bigger bay
				pieces[id].stand(spot)
				pieces[id].pop()
		else:
			var piece := DecorPiece.make(id, self)
			pieces[id] = piece
			add_child(piece)
			piece.stand(spot)
	_mark()
	_move_treasure()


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


## Its place in the bay of this size. The last one in the table counts for all bigger bays.
func spot_of(id: String) -> Vector4:
	var spots: Array = SPOTS.get(id, [Vector4.ZERO])
	return spots[mini(enclosure.map.bay, spots.size() - 1)]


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
