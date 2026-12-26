class_name Island
extends Node3D
## The big island: the places the player has bought (place.gd), some grown together, some with bridges between them, and the ways.

## How high the arch of a bridge is.
const ARCH := 0.42
## The shore map of the whole island: points and metres.
const SHORE := Vector2i(408, 208)
const DOT := 0.25
const PATCH := 92  # tools/blender/place_base.py

var enclosure: Enclosure
var places: Dictionary[String, Place] = {}
var _bridges: Dictionary[String, Node3D] = {}
## Ways out: from ("bay0", "bay1" = the two banks, or a place) to a list of {to, out, in, arch} (points on the snow at both ends of the bridge).
var _doors: Dictionary[String, Array] = {}


func setup() -> void:
	for id in Catalog.places(Save.bay):
		add(id)
	refresh_ways()


func add(id: String) -> Place:
	var place := Place.make(id, enclosure)
	places[id] = place
	add_child(place)
	return place


## The place of the big island at this point; null = the bay.
func at(where: Vector3) -> Place:
	if absf(where.x) < 17.2 and absf(where.z) < 6.6:
		return null
	var best: Place = null
	var nearest := 12.0 ** 2
	for id in places:
		var far := Vector2(where.x - places[id].position.x, where.z - places[id].position.z).length_squared()
		if far < nearest:
			nearest = far
			best = places[id]
	return best


func zone(where: Vector3) -> String:
	var place := at(where)
	return place.id if place else "bay%d" % enclosure.map.land_at(where)


func _map(zone_: String) -> BayMap:
	return enclosure.map if zone_.begins_with("bay") else places[zone_].map


# --- bridges ---

## Builds the missing bridges and learns the ways.
func refresh_ways() -> void:
	_doors.clear()
	for link: Array in Catalog.PLAN.links:
		var from: String = link[0]
		var to: String = link[1]
		if not places.has(to) or (from != "bay" and not places.has(from)):
			continue
		if from == "bay":
			var gate: Array = Catalog.PLAN.bay[to]
			var on_land := enclosure.map.free_near(Vector3(gate[1], 0, gate[2]))
			_join("bay%d" % enclosure.map.land_at(on_land), to, on_land, places[to].gate("bay"), link[2] == 1)
		else:
			_join(from, to, places[from].gate(to), places[to].gate(from), link[2] == 1)


func _join(from: String, to: String, out: Vector3, in_: Vector3, grown: bool) -> void:
	_open(from, to, out, in_, grown)
	_open(to, from, in_, out, grown)
	if grown:
		return
	var name_ := "%s-%s" % [from if not from.begins_with("bay") else "bay", to]
	if _bridges.has(name_):
		return
	# the ends of the way are inside the fences, the bridge itself reaches only a little over the edges
	var way := out.direction_to(in_)
	var a := out + way * 0.45
	var b := in_ - way * 0.45
	var long := a.distance_to(b)
	var bridge: Node3D = (load("res://assets/models/places/%s.glb" % ("bridge" if long < 3.8 else "bridge_long")) as PackedScene).instantiate()
	Place.paint(bridge)
	bridge.name = name_
	bridge.position = (a + b) / 2.0 + Vector3(0, 0.03, 0)
	bridge.rotation.y = -atan2(b.z - a.z, b.x - a.x)
	bridge.scale.x = long / (3.0 if long < 3.8 else 5.0)
	add_child(bridge)
	_bridges[name_] = bridge


func _open(from: String, to: String, out: Vector3, in_: Vector3, grown: bool) -> void:
	if not _doors.has(from):
		_doors[from] = []
	_doors[from].append({"to": to, "out": out, "in": in_, "arch": 0.0 if grown else ARCH})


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
			out.append(a.lerp(b, t) + Vector3(0, hop.arch * sin(t * PI) + 0.05, 0))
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
		var corner := Vector2i(roundi(places[id].position.x / DOT), roundi(places[id].position.z / DOT)) - Vector2i.ONE * (PATCH / 2) + SHORE / 2
		for y in PATCH:
			var row := (corner.y + y) * SHORE.x + corner.x
			for x in PATCH:
				var value := patch[y * PATCH + x]
				if value > dots[row + x]:
					dots[row + x] = value
	return ImageTexture.create_from_image(Image.create_from_data(SHORE.x, SHORE.y, false, Image.FORMAT_L8, dots))
