class_name FlockView
extends Node3D
## Shows the run (FlockRun): gates, obstacles, coins, the crowd, the leader and those who fell into the snow. s metres of the road = z -s.

const AHEAD := 125.0
const GATE := {"plus": "plus", "more": "more", "twice": "more", "minus": "minus", "gold": "gold", "rainbow": "rainbow"}
const EDGE := {"plus": "#1c7a3a", "more": "#1b5fa8", "twice": "#1b5fa8", "minus": "#a8242c", "gold": "#a86a10", "rainbow": "#6a3fa8"}
## The tall front one of the crowd is a real penguin with clothes.
const LEADER := 1.12
## Penguins of the crowd are a little smaller, so that everybody can be seen.
const SMALL := 0.84
const FALLEN := 40


class Fallen:
	var who := ""
	var at := Vector3.ZERO
	var speed := Vector3.ZERO
	var turn := 0.0
	var spin := 0.0
	var time := 0.0
	var ground := 0.0
	var wet := false
	var down := false


var run: FlockRun
var crowd: FlockCrowd
var leader: Penguin
## The finale draws the crowd itself.
var hands_off := false
var _shown: Dictionary[FlockItem, Node3D] = {}
var _pool: Dictionary[String, Array] = {}
var _next := 0
## Kept so that they stay in the memory.
var _ready_made: Array[Node3D] = []
var _textures: Array[Texture2D] = []
var _coins: MultiMesh
var _coin_points := PackedFloat32Array()
var _flying: Array[Dictionary] = []
var _fallen: Array[Fallen] = []
var _time := 0.0
var _feet: CPUParticles3D
var _shield: MeshInstance3D
var _magnet: Node3D
var _size := 1.0
var _breeze: CPUParticles3D


func build(play: FlockRun) -> void:
	run = play
	crowd = FlockCrowd.new()
	add_child(crowd)
	for who in run.road.guests:
		crowd.know(who)
	crowd.know(run.birds[0].who)
	_coins = MultiMesh.new()
	_coins.transform_format = MultiMesh.TRANSFORM_3D
	_coins.mesh = FlockKit.mesh("coin")
	_coins.instance_count = 160
	_coins.visible_instance_count = 0
	_coin_points.resize(160 * 12)
	var many := MultiMeshInstance3D.new()
	many.multimesh = _coins
	many.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	many.custom_aabb = AABB(Vector3(-40, -5, -4000), Vector3(80, 40, 4100))
	add_child(many)
	_feet = CPUParticles3D.new()
	_feet.mesh = Puff.ball(Color("#ffffff"), 0.10)
	_feet.amount = 46
	_feet.lifetime = 0.55
	_feet.direction = Vector3(0, 1, 0.7)
	_feet.spread = 35.0
	_feet.gravity = Vector3(0, -5, 0)
	_feet.initial_velocity_min = 1.0
	_feet.initial_velocity_max = 2.6
	_feet.scale_amount_min = 0.4
	_feet.scale_amount_max = 1.5
	_feet.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_feet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_feet.emitting = false
	add_child(_feet)
	_breeze = CPUParticles3D.new()
	_breeze.mesh = Puff.ball(Color("#e8fbff"), 0.07)
	_breeze.amount = 50
	_breeze.lifetime = 0.9
	_breeze.spread = 8.0
	_breeze.gravity = Vector3.ZERO
	_breeze.initial_velocity_min = 7.0
	_breeze.initial_velocity_max = 11.0
	_breeze.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_breeze.emission_box_extents = Vector3(0.2, 0.9, 1.6)
	_breeze.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_breeze.emitting = false
	add_child(_breeze)
	_shield = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radial_segments = 32
	ball.rings = 16
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color(0.70, 0.93, 1.0, 0.26)
	ball.material = look
	_shield.mesh = ball
	_shield.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shield.hide()
	add_child(_shield)
	_magnet = FlockKit.picture("res://assets/ui/flock_magnet.png", 1.1, 1.1)
	_magnet.hide()
	add_child(_magnet)
	var kinds: Array[String] = []
	for item in run.road.items:  # everything is read now: a model read on the way would stop the picture for a moment
		if not item.kind in kinds and not item.kind in ["gates", "loner", "magnet", "shield", "coin"]:
			kinds.append(item.kind)
	for kind in kinds:
		for i in 2:
			_give(kind, _take(kind) if i == 0 else _fresh(kind))
	for what: String in ["post", "post_star", "floe"]:
		_ready_made.append(FlockKit.model(what))
	for what: String in ["plus", "more", "minus", "gold", "rainbow"]:
		_textures.append(load("res://assets/ui/gate_%s.png" % what))
	for who in run.road.guests:
		_textures.append(load(Hud.ART % ("penguin_" + who)))
	run.gate_passed.connect(_on_gate)
	run.fell.connect(_on_fell)
	run.coins_came.connect(func(count: int, at: Vector2) -> void:
		for i in mini(count, 12):
			_flying.append({"at": Vector3(at.x + randf_range(-0.4, 0.4) * mini(count - 1, 3), 0.8, -at.y), "t": -0.04 * i}))
	run.egg_opened.connect(func(item: FlockItem) -> void:
		var node: Node3D = _shown.get(item)
		if node and is_instance_valid(node):
			(node.find_child("Egg", true, false) as Node3D).hide()
		for color: String in ["#7fd6d8", "#ff9cc4", "#ffd95a"]:
			Puff.burst(self, Vector3(item.x, 1.0, -item.s), 10, 70.0, 6.0, Color(color), 0.12, 0.9))
	run.power_came.connect(func(_what: String) -> void: Puff.burst(self, Vector3(run.x, 1.2, -run.s), 22, 80.0, 6.0, Color("#dff8ff"), 0.10, 0.7))


## The chosen penguin stands in front of the others.
func dress(who: Penguin) -> void:
	if is_instance_valid(leader):
		leader.queue_free()
	leader = who
	add_child(leader)
	_size = LEADER / maxf(0.4, leader.tall())
	leader.scale = Vector3.ONE * _size
	leader.rotation.y = 0.0  # looks at the player until the run begins
	leader.waddle = 1.0
	leader.wings = 0.4


func _exit_tree() -> void:
	for node in _ready_made:
		node.free()
	_ready_made.clear()


## Is a row of gates right before the leader, where its numbers would be behind the number of the crowd?
func gate_near() -> bool:
	for item in run.road.items:
		if item.kind == "gates" and item.s > run.s - 1.0:
			return item.s < run.s + 12.5
	return false


func leader_at() -> Vector3:
	return Vector3(run.birds[0].at.x, 0.0, -run.birds[0].at.y)


func frame(delta: float) -> void:
	_time += delta
	_items(delta)
	_draw_coins(delta)
	if not hands_off:
		crowd.begin()
		_draw_fallen(delta)
		draw_loners()
		_draw_birds(delta)
		crowd.finish()
	var going := run.speed() if not run.over and run.time > 0.0 else 0.0
	_feet.emitting = going > 0.0
	_feet.position = Vector3(run.x, 0.12, -run.s + run.radius() * 0.6)
	_feet.emission_box_extents = Vector3(maxf(0.3, run.radius() * 0.9), 0.02, maxf(0.3, run.radius() * 0.5))
	_shield.visible = run.powers.shield > 0.0 and not run.over
	if _shield.visible:
		var wide := run.radius() + 1.3
		var beat := 1.0 + 0.03 * sin(_time * 7.0)
		_shield.position = Vector3(run.x, 0.3, -run.s - 0.4)
		_shield.scale = Vector3(wide, 1.7, wide + 0.5) * 2.0 * beat
		if run.powers.shield < 1.5:
			_shield.visible = fmod(_time, 0.3) < 0.18
	_magnet.visible = run.powers.magnet > 0.0 and not run.over
	if _magnet.visible:
		_magnet.position = leader_at() + Vector3(0, 2.2 + 0.12 * sin(_time * 5.0), 0)


func _draw_birds(delta: float) -> void:
	var back := Basis(Vector3.UP, PI)
	var moving := run.time > 0.0 and not run.over
	for i in range(1, run.birds.size()):
		var bird := run.birds[i]
		var up := sin(bird.hop * PI) * 1.1 if bird.hop > 0.0 else 0.0
		var grow := SMALL + 0.35 * sin(minf(1.0, bird.fresh) * PI)
		crowd.put(bird.who, Vector3(bird.at.x, up, -bird.at.y), back * Basis.from_scale(Vector3.ONE * grow), bird.step, 1.0 if moving else 0.0, maxf(bird.joy, bird.hop), bird.fresh)
	if not is_instance_valid(leader):
		return
	var first := run.birds[0]
	var hop := sin(first.hop * PI) * 1.1 if first.hop > 0.0 else 0.0
	leader.position = Vector3(first.at.x, hop, -first.at.y)
	leader.walked += (run.speed() * 0.42 / _size if moving else 0.0) * delta
	if moving:
		leader.rotation.y = lerp_angle(leader.rotation.y, PI, 1.0 - exp(-7.0 * delta))
	leader.wings = 0.5 + 0.5 * first.joy if moving else 0.0
	crowd.spot(leader.position, 1.25)


# --- those who fell ---

func _on_fell(who: String, at: Vector2, item: FlockItem) -> void:
	var one := Fallen.new()
	one.who = who
	one.at = Vector3(at.x, 0.3, -at.y)
	one.spin = randf_range(7.0, 12.0) * (1.0 if randf() < 0.5 else -1.0)
	var away := signf(at.x - item.x) if absf(at.x - item.x) > 0.2 else (1.0 if randf() < 0.5 else -1.0)
	match item.kind:
		"hole":
			one.at = Vector3(lerpf(at.x, item.x, 0.6), 0.2, -lerpf(at.y, item.s, 0.6))
			one.speed = Vector3(0, 3.5, 0)
			one.wet = true
			one.ground = -0.25
		"gates":
			away = signf(at.x) if absf(at.x) > 0.1 else 1.0
			one.speed = Vector3(away * randf_range(2.0, 4.5), randf_range(4.0, 6.0), -randf_range(1.0, 3.0))
			one.spin *= 0.4
		_:
			one.speed = Vector3(away * randf_range(3.0, 7.0), randf_range(5.0, 8.5), -randf_range(0.5, 5.0))
	_fallen.append(one)
	if _fallen.size() > FALLEN:
		_fallen.pop_front()
	Puff.burst(self, one.at + Vector3(0, 0.4, 0), 8, 70.0, 4.0, Color("#ffffff"), 0.10, 0.5)


func _draw_fallen(delta: float) -> void:
	for i in range(_fallen.size() - 1, -1, -1):
		var one := _fallen[i]
		one.time += delta
		if not one.down:
			one.speed.y -= 17.0 * delta
			one.at += one.speed * delta
			one.at.x = clampf(one.at.x, -5.1, 5.1)
			one.turn += one.spin * delta
			if one.at.y < one.ground and one.speed.y < 0.0:
				one.down = true
				one.at.y = one.ground
				one.time = 0.0
				Puff.burst(self, one.at + Vector3(0, 0.3, 0), 12, 60.0, 4.5, Color("#7fd0f0") if one.wet else Color("#ffffff"), 0.10, 0.6)
				if one.wet:
					Sounds.play(self, "splash", -12.0, randf_range(1.1, 1.4))
		if one.at.z > -run.s + 14.0:
			_fallen.remove_at(i)
			continue
		if one.down:  # sits up and waves: nothing has happened to it
			var up := minf(1.0, one.time * 2.5)
			var bob := (0.10 * sin(_time * 4.0 + i) if one.wet else absf(sin(_time * 6.0 + i)) * 0.16) * up
			crowd.put(one.who, one.at + Vector3(0, bob, 0), Basis(Vector3.UP, 0.4 * sin(_time * 2.0 + i)), _time * 5.0 + i, 0.0, up, 0.0, 0.0 if one.wet else 1.0)
		else:
			var middle := Vector3(0, 0.5, 0)
			var turned := Basis(Vector3(0.3, 0.2, 1).normalized(), one.turn)
			crowd.put(one.who, one.at + middle - turned * middle, turned, _time * 20.0, 0.6, 1.0)


# --- things on the road ---

func _take(kind: String) -> Node3D:
	if _pool.has(kind) and not (_pool[kind] as Array).is_empty():
		var old: Node3D = (_pool[kind] as Array).pop_back()
		old.show()
		return old
	return _fresh(kind)


func _fresh(kind: String) -> Node3D:
	var node := FlockKit.model(kind)
	add_child(node)
	return node


func _give(kind: String, node: Node3D) -> void:
	node.hide()
	if not _pool.has(kind):
		_pool[kind] = []
	(_pool[kind] as Array).append(node)


func _items(_delta: float) -> void:
	var items := run.road.items
	for i in range(_next, items.size()):
		var item := items[i]
		if item.s > run.s + AHEAD:
			break
		_next = i + 1
		if item.kind != "coin":
			_shown[item] = _make(item)
	_breeze.emitting = false
	for item: FlockItem in _shown.keys():
		var node := _shown[item]
		var near := item.here() - run.s
		if near < -15.0 or (item.done and item.kind in ["loner", "magnet", "shield"]):
			_shown.erase(item)
			if item.kind in ["gates", "loner", "magnet", "shield"]:
				node.queue_free()
			else:
				_give(item.kind, node)
			continue
		if near < 70.0:
			_move(item, node)


func _make(item: FlockItem) -> Node3D:
	var node: Node3D
	match item.kind:
		"gates":
			node = Node3D.new()
			add_child(node)
			var gold := item.phase > 0.0 and int(item.phase) % 5 == 2
			for x: float in [-5.05, -0.36, 0.36, 5.05]:
				var post := FlockKit.model("post_star" if gold and x * -item.side > 0.0 else "post")
				post.position.x = x
				node.add_child(post)
		"loner":
			node = Node3D.new()
			add_child(node)
			node.add_child(FlockKit.model("floe", false))
		"magnet", "shield":
			node = Node3D.new()
			add_child(node)
			var medal := FlockKit.picture("res://assets/ui/flock_%s.png" % item.kind, 1.7, 1.7)
			medal.name = "Medal"
			medal.position.y = 1.35
			node.add_child(medal)
		_:
			node = _take(item.kind)
			node.rotation = Vector3.ZERO
			node.scale = Vector3.ONE
			match item.kind:
				"nest":
					(node.find_child("Egg", true, false) as Node3D).show()
				"glove", "fan":
					node.rotation.y = PI if (item.side > 0) == (item.kind == "glove") else 0.0
				"walrus":
					node.scale.x = item.side
				"pendulum":
					(node.find_child("Body", true, false) as Node3D).scale.x = 1.42
	node.position = Vector3(item.x, 0, -item.s)
	_move(item, node)
	return node


func _part(node: Node3D, part: String) -> Node3D:
	return node.find_child(part, true, false) as Node3D


func _move(item: FlockItem, node: Node3D) -> void:
	var t := run.time
	match item.kind:
		"gates":
			if not item.gates.is_empty() and not node.has_node("Glass0"):
				for k in 2:
					_hang(item.gates[k], node, k)
			elif node.has_node("Glass0") and not item.done:
				for k in 2:
					var glass := node.get_node("Glass%d" % k) as Node3D
					glass.position.y = 1.45 + 0.05 * sin(_time * 2.6 + k * 2.0)
		"snowball":
			var ball := _part(node, "Body")
			node.position = Vector3(item.ball_x(), 0, -item.here())
			ball.position.y = 1.28
			# the face looks at the player and tumbles only a little: so everybody sees how surprised it is
			ball.rotation = Vector3(0.35 * sin(item.rolled * 0.8), 0, 0.5 * sin(item.rolled * 0.55)) if item.rolled > 0.0 else Vector3.ZERO
			ball.position.y += absf(sin(item.rolled * 0.8)) * 0.16
		"broom":
			_part(node, "Arms").rotation.y = item.broom_angle(t)
		"glove":
			var far := item.reach(t)
			_part(node, "Glove").position.x = 0.86 + far - 0.55
			_part(node, "Spring").scale = Vector3(maxf(0.05, far - 0.45), 1, 1)
		"hole":
			_part(node, "Seal").position.y = -0.95 + 0.62 * smoothstep(-0.2, 0.7, sin(_time * 1.3 + item.phase))
		"pendulum":
			_part(node, "Fish").rotation.z = item.swing(t)
		"block":
			node.position.x = item.block_x(t)
		"walrus":
			var beat := sin(_time * 1.7 + item.phase)
			_part(node, "Walrus").scale = Vector3(1.0 - 0.01 * beat, 1.0 + 0.045 * beat, 1.0 + 0.02 * beat)
		"fan":
			_part(node, "Blades").rotation.x += 0.45
			if item.s - run.s > -3.0 and item.s - run.s < 16.0:
				_breeze.position = Vector3(item.x - item.side * 1.0, 1.4, -item.s)
				_breeze.direction = Vector3(-item.side, 0, 0)
				_breeze.emitting = true
		"springman":
			_part(node, "Man").rotation.z = -item.tilt(t)
		"ring", "ring_blue":
			node.position.x = item.ring_x(t)
			node.rotation.y = t * 2.4 * item.side
		"nest":
			if not item.done:
				var egg := _part(node, "Egg")
				egg.rotation.z = 0.13 * sin(_time * 9.0) * maxf(0.0, sin(_time * 1.7))
		"magnet", "shield":
			var medal := node.get_node("Medal") as Node3D
			medal.position.y = 1.45 + 0.15 * sin(_time * 3.0)
			medal.rotation.y = 0.35 * sin(_time * 2.0)


## The glass of a gate and what is written on it.
func _hang(gate: Dictionary, node: Node3D, k: int) -> void:
	var glass := FlockKit.picture("res://assets/ui/gate_%s.png" % GATE[gate.kind], 4.3, 2.15)
	glass.name = "Glass%d" % k
	glass.position = Vector3(-2.7 if k == 0 else 2.7, 1.45, 0.0)
	node.add_child(glass)
	var edge := Color(EDGE[gate.kind] as String)
	if gate.kind == "rainbow":
		var face := FlockKit.picture(Hud.ART % ("penguin_" + str(gate.who)), 1.75, 1.75)
		face.position = Vector3(0, 0, 0.06)
		glass.add_child(face)
	elif gate.kind == "gold":
		var coin := FlockKit.picture("res://assets/ui/coin.png", 1.25, 1.25)
		coin.position = Vector3(-0.95, 0, 0.06)
		glass.add_child(coin)
		var many := FlockKit.number("+%d" % int(gate.n), 1.45, Color.WHITE, edge)
		many.position = Vector3(0.65, 0, 0.08)
		glass.add_child(many)
	else:
		var text := "+%d" % int(gate.n) if gate.kind in ["plus", "more"] else "x%d" % int(gate.n) if gate.kind == "twice" else "−%d" % int(gate.n)
		var label := FlockKit.number(text, 1.9, Color.WHITE, edge)
		label.position = Vector3(0, 0, 0.08)
		glass.add_child(label)
	glass.scale = Vector3.ONE * 0.05
	var pop := glass.create_tween()
	pop.tween_property(glass, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_gate(row: FlockItem, which: int, gained: int) -> void:
	var node: Node3D = _shown.get(row)
	if node == null or not is_instance_valid(node):
		return
	for k in 2:
		var glass := node.get_node_or_null("Glass%d" % k) as Node3D
		if glass == null:
			continue
		var out := glass.create_tween()
		if k == which:
			out.tween_property(glass, "scale", Vector3(1.25, 1.25, 1), 0.10)
		out.tween_property(glass, "scale", Vector3(0.02, 0.02, 1), 0.22)
		out.tween_callback(glass.hide)
	var color := Color("#8df0a4") if gained >= 0 else Color("#ff9a94")
	var kind: String = row.gates[which].kind
	if kind == "gold":
		color = Color("#ffd84d")
	for x: float in [-1.4, 0.0, 1.4]:
		Puff.burst(self, Vector3((-2.7 if which == 0 else 2.7) + x, 1.4, -row.s), 12, 80.0, 6.5, color if kind != "rainbow" else Color.from_hsv(randf(), 0.5, 1.0), 0.11, 0.7)


func _draw_coins(delta: float) -> void:
	var n := 0
	var turn := _time * 3.2
	for i in range(maxi(0, _next - 260), _next):
		var item := run.road.items[i]
		if item.kind != "coin" or item.done or item.s < run.s - 12.0 or n >= 120:
			continue
		_coin(n, Vector3(item.x, 0.62 + 0.06 * sin(turn + item.s), -item.s), turn + item.s * 0.25, 1.0)
		n += 1
	var goal := leader_at() + Vector3(-7.0, 7.5, 3.0)
	for i in range(_flying.size() - 1, -1, -1):  # up to the plate in the corner
		var one := _flying[i]
		one.t += delta / 0.55
		if one.t >= 1.0:
			_flying.remove_at(i)
			continue
		if one.t > 0.0 and n < 160:
			_coin(n, (one.at as Vector3).lerp(goal, one.t * one.t) + Vector3(0, sin(one.t * PI) * 1.2, 0), turn * 3.0, 1.0 - 0.5 * one.t)
			n += 1
	_coins.visible_instance_count = n
	if n > 0:
		_coins.buffer = _coin_points


func _coin(n: int, at: Vector3, turn: float, size: float) -> void:
	var k := n * 12
	var c := cos(turn) * size * 1.15
	var d := sin(turn) * size * 1.15
	_coin_points[k] = c
	_coin_points[k + 1] = 0.0
	_coin_points[k + 2] = d
	_coin_points[k + 3] = at.x
	_coin_points[k + 4] = 0.0
	_coin_points[k + 5] = size * 1.15
	_coin_points[k + 6] = 0.0
	_coin_points[k + 7] = at.y
	_coin_points[k + 8] = -d
	_coin_points[k + 9] = 0.0
	_coin_points[k + 10] = c
	_coin_points[k + 11] = at.z


## The lonely ones on their floes wave.
func draw_loners() -> void:
	for item in _shown:
		if item.kind == "loner" and not item.done:
			crowd.put(item.who, Vector3(item.x, 0.23 + absf(sin(_time * 5.0 + item.phase)) * 0.12, -item.s), Basis(Vector3.UP, 0.3 * sin(_time * 2.0 + item.phase)), _time * 4.0 + item.phase, 0.0, 1.0)


func clear_road() -> void:
	for item: FlockItem in _shown.keys():
		var node := _shown[item]
		_shown.erase(item)
		if is_instance_valid(node):
			node.queue_free()
	_feet.emitting = false
	_breeze.emitting = false
