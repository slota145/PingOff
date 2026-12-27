class_name FactoryRange
extends Node3D
## The snowy field where inventions are tried out (docs/references/factory_range.jpg). A tap = shoot there. Snowmen, a tower of tins, targets on springs,
## balloons, a wall of ice and a cake: every invention does something else to them. Nothing can go wrong here.

signal cleared
signal hit(at: Vector3)

const G := 13.0
## speed: of the shot, up: how much of an arc, wide: how far it pushes, push: how hard, count and every: how many shots one after another, rest: seconds until the next.
const SHOTS: Dictionary[String, Dictionary] = {
	"blower": {"speed": 22.0, "wide": 0.9, "push": 4.5, "count": 6, "every": 0.09, "rest": 0.75, "sound": "snow_pop"},
	"fisher": {"speed": 26.0, "wide": 1.1, "push": 8.0, "count": 1, "every": 0.0, "rest": 0.8, "sound": "fish_thrust"},
	"catapult": {"speed": 13.0, "wide": 1.9, "push": 6.0, "count": 1, "every": 0.0, "rest": 1.0, "sound": "goofy_throw"},
	"bubbler": {"speed": 6.5, "wide": 1.0, "push": 1.0, "count": 9, "every": 0.10, "rest": 1.3, "sound": "bubble_blow"},
	"glove": {"speed": 20.0, "wide": 1.3, "push": 13.0, "count": 1, "every": 0.0, "rest": 1.1, "sound": "glove_boing"},
	"tickler": {"speed": 11.0, "wide": 1.5, "push": 2.5, "count": 12, "every": 0.045, "rest": 1.2, "sound": "feather_twang"},
	"trumpet": {"speed": 15.0, "wide": 2.6, "push": 9.0, "count": 1, "every": 0.0, "rest": 1.2, "sound": "floe_trumpet"},
	"rainbow": {"speed": 17.0, "wide": 4.2, "push": 12.0, "count": 1, "every": 0.0, "rest": 1.7, "sound": "rocket"},
}
const COLORS: Array[Color] = [Color("#ff5d5d"), Color("#ffb03a"), Color("#ffe14a"), Color("#5fd36a"), Color("#4aa8ff"), Color("#b56bff"), Color("#ff7bd8")]

var gun: Node3D
var kind := ""
var who: Penguin
var camera: Camera3D
## [{kind, node, at, r, down, body: RigidBody3D or null, wobble}]
var targets: Array[Dictionary] = []
var shots: Array[Dictionary] = []
var _queue: Array[Dictionary] = []
var _rest := 0.0
var _aim := Vector3(0, 1, -9)
var _kick := 0.0
var _over := 0.0
var _time := 0.0
var _yaw := 0.0
var _bits: CPUParticles3D
var _marks: Array[Node3D] = []
var _rope: MeshInstance3D
var _sun: DirectionalLight3D


func build(camera_: Camera3D, species: String) -> void:
	camera = camera_
	var land := FactoryKit.model("range_field")
	add_child(land)
	for part: Node3D in land.find_children("Smoke*", "Node3D", true, false):
		var smoke := FactoryView.smoke()
		smoke.scale_amount_min = 2.2
		smoke.scale_amount_max = 2.6
		part.add_child(smoke)
	var ground := StaticBody3D.new()
	var flat := CollisionShape3D.new()
	flat.shape = WorldBoundaryShape3D.new()
	ground.add_child(flat)
	add_child(ground)
	who = Slide._penguin(species)
	who.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[species]
	who.scale = Vector3.ONE * clampf(1.55 / (float(shape.head_z) + float(shape.head)), 0.3, 1.9)
	who.position = Vector3(-1.05, 0, 0.75)
	who.rotation.y = PI
	add_child(who)
	if WearHead.fits(species, "hardhat"):
		WearHead.put(who, "hardhat")
	_bits = CPUParticles3D.new()
	_bits.emitting = false
	_bits.one_shot = true
	_bits.explosiveness = 0.95
	_bits.amount = 34
	_bits.lifetime = 1.1
	_bits.direction = Vector3.UP
	_bits.spread = 70.0
	_bits.initial_velocity_min = 2.5
	_bits.initial_velocity_max = 6.0
	_bits.gravity = Vector3(0, -9, 0)
	_bits.scale_amount_min = 0.5
	_bits.scale_amount_max = 1.3
	var bit := BoxMesh.new()
	bit.size = Vector3(0.13, 0.13, 0.03)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	bit.material = look
	_bits.mesh = bit
	_rope = MeshInstance3D.new()
	var rod := CylinderMesh.new()
	rod.top_radius = 0.045
	rod.bottom_radius = 0.045
	rod.height = 1.0
	rod.radial_segments = 6
	rod.rings = 1
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color("#8d98a8")
	rod.material = steel
	_rope.mesh = rod
	_rope.hide()
	add_child(_rope)
	stand_up()


func choose(what: String) -> void:
	if kind == what:
		return
	kind = what
	if gun:
		gun.queue_free()
	gun = FactoryKit.model(what)
	add_child(gun)
	gun.scale = Vector3.ONE * 0.4
	gun.create_tween().tween_property(gun, "scale", Vector3.ONE * 1.15, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_queue.clear()


# --- the things to hit ---

func stand_up() -> void:
	_over = 0.0
	for one in targets:
		if is_instance_valid(one.node):
			(one.node as Node3D).queue_free()
	for mark in _marks:
		if is_instance_valid(mark):
			mark.queue_free()
	_marks.clear()
	targets.clear()
	_target("snowman", Vector3(-3.7, 0, -5.6), 0.8)
	_target("snowman", Vector3(6.3, 0, -8.0), 0.8)
	_target("target", Vector3(-5.9, 0, -8.6), 0.9)
	_target("target", Vector3(4.0, 0, -4.8), 0.9)
	_target("balloon", Vector3(-2.1, 2.2, -8.0), 0.6)
	_target("balloon", Vector3(-1.3, 2.9, -8.4), 0.6)
	_target("balloon", Vector3(8.4, 2.8, -10.5), 0.6)
	_target("cake", Vector3(-9.2, 0, -11.0), 1.4)
	var table := FactoryKit.model("table")
	table.position = Vector3(1.0, 0, -7.0)
	add_child(table)
	_marks.append(table)
	var body := StaticBody3D.new()
	var box := CollisionShape3D.new()
	var top := BoxShape3D.new()
	top.size = Vector3(2.4, 0.70, 1.1)
	box.shape = top
	box.position.y = 0.35
	body.add_child(box)
	table.add_child(body)
	var n := 0
	for row in 4:
		for k in 4 - row:
			_rigid(["tin", "tin_b", "tin_c"][n % 3], Vector3(1.0 + (k - (3 - row) / 2.0) * 0.46, 0.71 + row * 0.49, -7.0), Vector3(0.40, 0.48, 0.40))
			n += 1
	for row in 3:
		for k in 5 - row:
			_rigid("block", Vector3(0.6 + (k - (4 - row) / 2.0) * 0.92, 0.01 + row * 0.59, -11.5), Vector3(0.86, 0.58, 0.6), n)
			n += 1


func _target(what: String, at: Vector3, r: float) -> void:
	var node := FactoryKit.model(what)
	node.position = at
	if what == "balloon":
		FactoryKit.tinted(node, COLORS[targets.size() % 7])
	add_child(node)
	node.scale = Vector3.ZERO
	node.create_tween().tween_property(node, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	targets.append({"kind": what, "node": node, "at": at + Vector3(0, {"balloon": 0.6, "target": 1.35}.get(what, 1.0), 0), "r": r, "down": false, "body": null, "wobble": 0.0})


## The origin of these models is at the bottom, the body turns round its middle.
func _rigid(what: String, at: Vector3, size: Vector3, tint := -1) -> void:
	var body := RigidBody3D.new()
	body.mass = 0.4
	body.freeze = true
	body.position = at + Vector3(0, size.y / 2.0, 0)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var node := FactoryKit.model(what)
	var low := INF
	var high := -INF
	for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var aabb := part.transform * part.get_aabb()
		low = minf(low, aabb.position.y)
		high = maxf(high, aabb.end.y)
	if low < INF:
		node.position.y = -(low + high) / 2.0
	if what == "block":
		FactoryKit.tinted(node, [Color("#ff9ec4"), Color("#8fe0c8"), Color("#a8c8ff"), Color("#c9a6ff")][tint % 4])
	body.add_child(node)
	add_child(body)
	targets.append({"kind": what, "node": body, "at": body.position, "r": 0.4, "down": false, "body": body, "wobble": 0.0, "tint": tint})


func _wake() -> void:
	for one in targets:
		if one.body and is_instance_valid(one.body) and (one.body as RigidBody3D).freeze:
			(one.body as RigidBody3D).freeze = false


# --- shooting ---

## The place in the field under this point of the screen.
func find(at: Vector2) -> Vector3:
	var from := camera.project_ray_origin(at)
	var way := camera.project_ray_normal(at)
	var best := INF
	var out := Vector3.INF
	for one in targets:
		if one.down or not is_instance_valid(one.node):
			continue
		var middle: Vector3 = (one.node as Node3D).global_position if one.body else to_global(one.at)
		var t := (middle - from).dot(way)
		if t > 0.0 and (from + way * t).distance_to(middle) < float(one.r) * 1.3 and t < best:
			best = t
			out = to_local(middle)
	if out != Vector3.INF:
		return out
	if way.y < -0.02:
		var t := (0.3 - from.y) / way.y
		if t < 45.0:
			return to_local(from + way * t)
	return to_local(from + way * 26.0)


func shoot(at: Vector3) -> bool:
	if kind == "" or not is_instance_valid(gun):
		return false
	_aim = at
	if _rest > 0.0:
		return false
	var how := SHOTS[kind]
	_rest = how.rest
	_yaw = atan2(-(_aim.x), -(_aim.z))
	for i: int in how.count:
		_queue.append({"wait": i * float(how.every), "kind": kind, "aim": at})
	Sounds.play(self, how.sound, -5.0, randf_range(0.95, 1.05))
	who.wings = 0.6
	return true


func _muzzle() -> Vector3:
	var node := gun.find_child("Muzzle", true, false) as Node3D
	return to_local(node.global_position) if node else Vector3(0, 1, -0.8)


func _fly(what: String, aim: Vector3) -> void:
	var how := SHOTS[what]
	var from := _muzzle()
	var node: Node3D
	var spread := 0.0
	var pull := G
	match what:
		"blower":
			node = _ball(0.20, Color("#f7fcff"))
			spread = 0.45
		"fisher":
			node = FactoryKit.model("good_fish")
			node.scale = Vector3.ONE * 3.2
			pull = 0.0
		"catapult":
			node = FactoryKit.model("good_cream")
			node.scale = Vector3.ONE * 2.4
		"bubbler":
			node = _ball(randf_range(0.22, 0.48), Color(0.40, 0.78, 1.0, 0.50))
			spread = 1.6
			pull = 0.0
		"glove":
			var hand := gun.find_child("Shot", true, false) as Node3D
			node = Node3D.new()
			if hand:
				var copy := hand.duplicate() as Node3D
				copy.transform = Transform3D(hand.basis, Vector3.ZERO)
				copy.show()  # the one on the invention is hidden just now
				node.add_child(copy)
			node.scale = Vector3.ONE * 1.5
			pull = 0.0
		"tickler":
			node = FactoryKit.model("good_feathers")
			node.scale = Vector3.ONE * randf_range(1.0, 1.7)
			spread = 1.5
			pull = 2.0
		"trumpet":
			node = _ring()
			pull = 0.0
		_:
			var rocket := gun.find_child("Shot", true, false) as Node3D
			node = Node3D.new()
			if rocket:
				var copy := rocket.duplicate() as Node3D
				copy.transform = Transform3D(rocket.basis, Vector3.ZERO)
				copy.show()  # the one on the invention is hidden just now
				node.add_child(copy)
			node.scale = Vector3.ONE * 1.5
			pull = 7.0
	add_child(node)
	node.position = from
	var goal := aim + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.7), randf_range(-1, 1)) * spread
	var way := goal - from
	var time := maxf(way.length() / float(how.speed), 0.12)
	var speed := way / time + Vector3(0, pull * time / 2.0, 0)
	if speed.length() > 0.1 and what != "bubbler":
		node.basis = Basis.looking_at(speed.normalized(), Vector3.UP if absf(speed.normalized().y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(node.scale)
		if what in ["fisher"]:
			node.rotate_object_local(Vector3.UP, -PI / 2.0)
	shots.append({"kind": what, "node": node, "from": from, "speed": speed, "pull": pull, "age": 0.0, "life": time * (1.6 if what in ["blower", "catapult", "rainbow"] else 1.0) + (1.6 if what == "bubbler" else 0.0), "time": time, "hit": {}, "trail": 0.0})


func _ball(r: float, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = r
	ball.height = r * 2.0
	ball.radial_segments = 14
	ball.rings = 7
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	if color.a < 1.0:
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		look.rim_enabled = true
		look.cull_mode = BaseMaterial3D.CULL_BACK
	ball.material = look
	node.mesh = ball
	return node


func _ring() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var ring := TorusMesh.new()
	ring.inner_radius = 0.42
	ring.outer_radius = 0.55
	ring.rings = 24
	ring.ring_segments = 6
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = COLORS[randi() % COLORS.size()]
	ring.material = look
	node.mesh = ring
	var holder := MeshInstance3D.new()
	holder.add_child(node)
	node.rotation.x = PI / 2.0
	return holder


func burst(at: Vector3, colors: Array[Color], count := 26, big := 1.0) -> void:
	for color in colors:
		var bits: CPUParticles3D = _bits.duplicate()
		bits.amount = maxi(4, count / colors.size())
		bits.color = color
		bits.position = at
		bits.scale_amount_min = 0.5 * big
		bits.scale_amount_max = 1.4 * big
		add_child(bits)
		bits.emitting = true
		bits.finished.connect(bits.queue_free)


## Everything round this point gets it. way = where the shot was going.
func blast(what: String, at: Vector3, way: Vector3, done: Dictionary) -> bool:
	var how := SHOTS[what]
	var any := false
	for i in targets.size():
		var one := targets[i]
		if done.has(i) or not is_instance_valid(one.node):
			continue
		var there: Vector3 = (one.node as Node3D).position if one.body else one.at
		var far := there.distance_to(at)
		if far > float(how.wide) + float(one.r):
			continue
		done[i] = true
		any = true
		if one.body:
			_wake()
			var body: RigidBody3D = one.body
			var push := (there - at).normalized() * 0.6 + way.normalized() * 0.8 + Vector3(0, 0.45, 0)
			var hard := float(how.push) * (1.0 - 0.5 * far / (float(how.wide) + float(one.r)))
			if what == "bubbler":
				_lift(one)
			else:
				body.apply_central_impulse(push * hard * 0.4)
				body.apply_torque_impulse(Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * hard * 0.03)
				_fell(one)
		elif not one.down:
			_knock(one, what, way)
	return any


## A tin in a bubble flies away slowly.
func _lift(one: Dictionary) -> void:
	var body: RigidBody3D = one.body
	body.freeze = true
	body.add_child(_ball(0.48, Color(0.40, 0.78, 1.0, 0.45)))
	var fly := body.create_tween()
	fly.tween_property(body, "position", body.position + Vector3(randf_range(-1.5, 1.5), 6.5, randf_range(-1, 1)), 3.0).set_trans(Tween.TRANS_SINE)
	fly.tween_callback(func() -> void:
		Sounds.play(self, "bubble_pop", -10.0, randf_range(0.9, 1.3))
		body.hide())
	_fell(one)


func _fell(one: Dictionary) -> void:
	if one.down:
		return
	one.down = true
	Sounds.play(self, "cans" if (one.kind as String).begins_with("tin") else "blocks", -14.0, randf_range(0.9, 1.25))
	hit.emit((one.node as Node3D).global_position)


func _knock(one: Dictionary, what: String, way: Vector3) -> void:
	one.down = true
	var node: Node3D = one.node
	hit.emit(to_global(one.at))
	match one.kind:
		"balloon":
			burst(one.at, [COLORS[randi() % 7], COLORS[randi() % 7]] as Array[Color], 18)
			Sounds.play(self, "party_popper", -9.0, 1.3)
			node.hide()
		"snowman":
			var head := node.find_child("Head", true, false) as Node3D
			var pot := node.find_child("Pot", true, false) as Node3D
			Sounds.play(self, "giggle" if what == "tickler" else "snow_hit", -5.0)
			burst(one.at, [Color.WHITE, Color("#dcefff")] as Array[Color], 22)
			if what == "tickler":  # it laughs until it falls over
				var laugh := node.create_tween()
				for k in 6:
					laugh.tween_property(node, "rotation:z", 0.16 if k % 2 else -0.16, 0.12)
				laugh.tween_property(node, "rotation:x", -PI / 2.0, 0.4).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
				return
			for part: Node3D in [pot, head]:
				if part:
					_throw(part, way, 3.4 if part == pot else 2.0)
			if pot:
				Sounds.play(self, "clank" if ResourceLoader.exists("res://assets/sounds/clank.ogg") else "shield_dong", -12.0, 1.4)
		"target":
			Sounds.play(self, "ball_catch", -4.0)
			Sounds.play(self, "gold_ting", -8.0)
			burst(one.at, [COLORS[0], COLORS[2], COLORS[4]] as Array[Color], 24)
			var board := node.find_child("Board", true, false) as Node3D
			if board:
				var swing := board.create_tween()
				for a: float in [1.1, -0.9, 0.7, -0.5, 0.3, -0.15, 0.0]:
					swing.tween_property(board, "rotation:x", -a, 0.16).set_trans(Tween.TRANS_SINE)
		"cake":
			Sounds.play(self, "pancake_splat", -3.0)
			burst(one.at, [Color("#fff4dc"), Color("#ff9ac0"), Color("#e33b4a")] as Array[Color], 40, 1.6)
			var top := node.find_child("Top", true, false) as Node3D
			if top:
				_throw(top, way, 2.6)


## A loose part flies in an arc and lies still.
func _throw(part: Node3D, way: Vector3, far: float) -> void:
	var from := part.position
	var goal := from + part.get_parent_node_3d().global_basis.inverse() * (Vector3(way.x, 0, way.z).normalized() * far + Vector3(randf_range(-0.8, 0.8), 0, 0))
	goal.y = 0.1
	var fly := part.create_tween()
	fly.tween_method(func(t: float) -> void:
		part.position = from.lerp(goal, t) + Vector3(0, 6.0 * t * (1.0 - t), 0)
		part.rotation = Vector3(-7.0 * t, 2.0 * t, 1.5 * t), 0.0, 1.0, 0.9)


func frame(delta: float) -> void:
	_time += delta
	_rest = maxf(0.0, _rest - delta)
	_turn_gun(delta)
	for order: Dictionary in _queue.duplicate():
		order.wait = float(order.wait) - delta
		if float(order.wait) <= 0.0:
			_queue.erase(order)
			_kick = 1.0
			_fly(order.kind, order.aim)
	for shot: Dictionary in shots.duplicate():
		_move(shot, delta)
	who.wings = maxf(0.0, who.wings - delta * 0.8)
	for one in targets:
		if one.kind == "balloon" and not one.down:
			(one.node as Node3D).position = (one.at as Vector3) + Vector3(0, -0.6, 0) + Vector3(0.12 * sin(_time * 0.9 + one.at.x), 0.12 * sin(_time * 1.3 + one.at.x * 2.0), 0)
		elif one.body and is_instance_valid(one.body) and not one.down and (one.body as Node3D).position.distance_to(one.at) > 0.35:
			_fell(one)
	if _over > 0.0:
		_over -= delta
		if _over <= 0.0:
			stand_up()
	elif not targets.is_empty() and targets.all(func(one: Dictionary) -> bool: return one.down):
		_over = 3.0
		who.trick("cheer")
		who.eyes = "happy"
		cleared.emit()


func left() -> int:
	return targets.filter(func(one: Dictionary) -> bool: return not one.down).size()


func _turn_gun(delta: float) -> void:
	if not is_instance_valid(gun):
		return
	gun.rotation.y = lerp_angle(gun.rotation.y, _yaw, 1.0 - exp(-16.0 * delta))
	who.position = Vector3(-1.05, 0, 0.75).rotated(Vector3.UP, gun.rotation.y)
	who.rotation.y = PI + gun.rotation.y
	_kick = maxf(0.0, _kick - delta * 3.0)
	gun.position = Vector3(sin(gun.rotation.y), 0, cos(gun.rotation.y)) * 0.22 * _kick
	var spoon := gun.find_child("Spoon", true, false) as Node3D
	if spoon:
		spoon.rotation.x = -1.9 * smoothstep(0.0, 0.5, _kick)
	var barrel := gun.find_child("Aim", true, false) as Node3D
	if barrel:
		barrel.rotation.x = lerpf(barrel.rotation.x, _lift_of(), 1.0 - exp(-14.0 * delta))
	var coil := gun.find_child("Coil", true, false) as Node3D
	if coil:
		coil.scale.z = 0.5 + 0.9 * _kick
	for part: Node3D in gun.find_children("Spin*", "Node3D", true, false):
		var axis := Vector3.RIGHT if part.name.begins_with("SpinX") else Vector3.UP if part.name.begins_with("SpinY") else Vector3.BACK
		part.rotate_object_local(axis, delta * (1.0 + 14.0 * _kick))
	var shot := gun.find_child("Shot", true, false) as Node3D
	if shot:
		shot.visible = shots.is_empty() and _rest < 0.4


## How high the barrel looks.
func _lift_of() -> float:
	if kind == "" or kind == "catapult":
		return 0.0
	var how := SHOTS[kind]
	var way := _aim - Vector3(0, 0.7, 0)
	var flat := maxf(Vector2(way.x, way.z).length(), 1.0)
	var pull := G if kind == "blower" else 7.0 if kind == "rainbow" else 0.0
	return clampf(atan2(way.y + pull * pow(flat / float(how.speed), 2.0) / 2.0, flat), -0.1, 0.8)


func _move(shot: Dictionary, delta: float) -> void:
	var node: Node3D = shot.node
	shot.age = float(shot.age) + delta
	var t: float = shot.age
	var speed: Vector3 = shot.speed
	var pull: float = shot.pull
	var at: Vector3 = (shot.from as Vector3) + speed * minf(t, float(shot.life)) - Vector3(0, pull * t * t / 2.0, 0)
	var what: String = shot.kind
	var ends := false
	match what:
		"bubbler":
			at.y += 0.25 * sin(t * 3.0 + node.get_index()) + maxf(0.0, t - float(shot.time)) * 0.9
			node.scale = Vector3.ONE * minf(1.0, 0.3 + t * 2.0)
		"tickler":
			at += Vector3(sin(t * 5.0 + node.get_index()), 0.4 * sin(t * 7.0), 0) * 0.35
			node.rotation += Vector3(3, 2, 4) * delta
		"trumpet":
			node.scale = Vector3.ONE * (0.6 + t * 4.2)
			shot.trail = float(shot.trail) - delta
			if float(shot.trail) <= 0.0:
				shot.trail = 0.10
				burst(at, [COLORS[randi() % 7], COLORS[randi() % 7]] as Array[Color], 10)
		"catapult":
			node.rotation.x -= delta * 7.0
		"rainbow":
			shot.trail = float(shot.trail) - delta
			if float(shot.trail) <= 0.0:
				shot.trail = 0.03
				_rainbow(at, speed)
			var now := speed - Vector3(0, pull * t, 0)
			node.basis = Basis.looking_at(now.normalized()) * Basis.from_scale(Vector3.ONE * 1.5)
		"fisher", "glove":
			var part := clampf(t / float(shot.time), 0.0, 1.0)
			if t > float(shot.time):  # and back again
				part = clampf(2.0 - (t - float(shot.time)) / 0.35 - 1.0, 0.0, 1.0)
				ends = part <= 0.0
			at = (shot.from as Vector3) + speed * float(shot.time) * part
			_line(shot.from, at, what == "glove")
	node.position = at
	var hits := blast(what, at, speed, shot.hit) if not (what in ["fisher", "glove"] and t > float(shot.time)) else false
	if what in ["blower", "catapult", "rainbow"] and (hits or at.y < 0.12 or t > float(shot.life)):
		ends = true
		_land(what, at)
	elif what in ["bubbler", "tickler", "trumpet"] and t > float(shot.life):
		ends = true
		if what == "bubbler":
			Sounds.play(self, "bubble_pop", -14.0, randf_range(0.9, 1.4))
	if ends:
		if what in ["fisher", "glove"]:
			_rope.hide()
		shots.erase(shot)
		node.queue_free()


func _land(what: String, at: Vector3) -> void:
	match what:
		"blower":
			burst(at, [Color.WHITE] as Array[Color], 8, 0.8)
			Sounds.play(self, "snow_hit", -12.0, randf_range(1.0, 1.3))
		"catapult":
			burst(at, [Color("#fff4dc"), Color("#e33b4a")] as Array[Color], 26, 1.3)
			Sounds.play(self, "pancake_splat", -4.0)
			var blob := FactoryKit.model("cream_blob")
			blob.position = Vector3(at.x, 0.02, at.z)
			add_child(blob)
			_marks.append(blob)
			if _marks.size() > 12 and is_instance_valid(_marks[1]):
				_marks[1].queue_free()
				_marks.remove_at(1)
			blob.rotation.x = -PI / 2.0
			blob.scale = Vector3(4.0, 4.0, 0.5)
			blob.create_tween().tween_property(blob, "scale", Vector3.ONE * 2.6, 0.4).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
		"rainbow":
			burst(at + Vector3(0, 0.6, 0), COLORS, 70, 1.8)
			Sounds.play(self, "fireworks", -3.0)


## A piece of the rainbow behind the rocket: seven little stripes that fade.
func _rainbow(at: Vector3, speed: Vector3) -> void:
	var piece := MeshInstance3D.new()
	var bands := SurfaceTool.new()
	bands.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := Vector3(-speed.z, 0, speed.x).normalized() * 0.13
	var back := -speed.normalized() * 0.62
	for i in 7:
		bands.set_color(COLORS[i] if i < 6 else COLORS[6])
		var a := side * (i - 3.5)
		var b := side * (i - 2.5)
		for p: Vector3 in [a, b, b + back, a, b + back, a + back]:
			bands.add_vertex(p)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	bands.set_material(look)
	piece.mesh = bands.commit()
	piece.position = at
	add_child(piece)
	var fade := piece.create_tween()
	fade.tween_interval(0.5)
	fade.tween_property(piece, "scale", Vector3(1, 0.01, 1) * 0.05, 0.4)
	fade.tween_callback(piece.queue_free)


func _line(from: Vector3, to: Vector3, thick: bool) -> void:
	var way := to - from
	if way.length() < 0.05:
		_rope.hide()
		return
	_rope.show()
	var up := way.normalized()
	var side := up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.UP).normalized()
	var fat := 3.0 if thick else 1.0
	_rope.transform = Transform3D(Basis(side * fat, up * way.length(), side.cross(up) * fat), (from + to) / 2.0)
