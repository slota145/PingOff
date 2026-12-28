extends SceneTree
## Measures on the models how high every penguin has to be when it lies on its belly or stands on its head in the victory dances
## (DanceMoves.HELD) -> assets/models/dance/fit.json. Run after a new penguin or after changing those poses:
## godot --headless --path . --fixed-fps 30 -s res://tools/trail/dance_fit.gd
## With names of species after "--" it writes nothing, but tells where in the dances they sink or float.

static var _points: Dictionary[Mesh, PackedVector3Array] = {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var moves: GDScript = load("res://scripts/world/tricks/dances.gd")
	var held: Dictionary = moves.get_script_constant_map()["HELD"]
	var only := OS.get_cmdline_user_args()
	var out := {}
	for species: String in (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"]:
		if not only.is_empty() and not species in only:
			continue
		var who: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
		who.species = species
		who.playful = false
		root.add_child(who)
		who.set_process(false)
		who._time = 0.0  # (the same breath every time)
		out[species] = {}
		for what: String in held:
			var m: RefCounted = (load("res://scripts/world/penguin_move.gd") as GDScript).new()
			m.free_wings = true
			m.to(0.01, held[what])
			m.wait(3.0)
			who.calm()
			who._move = m
			who.busy = true
			for i in 60:
				who._process(1.0 / 30.0)
			if what == "sway":
				var part := 1.0
				while part > 0.3 and minf(lowest(who), _other_side(who)) < -0.02:
					part -= 0.05
					_bend(who, {PenguinMove.Channel.TILT: held[what].tilt * part})
				_bend(who, {PenguinMove.Channel.TILT: held[what].tilt * part})
				out[species][what] = snappedf(part, 0.01)
				continue
			out[species][what] = snappedf(-lowest(who, "rest" if what == "head" else ""), 0.001)
			if what == "head":  # the wings go nearly as low as the head: it also rocks
				var lift: float = held[what].lift
				while lift > 1.2 and lowest(who, "wings") < lowest(who, "rest") + 0.12:
					lift -= 0.05
					_bend(who, {PenguinMove.Channel.LIFT_L: lift, PenguinMove.Channel.LIFT_R: lift})
				out[species]["wings"] = snappedf(lift, 0.01)
		if not only.is_empty():
			print("%s %s" % [species, out[species]])
			for what: String in (load("res://scripts/world/penguin_tricks.gd") as GDScript).get_script_constant_map()["DANCES"]:
				who.trick(what)
				var line := ""
				for i in 119:
					who._process(1.0 / 30.0)
					line += " %d" % roundi(lowest(who) * 100.0) if i % 10 else " |%d" % roundi(lowest(who) * 100.0)
				print("  %-13s%s" % [what, line])
		who.free()
	if only.is_empty():
		var file := FileAccess.open("res://assets/models/dance/fit.json", FileAccess.WRITE)
		file.store_string(JSON.stringify(out, "\t") + "\n")
		file.close()
		print("measured: %d" % out.size())
	quit()


## The pose again with other numbers in some channels.
static func _bend(who: Node3D, numbers: Dictionary) -> void:
	for channel: int in numbers:
		who._trick[channel] = numbers[channel]
	who._c = who._trick.duplicate()
	who._apply(0.0)


static func _other_side(who: Node3D) -> float:
	var turned := {}
	for channel: int in [PenguinMove.Channel.TILT, PenguinMove.Channel.SHIFT_X]:
		turned[channel] = -who._trick[channel]
	_bend(who, turned)
	return lowest(who)


## The lowest point of the full model above the ground of the penguin; soft things that dangle and flames do not count.
## what: everything, only the "wings", or the "rest" without them.
static func lowest(who: Node3D, what := "") -> float:
	var low := INF
	var model: Node3D = who._full.model
	var back := who.global_transform.affine_inverse()
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not node.is_visible_in_tree() or _soft(node, model):
			continue
		var wing: bool = who._wing[0].is_ancestor_of(node) or who._wing[1].is_ancestor_of(node) or node in who._wing
		if what == "wings" and not wing or what == "rest" and wing:
			continue
		var space := back * node.global_transform
		for p in _hull(node.mesh):
			low = minf(low, (space * p).y)
	return low


static func _soft(node: Node, model: Node) -> bool:
	while node != model and node != null:
		if node.name.begins_with("Sway") or node.name.begins_with("Flame") or node.name.begins_with("Spin"):
			return true
		node = node.get_parent()
	return false


## The outermost points of a mesh in many directions: enough to know how low it reaches.
static func _hull(mesh: Mesh) -> PackedVector3Array:
	if not _points.has(mesh):
		var all := mesh.get_faces()
		var out := PackedVector3Array()
		for i in 90 if not all.is_empty() else 0:
			var high := 1.0 - 2.0 * (i + 0.5) / 90.0
			var way := Vector3(sqrt(1.0 - high * high) * cos(i * 2.39996), high, sqrt(1.0 - high * high) * sin(i * 2.39996))
			var best := all[0]
			for p in all:
				if p.dot(way) > best.dot(way):
					best = p
			if not best in out:
				out.append(best)
		_points[mesh] = out
	return _points[mesh]
