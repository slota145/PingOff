class_name SlideDeep
extends Node3D
## The sea under the belly slide: the penguin jumped into an ice hole and swims below the ice, where nothing can hurt it.
## It follows the same bends as the track above; coins, weeds, corals, fish and a whale.

const FLOOR := -3.2
const ROOF := 6.2
const AHEAD := 60.0
const DEEP := Color(0.05, 0.36, 0.66)
## Fish of one shoal.
const SHOAL := 6

var track: SlideTrack
## Coins to take: {s, u, h, worth, node}, ordered by s.
var coins: Array[Dictionary] = []
var _floor: MeshInstance3D
var _roof: MeshInstance3D
var _plants: Array[Dictionary] = []
var _fish: Array[Dictionary] = []
var _planted := 0.0
var _side := 1.0


## from and to: metres of the track this swim takes.
func build(way: SlideTrack, from: float, to: float) -> void:
	track = way
	for high: float in [FLOOR, ROOF]:
		var plane := MeshInstance3D.new()
		var mesh := PlaneMesh.new()
		mesh.size = Vector2(170, 170)
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/deep.gdshader")
		look.set_shader_parameter("roof", 0.0 if high == FLOOR else 1.0)
		mesh.material = look
		plane.mesh = mesh
		plane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(plane)
		if high == FLOOR:
			_floor = plane
		else:
			_roof = plane
	_planted = from - 6.0
	var k := 0
	var s := from + 7.0
	while s < to - 5.0:
		_coin(s, 1.75 * sin(k * 0.42), 0.5 + 0.35 * sin(k * 0.8))
		s += 2.3
		k += 1
	_coin(maxf(to - 3.0, from + 8.0), 0.0, 0.6, 5)
	for shoal in 2:
		for i in SHOAL:
			var at := Vector2(from + 16.0 + shoal * 22.0 + randf_range(-2.5, 2.5), (6.0 if shoal else -6.0) + randf_range(-1.5, 1.5))
			_swimmer("Fish", at, randf_range(0.2, 3.0), randf_range(1.4, 2.4), -1.0 if shoal else 1.0)
	_swimmer("Whale", Vector2(from + 40.0, -13.0), 1.6, 1.4, 1.0)
	follow(from, 0.0)


func _coin(s: float, u: float, h: float, worth := 1) -> void:
	var node := _thing("Coin", 2.1 if worth > 1 else 1.3)
	node.position = track.place(s, u, h + 0.35)
	coins.append({"s": s, "u": u, "h": h, "worth": worth, "node": node})


func _thing(what: String, size: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = track.model(what)
	node.scale = Vector3.ONE * size
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


func _swimmer(what: String, at: Vector2, high: float, size: float, way: float) -> void:
	var node := _thing(what, size)
	node.rotation.y = PI if way > 0.0 else 0.0  # the models look to the left
	_fish.append({"node": node, "s": at.x, "u": at.y, "h": high, "way": way, "phase": randf() * TAU, "slow": 0.5 if what == "Whale" else 1.6})


## Keeps the sea round the penguin and everything in it moving.
func follow(s: float, time: float) -> void:
	var middle := track.place(s, 0.0)
	_floor.position = Vector3(middle.x, middle.y + FLOOR, middle.z - 45.0)
	_roof.position = Vector3(middle.x, middle.y + ROOF, middle.z - 45.0)
	while _planted < s + AHEAD:
		_planted += randf_range(1.5, 2.6)
		_side = -_side
		var far := randf_range(3.4, 11.0)
		var what: String = ["Weed", "Weed", "Coral", "Coral", "Rock"].pick_random()
		var node := _thing(what, randf_range(0.8, 1.5))
		node.rotation.y = randf_range(-0.6, 0.6)
		_plants.append({"node": node, "s": _planted, "u": _side * far, "weed": what == "Weed"})
	while not _plants.is_empty() and float(_plants[0].s) < s - 8.0:
		(_plants.pop_front().node as Node).queue_free()
	for plant in _plants:
		var node: Node3D = plant.node
		var at := track.place(plant.s, plant.u)
		node.position = Vector3(at.x, middle.y + FLOOR, at.z)
		if plant.weed:
			node.rotation.z = 0.16 * sin(time * 1.6 + float(plant.s))
	for one in _fish:
		var node: Node3D = one.node
		var swum := float(one.slow) * time * float(one.way)
		var at := track.place(one.s, float(one.u) + swum)
		node.position = Vector3(at.x, middle.y + float(one.h) + 0.25 * sin(time * 1.3 + float(one.phase)), at.z)
		node.rotation.x = 0.10 * sin(time * 2.0 + float(one.phase))
	for coin in coins:
		(coin.node as Node3D).rotation.y = 0.75 * sin(time * 3.2 - float(coin.s) * 0.35)


## The coins within reach; they are not kept here any longer.
func take(s: float, u: float, reach: float) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	while not coins.is_empty() and float(coins[0].s) < s - 1.5:
		(coins.pop_front().node as Node).queue_free()
	for coin in coins.duplicate():
		if float(coin.s) - s < maxf(1.0, reach) and absf(float(coin.u) - u) < maxf(1.1, reach):
			found.append(coin)
			coins.erase(coin)
	return found
