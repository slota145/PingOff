extends "res://tests/test_base.gd"
## Victory dances (scripts/world/tricks/dances.gd): every species does all eight, they begin and end in the usual pose, nobody sinks into the
## ground or hangs above it, and the guitar and the balls are gone afterwards, also when the dance is cut off.

const DELTA := 1.0 / 30.0
const CHANNELS_TURN: Array[String] = ["PITCH", "YAW", "ROLL", "SPIN", "WHIRL"]

var _stage: Node3D
var _fit: GDScript
var _dances: Array
var _gear: GDScript
var _channels: Array


func run() -> void:
	seed(5)
	_stage = Node3D.new()
	root.add_child(_stage)
	_fit = load("res://tools/trail/dance_fit.gd")
	_dances = (load("res://scripts/world/penguin_tricks.gd") as GDScript).get_script_constant_map()["DANCES"]
	_gear = load("res://scripts/world/tricks/dance_gear.gd")
	_channels = (load("res://scripts/world/penguin_move.gd") as GDScript).get_script_constant_map()["Channel"].keys()
	check(_dances.size() == 8, "eight dances")
	var species: Array = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys()
	var measured: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/dance/fit.json"))
	check(species.all(func(who: String) -> bool: return measured.has(who)), "all are measured (tools/trail/dance_fit.gd)")
	for who: String in species:
		_everything(who)
	await _cut_off("kaniek", false)
	await _cut_off("gocha", true)
	await _twins()
	for id: String in _dances:
		check(ResourceLoader.exists("res://assets/ui/%s.png" % id), "a card of %s" % id)


func _penguin(species: String, light := false, adaptive := false) -> Node3D:
	var out: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
	out.species = species
	out.playful = false
	out.light = light
	out.adaptive = adaptive
	_stage.add_child(out)
	out.set_process(false)  # the test moves the time
	out._process(0.001)
	return out


func _things(who: Node3D) -> int:
	var out := 0
	for node in who._pose.get_children():
		out += int(node.get_script() == _gear and not node.is_queued_for_deletion())
	return out


## Everything that a trick adds is zero.
func _plain(who: Node3D) -> bool:
	for number: float in who._trick:
		if absf(number) > 0.001:
			return false
	return who._pose.transform.is_equal_approx(Transform3D.IDENTITY)


func _everything(species: String) -> void:
	var who := _penguin(species)
	var size := float(who.SHAPES[species]["head_z"]) / 1.2
	var bad := ""
	for what: String in _dances:
		for i in 12:  # (the pose of the last one fades)
			who._process(DELTA)
		who.trick(what)
		if not who.busy:
			bad += " %s does not start;" % what
			continue
		var move: RefCounted = who._move
		if not is_equal_approx(move.length, 4.0):
			bad += " %s is %.2f s long;" % [what, move.length]
		var first := PackedFloat32Array()
		first.resize(who._trick.size())
		var last := first.duplicate()
		move.pose_at(0.0, first)
		move.pose_at(move.length, last)
		for i in last.size():
			var name: String = _channels[i]
			var end := wrapf(last[i], -PI, PI) if name in CHANNELS_TURN else last[i]
			if absf(end) > 0.001 or absf(first[i]) > 0.001:
				bad += " %s: %s is not back;" % [what, name]
		var carried := what in ["dance_guitar", "dance_juggle"]
		var low := INF
		var high := -INF
		for i in 121:
			who._process(DELTA)
			if i == 45 and _things(who) != int(carried):
				bad += " %s: %d things;" % [what, _things(who)]
			if i % 2 == 0 or what in ["dance_head", "dance_top"]:
				var now: float = _fit.lowest(who)
				low = minf(low, now)
				if i > 35 and i < 88 and what != "dance_star":
					high = maxf(high, now)
		if low < -0.045:
			bad += " %s sinks %.2f m;" % [what, -low]
		if high > 0.11 * maxf(size, 0.8):
			bad += " %s hangs %.2f m above the ground;" % [what, high]
		who._process(DELTA)
		if who.busy or not _plain(who) or _things(who) > 0:
			bad += " %s leaves something behind;" % what
	check(bad == "", "%s dances%s" % [species, bad])
	who.free()


## Another trick, another stance, a call to stop, leaving the scene: at any time.
func _cut_off(species: String, light: bool) -> void:
	var bad := ""
	for what: String in _dances:
		for ending in 4:
			var who := _penguin(species, light)
			who.trick(what)
			for i in 20 + 17 * ending:
				who._process(DELTA)
			match ending:
				0: who.trick("hop")
				1: who.stance = "belly"
				2: who.calm()
				3:
					who.trick(what)  # the same one once more, from the beginning
					if _things(who) != int(what in ["dance_guitar", "dance_juggle"]):
						bad += " %s: %d things after a new start;" % [what, _things(who)]
					who._process(DELTA)
					_stage.remove_child(who)
					who.queue_free()
					await wait_frames(2)
					continue
			if _things(who) > 0:
				bad += " %s keeps its things (%d);" % [what, ending]
			for i in 60:
				who._process(DELTA)
			if ending != 0 and not _plain(who):
				bad += " %s does not fade (%d);" % [what, ending]
			await wait_frames(1)
			if who._pose.get_children().any(func(node: Node) -> bool: return node.get_script() == _gear):
				bad += " %s: the things are not freed (%d);" % [what, ending]
			who.free()
	check(bad == "", "%s can be stopped at any time%s" % [species, bad])


## The light twin dances the same, and the guitar stays when the models change.
func _twins() -> void:
	var bad := ""
	for species: String in ["kaniek", "chick", "fijap", "king"]:
		var full := _penguin(species)
		var light := _penguin(species, true)
		for what: String in _dances:
			for who: Node3D in [full, light]:
				who._time = 0.0
				who.trick(what)
				for i in 52:
					who._process(DELTA)
			for part: String in ["Head", "WingL", "FootR"]:
				if full.part(part).global_position.distance_to(light.part(part).global_position) > 0.03:
					bad += " %s %s: %s;" % [species, what, part]
		full.free()
		light.free()
	check(bad == "", "the light twins dance the same%s" % bad)
	var camera := Camera3D.new()
	_stage.add_child(camera)
	camera.make_current()
	var who := _penguin("kaniek", false, true)
	camera.position = Vector3(0, 0.7, 4)
	who.trick("dance_guitar")
	for i in 30:
		who._process(DELTA)
	camera.position.z = 11.0
	for i in 20:
		who._process(DELTA)
	check(who.is_light() and _things(who) == 1 and who._gear.is_visible_in_tree(), "far away the light twin plays the guitar")
	who.free()
	camera.free()
