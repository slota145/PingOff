class_name FactoryYard
extends Node3D
## Penguins of the factory: workers in yellow helmets who walk between the machines, and customers who come for their orders with a sled, a truck and
## a boat (docs/references/factory_orders.jpg).

const RIDES: Array[String] = ["truck", "sled", "boat"]
## Where they stand (from the right edge and the middle of the hall), the way they look, where they come from, and the seat of the driver.
const SPOTS: Array[Vector3] = [Vector3(3.6, 0, 0), Vector3(3.6, 0, -3.6), Vector3(3.8, -0.9, 3.9)]
const YAWS: Array[float] = [0.0, 0.0, 0.0]
const FROM: Array[Vector3] = [Vector3(5.0, 0, 0), Vector3(5.0, 0, 0), Vector3(3.0, 0, 13.0)]
const SEATS: Array[Vector3] = [Vector3(-0.44, 0.75, 0), Vector3(-0.15, 0.50, 0), Vector3(-0.45, 0.20, 0)]
const DRIVERS: Array[float] = [1.12, 0.95, 1.15]
const TALL := 1.25
const STEP := 0.9

var works: FactoryWorks
## [{node, guest, here: 0..1}] or {} for a free place.
var guests: Array[Dictionary] = [{}, {}, {}]
var workers: Array[Dictionary] = []
var _time := 0.0


func build(works_: FactoryWorks, team: Array) -> void:
	works = works_
	for i in 3:
		if not works.orders[i].is_empty():
			come(i, true)
	for species: String in team:
		var who := _penguin(species, TALL)
		add_child(who)
		if WearHead.fits(species, "hardhat"):
			WearHead.put(who, "hardhat")
		var cell := _free_cell()
		workers.append({"who": who, "at": Vector2(cell) + Vector2.ONE * 0.5, "path": [] as Array[Vector2i], "wait": randf_range(0.5, 4.0), "yaw": randf() * TAU, "walked": 0.0})
		who.position = Vector3(cell.x + 0.5, 0, cell.y + 0.5)


func _penguin(species: String, tall: float) -> Penguin:
	var who := Slide._penguin(species)
	who.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[species]
	who.scale = Vector3.ONE * clampf(tall / (float(shape.head_z) + float(shape.head)), 0.3, 1.6)
	return who


func _free_cell() -> Vector2i:
	for i in 60:
		var cell := Vector2i(randi() % works.size.x, randi() % works.size.y)
		if works.thing_at(cell) == null:
			return cell
	return Vector2i.ZERO


func place(i: int) -> Vector3:
	return SPOTS[i] + Vector3(works.size.x, 0, works.size.y / 2.0)


## Over the head of a customer: here is what they want.
func bubble(i: int) -> Vector3:
	return place(i) + Vector3(0, 2.7, 0)


func come(i: int, at_once := false) -> void:
	leave_now(i)
	var node := FactoryKit.model(RIDES[i])
	node.rotation.y = YAWS[i]
	add_child(node)
	if RIDES[i] == "sled":
		for k in 2:
			var dog := FactoryKit.model("husky")
			dog.position = Vector3(-2.1, 0, -0.42 + 0.84 * k)
			node.add_child(dog)
	var who := _penguin(works.orders[i].who, DRIVERS[i])
	who.position = SEATS[i]
	who.rotation.y = -PI / 2.0
	if i == 1:
		who.stance = "sit"
	node.add_child(who)
	for part: Node3D in node.find_children("Smoke*", "Node3D", true, false):
		var smoke := FactoryView.smoke()
		smoke.scale_amount_min = 0.5
		smoke.scale_amount_max = 0.5
		part.add_child(smoke)
	guests[i] = {"node": node, "who": who, "here": 1.0 if at_once else 0.0, "goes": 0.0, "count": 0}
	_put(i)


func _put(i: int) -> void:
	var one := guests[i]
	var node: Node3D = one.node
	var far := 1.0 - ease(float(one.here), 0.35) if float(one.goes) <= 0.0 else ease(float(one.goes), 2.2)
	node.position = place(i) + FROM[i] * far
	node.scale = Vector3.ONE * (clampf((1.0 - far) * 4.0, 0.02, 1.0) if i < 2 else 1.0)
	if i == 2:
		node.position.y += 0.06 * sin(_time * 1.6)
		node.rotation.x = 0.03 * sin(_time * 1.3)
	elif far > 0.01:
		node.position.y += 0.05 * absf(sin(_time * 14.0))


## One more piece for this customer: a parcel lands behind them.
func load_up(i: int) -> void:
	if guests[i].is_empty():
		return
	var one := guests[i]
	var parcel := FactoryKit.model("parcel")
	var k: int = one.count
	one.count = k + 1
	if k > 5:
		parcel.free()
		return
	(one.node as Node3D).add_child(parcel)
	parcel.position = Vector3(1.0 + 0.45 * (k % 2), [2.2, 0.55, 0.35][i] + 0.4 * int(k / 4.0), -0.25 + 0.5 * (int(k / 2.0) % 2))
	parcel.scale = Vector3.ZERO
	parcel.create_tween().tween_property(parcel, "scale", Vector3.ONE * 0.7, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if is_instance_valid(one.who):
		one.who.eyes = "happy"


func leave(i: int) -> void:
	if not guests[i].is_empty():
		guests[i].goes = 0.001
		var who: Penguin = guests[i].who
		who.eyes = "happy"
		who.wings = 1.0


func leave_now(i: int) -> void:
	if not guests[i].is_empty():
		(guests[i].node as Node3D).queue_free()
		guests[i] = {}


func here(i: int) -> bool:
	return not guests[i].is_empty() and float(guests[i].goes) == 0.0 and float(guests[i].here) > 0.8


func cheer() -> void:
	for one in workers:
		one.path.clear()
		one.wait = 2.6
		(one.who as Penguin).trick("cheer" if randf() < 0.5 else "hop")


func frame(delta: float) -> void:
	_time += delta
	for i in guests.size():
		var one := guests[i]
		if one.is_empty():
			continue
		one.here = minf(1.0, float(one.here) + delta / 1.6)
		if float(one.goes) > 0.0:
			one.goes = float(one.goes) + delta / 2.2
			if float(one.goes) >= 1.0:
				leave_now(i)
				if not works.orders[i].is_empty():
					come(i)
				continue
		_put(i)
	for one in workers:
		_walk(one, delta)


func _walk(one: Dictionary, delta: float) -> void:
	var who: Penguin = one.who
	var path: Array[Vector2i] = one.path
	var at: Vector2 = one.at
	var goes := false
	if path.is_empty():
		one.wait = float(one.wait) - delta
		if float(one.wait) <= 0.0:
			one.path = _path(Vector2i(at.floor()))
			one.wait = randf_range(2.0, 7.0)
	else:
		if works.thing_at(path[0]):  # something has been built there
			path.clear()
		else:
			var goal := Vector2(path[0]) + Vector2.ONE * 0.5
			var way := goal - at
			var far := STEP * delta
			goes = true
			if way.length() <= far:
				at = goal
				path.pop_front()
			else:
				at += way.normalized() * far
				one.yaw = lerp_angle(float(one.yaw), atan2(way.x, way.y), 1.0 - exp(-9.0 * delta))
			one.walked = float(one.walked) + far / who.scale.x
	if works.thing_at(Vector2i(at.floor())) and path.is_empty():  # oh! somebody has put a machine here
		var best := Vector2i(-1, -1)
		for x in works.size.x:
			for y in works.size.y:
				var cell := Vector2i(x, y)
				if works.thing_at(cell) == null and (best.x < 0 or Vector2(cell).distance_to(at) < Vector2(best).distance_to(at)):
					best = cell
		if best.x >= 0:
			at = Vector2(best) + Vector2.ONE * 0.5
	one.at = at
	who.position = who.position.lerp(Vector3(at.x, 0, at.y), 1.0 - exp(-12.0 * delta))
	who.rotation.y = one.yaw
	who.waddle = lerpf(who.waddle, 1.0 if goes else 0.0, 1.0 - exp(-10.0 * delta))
	who.walked = one.walked


## A short walk over free tiles.
func _path(from: Vector2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var here := from
	var way := randi() % 4
	for i in randi_range(3, 9):
		if randf() < 0.3:
			way = randi() % 4
		var next := here + FactoryBook.WAYS[way]
		if not works.inside(next) or works.thing_at(next):
			way = randi() % 4
			continue
		out.append(next)
		here = next
	return out
