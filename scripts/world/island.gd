class_name Island
extends Node3D
## The big island: the places the player has bought (place.gd), the bridges between them and the ways over them.

const STEPS: Dictionary[String, Vector2i] = {"w": Vector2i.LEFT, "e": Vector2i.RIGHT, "n": Vector2i.UP, "s": Vector2i.DOWN}
const BACK: Dictionary[String, String] = {"w": "e", "e": "w", "n": "s", "s": "n"}
## How high the arch of a bridge is.
const ARCH := 0.42
## The shore map of the whole island: points and metres.
const SHORE := Vector2i(400, 200)
const DOT := 0.25

var enclosure: Enclosure
var places: Dictionary[String, Place] = {}
## Which place lies on this field of the board (Catalog.PLACES).
var _board: Dictionary[Vector2i, String] = {}
var _bridges: Dictionary[String, Node3D] = {}
## Ways out: from ("bay0", "bay1" = the two banks, or a place) to a list of {to, out, in} (points on the snow at both ends of the bridge).
var _doors: Dictionary[String, Array] = {}


func setup() -> void:
	for id in Catalog.places(Save.bay):
		add(id)
	refresh_ways()


func add(id: String) -> Place:
	var place := Place.make(id, enclosure)
	places[id] = place
	_board[Catalog.PLACES[id]] = id
	add_child(place)
	return place


## The place of the big island at this point; null = the bay.
func at(where: Vector3) -> Place:
	if absf(where.x) < 17.2 and absf(where.z) < 6.6:
		return null
	return places.get(_board.get(Vector2i(roundi(where.x / Catalog.PLACE_SIZE), roundi(where.z / Catalog.PLACE_SIZE)), ""))


func zone(where: Vector3) -> String:
	var place := at(where)
	return place.id if place else "bay%d" % enclosure.map.land_at(where)


func _map(zone_: String) -> BayMap:
	return enclosure.map if zone_.begins_with("bay") else places[zone_].map


# --- bridges ---

## Builds the missing bridges and learns the ways.
func refresh_ways() -> void:
	_doors.clear()
	for id in places:
		var here := places[id]
		for side: String in ["e", "s"]:
			var other: String = _board.get(Catalog.PLACES[id] + STEPS[side], "")
			if other != "":
				_join(id, other, here.gate(side), places[other].gate(BACK[side]))
		if Catalog.BAY_GATES.has(id):
			var gate: Array = Catalog.BAY_GATES[id]
			var edge := Vector3(gate[1].x, 0, gate[1].y)
			var on_land := enclosure.map.free_near(edge)
			_join("bay%d" % enclosure.map.land_at(on_land), id, on_land, here.gate(gate[0]))


func _join(from: String, to: String, out: Vector3, in_: Vector3) -> void:
	_open(from, to, out, in_)
	_open(to, from, in_, out)
	var name_ := "%s-%s" % [from if not from.begins_with("bay") else "bay", to]
	if _bridges.has(name_):
		return
	var bridge: Node3D = (load("res://assets/models/places/bridge.glb") as PackedScene).instantiate()
	Place.paint(bridge)
	bridge.name = name_
	# the ends of the way are inside the fences, the bridge itself reaches only a little over the edges
	var way := out.direction_to(in_)
	var a := out + way * 0.45
	var b := in_ - way * 0.45
	bridge.position = (a + b) / 2.0 + Vector3(0, 0.03, 0)
	bridge.rotation.y = -atan2(b.z - a.z, b.x - a.x)
	bridge.scale.x = a.distance_to(b) / 3.0
	add_child(bridge)
	_bridges[name_] = bridge


func _open(from: String, to: String, out: Vector3, in_: Vector3) -> void:
	if not _doors.has(from):
		_doors[from] = []
	_doors[from].append({"to": to, "out": out, "in": in_})


## The bridges of a place, for the show when it is new.
func bridges_of(id: String) -> Array[Node3D]:
	var out: Array[Node3D] = []
	for name_ in _bridges:
		if id in name_.split("-"):
			out.append(_bridges[name_])
	return out


# --- ways ---

## Places that can be reached on foot from here, the nearest first.
func reachable(from: Vector3) -> Array[String]:
	var seen: Array[String] = [zone(from)]
	var i := 0
	while i < seen.size():
		for door: Dictionary in _doors.get(seen[i], []):
			if not door.to in seen:
				seen.append(door.to)
		i += 1
	return seen.slice(1).filter(func(id: String) -> bool: return places.has(id))


## A way over snow and bridges; empty when there is none.
func way(from: Vector3, to: Vector3) -> PackedVector3Array:
	var start := zone(from)
	var goal := zone(to)
	if start == goal:
		return _map(start).way(from, to)
	var before := {start: {}}
	var queue: Array[String] = [start]
	while not queue.is_empty() and not before.has(goal):
		var here: String = queue.pop_front()
		for door: Dictionary in _doors.get(here, []):
			if not before.has(door.to):
				before[door.to] = {"from": here, "door": door}
				queue.append(door.to)
	if not before.has(goal):
		return PackedVector3Array()
	var hops: Array[Dictionary] = []
	var back := goal
	while back != start:
		hops.push_front(before[back].door)
		back = before[back].from
	var out := PackedVector3Array()
	var now := from
	for hop in hops:
		out.append_array(_map(start).way(now, hop.out))
		var way_ := (hop.out as Vector3).direction_to(hop.in)
		var a: Vector3 = hop.out + way_ * 0.45
		var b: Vector3 = hop.in - way_ * 0.45
		for i in 9:
			var t := i / 8.0
			out.append(a.lerp(b, t) + Vector3(0, ARCH * sin(t * PI) + 0.05, 0))
		now = hop.in
		start = hop.to
	out.append_array(_map(goal).way(now, to))
	return out


# --- the sea ---

## Light water round every place: the shore map of the bay with those of the places put together.
func shore() -> Texture2D:
	var bay := (load(BayMap.file(enclosure.map.bay, "_shore.png")) as Texture2D).get_image()
	if bay.is_compressed():
		bay.decompress()
	bay.convert(Image.FORMAT_L8)
	var wide := roundi(enclosure.map.shore_size / DOT)
	bay.resize(wide, wide, Image.INTERPOLATE_BILINEAR)
	var sea := Image.create_empty(SHORE.x, SHORE.y, false, Image.FORMAT_L8)
	var margin := (Vector2i(wide, wide) - SHORE) / 2
	sea.blit_rect(bay, Rect2i(0, maxi(0, margin.y), wide, SHORE.y), Vector2i(-margin.x, maxi(0, -margin.y)))
	var dots := sea.get_data()
	for id in places:
		var patch := places[id].shore()
		var corner := Vector2i(roundi(places[id].position.x / DOT) - 34 + SHORE.x / 2, roundi(places[id].position.z / DOT) - 28 + SHORE.y / 2)
		for y in 56:
			var row := (corner.y + y) * SHORE.x + corner.x
			for x in 68:
				var value := patch[y * 68 + x]
				if value > dots[row + x]:
					dots[row + x] = value
	return ImageTexture.create_from_image(Image.create_from_data(SHORE.x, SHORE.y, false, Image.FORMAT_L8, dots))
