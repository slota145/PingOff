class_name SeaLandView
extends Node3D
## Ashore, the picture: the captain with friends on an island, the shovel, crosses, coins, somebody who needs help and the things to play with
## (rules: sea_land.gd). It hangs on the island's own model, so all places are the same as in the rules.

signal earned(count: int, at: Vector3)
signal word(key: String, color: Color, big: bool)
## A star of this island (SeaLand.TREASURE and so on).
signal starred(which: int)
signal unearthed
signal thanked
signal left
signal ships

const WALL := 1 << 19
const TEAM := 3
const GAP := 1.45
const BACK := 6.6
const PICTURES: Dictionary[String, String] = {"chicks": "penguin_chick", "fish": "button_fish", "shell": "find_shell", "gem": "find_gem", "teddy": "find_teddy"}
const FINDS: Array[String] = ["Shell", "Boot", "Star", "Pearl", "Bottle", "Compass", "Fossil", "Anchor", "Globe"]
const TONES: Array[float] = [1.0, 1.25, 1.5, 1.25, 2.0]
const GOLD := Color("#ffd23c")

var land: SeaLand
var world: SeaWorld
## Where the camera wants to be.
var eye := Vector3.ZERO
var aim := Vector3.ZERO
var lens := 60.0
var robot := false
var age := 0.0
## {who: Penguin, small: bool, at: Vector2, yaw, walks}
var team: Array[Dictionary] = []
var guide := true
var _turn := PI
var _tilt := 0.0
var _coins: Dictionary[Vector2, MeshInstance3D] = {}
var _spots: Dictionary[int, Dictionary] = {}
var _items: Array[Node3D] = []
var _friend: Penguin
var _shovel: Node3D
var _swing := 0.0
var _dots: MultiMeshInstance3D
var _dot_time := 0.0
var _body: StaticBody3D
var _near := 1.0
var _busy := 0.0
var _play: Dictionary = {}
var _beat := 0
var _gone := false
var _wait := 0.0
var _coin_row := 0
var _row_time := 0.0
var _still := 0.0
var _view := 0.0
## The hole that is being dug and how long the camera still looks at it.
var _hole := Vector2.INF
var _watch := 0.0
var _focus := 0.0


func set_up(rules: SeaLand, sea: SeaWorld, crew: Array[String]) -> void:
	land = rules
	world = sea
	name = "Ashore"
	land.picked.connect(_on_picked)
	land.dug.connect(_on_dug)
	land.opened.connect(_on_opened)
	land.helped.connect(_on_helped)
	for i in mini(TEAM, crew.size()):
		_join(_penguin(crew[i]), false)
	_walls()
	for coin in land.coins:
		var node := MeshInstance3D.new()
		node.mesh = SlideTheme.common()["Coin"]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.position = _on_ground(coin, 0.75)
		node.scale = Vector3.ONE * 1.25
		add_child(node)
		_coins[coin] = node
	for i in land.spots.size():
		_show_spot(i)
	if not land.help.is_empty():
		var all: Array = Catalog.RARITY.keys().filter(func(one: String) -> bool: return not one in crew and one != "chick")
		_friend = _penguin(all[land.random.randi() % all.size()])
		_friend.playful = true
		add_child(_friend)
		_friend.position = _on_ground(land.help.at)
		var home: Vector2 = land.pier - land.help.at
		_friend.rotation.y = atan2(home.x, home.y)
	_shovel = SeaKit.light("shovel")
	add_child(_shovel)
	_shovel.hide()
	_make_dots()
	_turn = land.yaw
	_place_team(0.0, false)
	_camera(0.0)


func _penguin(species: String, tall := SeaShipActor.TALL) -> Penguin:
	var who := Slide._penguin(species)
	who.adaptive = true
	var shape: Dictionary = Penguin.SHAPES[species]
	who.scale = Vector3.ONE * clampf(tall / (float(shape.head_z) + float(shape.head)), 0.3, 1.45)
	return who


func _join(who: Penguin, small: bool) -> void:
	if who.get_parent() == null:
		add_child(who)
	team.append({"who": who, "small": small, "at": land.at, "yaw": land.yaw, "walks": 0.0})


func _on_ground(at: Vector2, up := 0.0) -> Vector3:
	return Vector3(at.x, maxf(0.0, land.deck.height(at)) + up, at.y)


## What the camera must not go through.
func _walls() -> void:
	_body = StaticBody3D.new()
	_body.collision_layer = WALL
	_body.collision_mask = 0
	add_child(_body)
	for part: MeshInstance3D in get_parent().find_children("Near*", "MeshInstance3D", true, false):
		var shape := part.mesh.create_trimesh_shape()
		shape.backface_collision = true
		var one := CollisionShape3D.new()
		one.shape = shape
		_body.add_child(one)
		one.global_transform = part.global_transform


func _paint(color: Color) -> StandardMaterial3D:
	var look := StandardMaterial3D.new()
	look.albedo_color = color
	return look


func _ball(color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 1.0
	mesh.height = 2.0
	mesh.radial_segments = 16
	mesh.rings = 8
	mesh.material = _paint(color)
	node.mesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


func sand() -> Color:
	return {"igloo": Color("#f4fbff"), "night": Color("#5a6cb0"), "mushroom": Color("#8f7cc0"), "volcano": Color("#a57a5c")}.get(land.model, Color("#e8c88c"))


## A cross of boards over a treasure, a little heap over something small.
func _show_spot(i: int) -> void:
	var spot := land.spots[i]
	var base := Node3D.new()
	add_child(base)
	base.position = _on_ground(spot.at)
	var heap := _ball(sand().lightened(0.05))
	heap.scale = Vector3(0.95, 0.34, 0.95) if spot.kind == "find" else Vector3(1.5, 0.30, 1.5)
	base.add_child(heap)
	var hole := _ball(sand().darkened(0.62))
	hole.scale = Vector3(0.01, 0.01, 0.01)
	base.add_child(hole)
	var cross: Node3D = null
	if spot.kind == "chest":
		cross = SeaKit.light("cross")
		cross.scale = Vector3.ONE * 0.72
		cross.position.y = 0.16
		base.add_child(cross)
	_spots[i] = {"base": base, "heap": heap, "hole": hole, "cross": cross, "size": heap.scale}


func _make_dots() -> void:
	_dots = MultiMeshInstance3D.new()
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	var disc := CylinderMesh.new()
	disc.top_radius = 0.20
	disc.bottom_radius = 0.20
	disc.height = 0.05
	disc.radial_segments = 12
	disc.rings = 1
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color("#ff5a4a")
	disc.material = look
	many.mesh = disc
	many.instance_count = 48
	many.visible_instance_count = 0
	_dots.multimesh = many
	_dots.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dots.custom_aabb = AABB(Vector3(-60, -2, -60), Vector3(120, 40, 120))
	add_child(_dots)


## The dotted line of every treasure map, on the ground.
func _lay_dots() -> void:
	var goal := land.goal()
	var many := _dots.multimesh
	many.visible_instance_count = 0
	if goal.is_empty() or not _play.is_empty() or _gone:
		return
	var last := land.at
	var k := 0
	for one in land.deck.way(land.at, goal.at):
		if one.distance_to(last) < 1.15:
			continue
		last = one
		if one.distance_to(land.at) < 1.6 or one.distance_to(goal.at) < 1.5:
			continue
		if k >= many.instance_count:
			break
		many.set_instance_transform(k, Transform3D(Basis.IDENTITY, _on_ground(one, 0.05)))
		k += 1
	many.visible_instance_count = k


# --- thumbs ---

func buttons() -> Array[String]:
	if _gone:
		return ["", "", "", ""]
	if not _play.is_empty():
		return ["", "", "", ""]
	var near := land.near()
	if near == "ships":
		near = "ship_galleon"
	return [near, "" if near == "ship" else "ship", "", "ship_galleon" if near == "ship" and land.id == SeaChart.HOME else ""]


func press(what: String) -> void:
	if _gone or not _play.is_empty() or age < 0.3:
		return
	match what:
		"shovel":
			if _busy <= 0.0:
				_busy = 0.42
				land.path.clear()
				_hole = land.spot_here().at
				_watch = 2.6
				land.dig(Vector2(-cos(_turn), sin(_turn)))
		"star":
			_begin(land.stop_here())
		"ship":
			if land.at.distance_to(land.pier) < 3.5:
				_leave()
			else:
				land.go_to(land.pier)
				_wait = 6.0
		"ship_galleon":
			if land.id == SeaChart.HOME:
				_gone = true
				ships.emit()


func look(by: Vector2) -> void:
	_turn -= by.x * 3.2
	_tilt = clampf(_tilt + by.y * 1.6, -0.5, 0.9)


func _leave() -> void:
	_gone = true
	left.emit()


# --- every frame ---

func move(delta: float, stick: Vector2) -> void:
	age += delta
	_busy = maxf(0.0, _busy - delta)
	_row_time += delta
	_watch = maxf(0.0, _watch - delta)
	if robot:
		stick = _robot()
	var way := Vector2.ZERO
	if _play.is_empty() and _busy <= 0.0 and not _gone and stick != Vector2.ZERO:
		var ahead := Vector2(sin(_turn), cos(_turn))
		way = ahead * -stick.y + Vector2(-ahead.y, ahead.x) * stick.x
		_turn -= stick.x * delta * 1.5 * (1.0 if stick.y < 0.4 else 0.5)
		_wait = 0.0
		_watch = minf(_watch, 0.0)
	var goes := false
	if _play.is_empty():
		goes = land.step(delta, way)
		if not land.path.is_empty():
			_turn = lerp_angle(_turn, land.yaw, 1.0 - exp(-2.0 * delta))
	if _wait > 0.0:  # on the way back to the ship
		_wait -= delta
		if land.path.is_empty() or _wait <= 0.0:
			_wait = 0.0
			_leave()
			return
	_still = 0.0 if goes else _still + delta
	_place_team(delta, goes)
	if not _play.is_empty():
		_playing(delta)
	for coin in _coins:
		_coins[coin].rotation.y = age * 2.6 + coin.x
		_coins[coin].position.y = maxf(0.0, land.deck.height(coin)) + 0.75 + 0.10 * sin(age * 3.0 + coin.y)
	for i in _items.size():
		var node := _items[i]
		if is_instance_valid(node) and not node is Penguin and not land.help.items[i].have:
			node.rotation.y = age * 1.4
			node.position.y = maxf(0.0, land.deck.height(land.help.items[i].at)) + 0.35 + 0.15 * absf(sin(age * 2.6 + i))
	_dot_time -= delta
	if _dot_time <= 0.0:
		_dot_time = 0.5
		_lay_dots()
	_hold_shovel()
	_camera(delta)


func _place_team(delta: float, goes: bool) -> void:
	if not _play.is_empty() and _play.kind != "snack" and _play.kind != "chime" and _play.kind != "bell" and _play.kind != "dance" and _play.kind != "coconut" and _play.kind != "fountain":
		return
	var far := 0.0
	for i in team.size():
		var one := team[i]
		var who: Penguin = one.who
		var small: bool = one.small
		var goal := land.at
		if i > 0:
			far += 0.95 if small else GAP
			goal = _mate_place(i, far, small)
			if delta > 0.0:  # everybody walks there on their own feet
				var to: Vector2 = goal - one.at
				var most := (SeaLand.SPEED * (1.15 if land.path.is_empty() else 1.8) + to.length() * 1.5) * delta
				goal = one.at + to.limit_length(most)
				if to.length() < 0.06:
					goal = one.at
		var step: float = (one.at as Vector2).distance_to(goal)
		var yaw := land.yaw if i == 0 else float(one.yaw)
		if i > 0 and step > 0.012:
			var to: Vector2 = goal - one.at
			yaw = atan2(to.x, to.y)
		elif i > 0 and _still > 0.3:
			var see: Vector2 = (_hole if _watch > 0.0 else land.at) - one.at
			yaw = atan2(see.x, see.y) if _watch > 0.0 else land.yaw
		one.at = goal
		one.yaw = lerp_angle(one.yaw, yaw, 1.0 - exp(-10.0 * delta)) if delta > 0.0 else yaw
		one.walks += step / who.scale.x
		var there := _on_ground(goal)
		if delta > 0.0:
			there.y = lerpf(who.position.y, there.y, 1.0 - exp(-14.0 * delta))
		who.position = there
		who.rotation.y = one.yaw
		who.waddle = lerpf(who.waddle, 1.0 if step > (0.004 if i == 0 else 0.012) else 0.0, 1.0 - exp(-10.0 * delta))
		who.walked = one.walks


## The crew walks beside the way of the captain, so that everybody is seen; when the captain stands, they come to both sides.
func _mate_place(i: int, far: float, small: bool) -> Vector2:
	var side := 1.0 if i % 2 else -1.0
	var here := land.deck.height(land.at)
	if small:
		return land.behind(far)
	if _watch > 0.0:
		var ahead := Vector2(sin(_turn), cos(_turn))
		var there := _hole + (Vector2(-ahead.y, ahead.x) * (1.9 if i == 1 else 0.9) + ahead * (0.5 if i == 1 else 1.9))
		return there if absf(land.deck.height(there) - here) < 0.6 else land.behind(far)
	var way := Vector2(sin(land.yaw), cos(land.yaw))
	var across := Vector2(-way.y, way.x) * side
	if _still > 0.35:
		for wide: float in [1.7, 1.25]:
			var there := land.at + across * wide - way * 0.25
			if absf(land.deck.height(there) - here) < 0.6:
				return there
	var back := land.behind(far * 0.8)
	var there := back + across * 1.15
	return there if absf(land.deck.height(there) - land.deck.height(back)) < 0.45 else back


func _hold_shovel() -> void:
	var on := not land.spot_here().is_empty() or _busy > 0.0
	_shovel.visible = on and _play.is_empty()
	var who: Penguin = team[0].who
	who.carry = lerpf(who.carry, 1.0 if on else 0.0, 0.2)
	if not on:
		return
	var t := 1.0 - _busy / 0.42
	_swing = sin(t * PI) if _busy > 0.0 else 0.0
	var way := Vector3(sin(land.yaw), 0, cos(land.yaw))
	var side := Vector3(way.z, 0, -way.x)
	_shovel.position = who.position + way * (0.72 + 0.25 * _swing) - side * 0.30 + Vector3.UP * (0.30 - 0.42 * _swing)
	_shovel.rotation = Vector3(-0.35 - 0.7 * _swing, land.yaw, 0)


func _camera(delta: float) -> void:
	lens = 60.0
	var at := _on_ground(land.at)
	at.y = (team[0].who as Penguin).position.y
	_focus = move_toward(_focus, 1.0 if _watch > 0.0 else 0.0, delta * 2.5)
	if _focus > 0.0 and _hole != Vector2.INF:
		at = at.lerp(_on_ground(_hole), smoothstep(0.0, 1.0, _focus))
	var ahead := Vector3(sin(_turn), 0, cos(_turn))
	var local := at - ahead * BACK + Vector3.UP * (3.3 + _tilt * 3.5)
	var over := local.z - (land.pier.y + 0.2)  # the ship lies behind the pier
	if over > 0.0:
		local.z -= over
		local.y += minf(over, 6.0) * 0.45
	var there := at + ahead * (2.2 - 1.6 * smoothstep(0.0, 1.0, _focus)) + Vector3.UP * 0.9
	if not _play.is_empty():
		var t: float = _play.time
		match _play.kind:
			"look":
				var top: Vector3 = _play.top
				var round_ := _turn + smoothstep(0.9, float(_play.long) - 0.9, t) * TAU
				var out := Vector3(sin(round_), 0, cos(round_))
				var part := smoothstep(0.0, 0.9, t) * (1.0 - smoothstep(float(_play.long) - 0.7, float(_play.long), t))
				local = local.lerp(top - out * 5.4 + Vector3.UP * 3.0, part)
				there = there.lerp(top + out * 12.0 - Vector3.UP * 0.5, part)
			"bath":
				var pool: Vector3 = _play.near
				var part := smoothstep(0.0, 0.8, t) * (1.0 - smoothstep(float(_play.long) - 0.7, float(_play.long), t))
				var from := (at - pool) * Vector3(1, 0, 1)
				var out := from.normalized().rotated(Vector3.UP, 0.5 + 0.12 * t)
				local = local.lerp(pool + out * 6.6 + Vector3.UP * 3.6, part)
				there = there.lerp(pool + Vector3.UP * 0.3, part)
			_:
				var slow := 0.10 if _play.kind in ["snack", "dance", "skate"] else 0.03
				var out := Vector3(sin(_view + slow * t), 0, cos(_view + slow * t))
				var part := smoothstep(0.0, 0.7, t) * (1.0 - smoothstep(float(_play.long) - 0.6, float(_play.long), t))
				var see := at + Vector3.UP * (2.0 if _play.kind == "bounce" else 0.9)
				var far := 7.0 if _play.kind == "bounce" else 5.6
				if _play.side:  # the thing and the penguins, both
					see = see.lerp(_play.near, 0.34)
					far = minf(8.0, 4.8 + at.distance_to(_play.near) * 0.3)
				local = local.lerp(at + out * far + Vector3.UP * (3.4 if _play.kind == "skate" else 2.0), part)
				there = there.lerp(see, part)
	var head := global_transform * (at + Vector3.UP * 1.5)
	eye = global_transform * local
	aim = global_transform * there
	if not _play.is_empty() and _play.kind in ["look", "bath"]:
		_near = 1.0
		return
	# nothing between the camera and the captain
	var free_ := 1.0
	if delta > 0.0 and is_inside_tree():
		var ray := PhysicsRayQueryParameters3D.create(head, eye, WALL)
		ray.hit_back_faces = true
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty():
			free_ = clampf((head.distance_to(hit.position) - 0.35) / head.distance_to(eye), 0.22, 1.0)
	_near = minf(free_, _near + delta * 0.9) if free_ > _near else lerpf(_near, free_, 1.0 - exp(-16.0 * delta))
	eye = head.lerp(eye, _near)


## Little round pictures over things.
func marks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not _play.is_empty() or _gone:
		return out
	var goal := land.goal()
	if not land.help.is_empty() and not land.help.done:
		var mine: bool = not goal.is_empty() and goal.kind == "help"
		if mine or land.at.distance_to(land.help.at) < 26.0:
			out.append({"kind": "lost_" + land.help.kind, "file": PICTURES[land.help.kind], "at": global_transform * _on_ground(land.help.at, 2.9), "chosen": mine, "have": land.found(), "all": SeaLand.ITEMS})
	if not goal.is_empty() and goal.kind != "help":
		var picture: Dictionary = {"chest": {"kind": "treasure"}, "find": {"kind": "dig"}, "item": {"kind": "lost_" + str(land.help.get("kind", "")), "file": PICTURES.get(land.help.get("kind", ""), "")}}[goal.kind]
		out.append(picture.merged({"at": global_transform * _on_ground(goal.at, 2.4), "chosen": true}))
	for stop: String in land.stops:
		var one: Dictionary = land.stops[stop]
		if land.at.distance_to(one.at) < 24.0 and not one.done:
			out.append({"kind": "ships" if one.kind == "ships" else "play", "at": global_transform * _on_ground(one.at, 2.6), "chosen": false})
	if goal.is_empty():
		out.append({"kind": "aboard", "at": global_transform * _on_ground(land.pier, 2.6), "chosen": true})
	return out


# --- what happens ---

func _on_picked(at: Vector2) -> void:
	if _coins.has(at):
		var node := _coins[at]
		_coins.erase(at)
		if is_instance_valid(node):
			node.queue_free()
	# a row of coins sings upwards
	_coin_row = _coin_row + 1 if _row_time < 1.3 else 0
	_row_time = 0.0
	Sounds.play(self, "coin", -9.0, 1.0 + 0.06 * mini(_coin_row, 9))
	Puff.burst(self, _on_ground(at, 0.8), 7, 60.0, 3.0, GOLD, 0.05, 0.5)
	earned.emit(1, global_transform * _on_ground(at, 0.8))


func _on_dug(spot: Dictionary, still: int) -> void:
	var nodes := _spots[land.spots.find(spot)]
	Sounds.play(self, "dig", -5.0, 1.0 + 0.1 * (SeaLand.HITS - still))
	var from := _on_ground(spot.at, 0.2)
	Puff.burst(self, from, 26, 42.0, 5.2, sand(), 0.12, 0.8)
	var part := 1.0 - float(still) / SeaLand.HITS
	var heap: Node3D = nodes.heap
	var hole: Node3D = nodes.hole
	if is_instance_valid(nodes.cross):
		(nodes.cross as Node3D).queue_free()
		nodes.cross = null
		for i in 3:
			Puff.burst(self, from + Vector3(i - 1, 0.3, 0), 5, 50.0, 5.0, Color("#e8483f"), 0.13, 0.8)
	var grow := heap.create_tween().set_parallel()
	grow.tween_property(heap, "scale", (nodes.size as Vector3) * (1.0 - 0.75 * part), 0.2)
	grow.tween_property(hole, "scale", Vector3(0.95 * part, 0.10 + 0.28 * part, 0.95 * part), 0.2)
	for i in team.size():
		if i > 0 and randf() < 0.5:
			(team[i].who as Penguin).trick("hop")


func _on_opened(spot: Dictionary) -> void:
	var from := _on_ground(spot.at)
	_busy = 1.0
	if spot.kind == "chest":
		Sounds.play(self, "chest", -4.0)
		Sounds.play(self, "sea_hooray", -5.0)
		word.emit("SEA_TREASURE", GOLD, true)
		var chest := SeaKit.light("chest")
		add_child(chest)
		chest.position = from + Vector3.DOWN * 0.8
		chest.rotation.y = _turn + PI
		chest.scale = Vector3.ONE * 0.75
		var rise := chest.create_tween()
		rise.tween_property(chest, "position:y", from.y + 0.45, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var lid := chest.find_child("Lid", true, false) as Node3D
		if lid:
			rise.tween_property(lid, "rotation:x", lid.rotation.x - 1.6, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		rise.tween_callback(func() -> void:
			for i in 2:
				Puff.burst(chest, Vector3(0, 0.8, 0), 30, 45.0, 6.5, GOLD if i == 0 else Color("#fff2b0"), 0.13, 1.3)
			_spray(from + Vector3.UP * 0.9, 8, from + Vector3.UP * 0.2, 2.6))
		earned.emit(SeaVoyage.LAND_COINS, global_transform * (from + Vector3.UP))
		unearthed.emit()
		starred.emit(SeaLand.TREASURE)
	else:
		Sounds.play(self, "success", -8.0)
		var node := _find(FINDS[land.random.randi() % FINDS.size()])
		add_child(node)
		node.position = from
		node.scale = Vector3.ONE * 0.3
		var fly := node.create_tween()
		fly.tween_property(node, "position", from + Vector3.UP * 1.9, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		fly.parallel().tween_property(node, "scale", Vector3.ONE * 1.8, 0.4)
		fly.parallel().tween_property(node, "rotation:y", TAU * 1.5, 1.6)
		fly.tween_property(node, "scale", Vector3.ONE * 0.05, 0.25)
		fly.tween_callback(node.queue_free)
		Puff.burst(self, from + Vector3.UP, 18, 70.0, 4.0, GOLD, 0.07, 0.9)
		earned.emit(SeaLand.FIND_COINS, global_transform * (from + Vector3.UP))
	for one in team:
		(one.who as Penguin).trick("hop")
		(one.who as Penguin).eyes = "happy"
	get_tree().create_timer(1.6).timeout.connect(func() -> void:
		for one in team:
			(one.who as Penguin).eyes = "open")


static func _find(what: String) -> Node3D:
	var all: Node3D = (load("res://assets/models/treasure.glb") as PackedScene).instantiate()
	var one := all.find_child("Find" + what, true, false) as Node3D
	one.owner = null
	for part: Node in one.find_children("*", "", true, false):
		part.owner = null
	one.get_parent().remove_child(one)
	all.free()
	return one


func _item(kind: String) -> Node3D:
	match kind:
		"chicks":
			var chick := _penguin("chick", 0.72)
			chick.playful = true
			chick.pitch *= 1.4
			return chick
		"fish":
			var fish := MeshInstance3D.new()
			fish.mesh = SlideTheme.common()["Fish"]
			fish.scale = Vector3.ONE * 2.0
			return fish
	var one := _find(kind.capitalize())
	one.scale = Vector3.ONE * 1.7
	return one


func _on_helped(what: String, at: Vector2) -> void:
	match what:
		"ask":
			_friend.quack()
			_friend.trick("wave")
			Sounds.play(self, "bell", -10.0, 1.2)
			for item: Dictionary in land.help.items:
				var node := _item(land.help.kind)
				add_child(node)
				node.position = _on_ground(item.at)
				node.rotation.y = randf() * TAU
				_items.append(node)
			_dot_time = 0.0
		"item":
			for i in land.help.items.size():
				if land.help.items[i].at == at and is_instance_valid(_items[i]):
					var node := _items[i]
					if node is Penguin:  # the little one walks along
						_join(node, true)
						team[-1].at = at
						(node as Penguin).playful = false
						(node as Penguin).quack()
						(node as Penguin).trick("hop")
					else:
						var fly := node.create_tween()
						var who: Penguin = team[0].who
						fly.tween_property(node, "position", who.position + Vector3.UP * 2.2, 0.3).set_ease(Tween.EASE_OUT)
						fly.tween_property(node, "scale", Vector3.ONE * 0.05, 0.25)
						fly.tween_callback(node.hide)
			Sounds.play(self, "star_dust", -8.0, 1.0 + 0.15 * land.found())
			Puff.burst(self, _on_ground(at, 0.8), 16, 70.0, 4.0, Color("#8dff9a"), 0.07, 0.8)
			_dot_time = 0.0
		"done":
			Sounds.play(self, "fanfare", -7.0)
			word.emit("SEA_DONE", GOLD, true)
			_friend.trick("signature")
			_friend.eyes = "happy"
			_confetti(_on_ground(at, 3.0))
			for i in range(team.size() - 1, -1, -1):  # the little ones stay at home
				var one := team[i]
				if one.small:
					team.remove_at(i)
					var who: Penguin = one.who
					who.waddle = 0.0
					var there := land.deck.nearest(at + Vector2.from_angle(i * 1.9) * 1.3)
					who.create_tween().tween_property(who, "position", _on_ground(there), 0.5)
					who.playful = true
					who.trick("dance")
				else:
					(one.who as Penguin).trick("hop")
			earned.emit(SeaLand.HELP_COINS, global_transform * _on_ground(at, 2.0))
			thanked.emit()
			starred.emit(SeaLand.HELP)


func _confetti(at: Vector3) -> void:
	for color: Color in [Color("#ff5f6d"), GOLD, Color("#5fd0ff"), Color("#8be36b")]:
		Puff.burst(self, at, 16, 60.0, 5.5, color, 0.06, 1.6)


## Coins (only to look at) jump out of something and fall round a place.
func _spray(from: Vector3, many: int, to: Vector3, wide: float, size := 1.0) -> void:
	for i in many:
		var coin := MeshInstance3D.new()
		coin.mesh = SlideTheme.common()["Coin"]
		coin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(coin)
		coin.position = from
		coin.scale = Vector3.ONE * size
		var out := Vector2.from_angle(TAU * i / many + randf() * 0.5) * randf_range(0.4, 1.0) * wide
		var end := to + Vector3(out.x, 0.0, out.y)
		var high := maxf(1.6, (from.y - end.y) * 0.15 + 1.6)
		var time := 0.55 + from.distance_to(end) * 0.045
		var fly := coin.create_tween()
		fly.tween_method(func(t: float) -> void:
			coin.position = from.lerp(end, t) + Vector3.UP * sin(t * PI) * high
			coin.rotation.y = t * 14.0, 0.0, 1.0, time)
		fly.tween_interval(0.25)
		fly.tween_property(coin, "scale", Vector3.ONE * 0.05, 0.2)
		fly.tween_callback(coin.queue_free)


# --- playing ---

func _begin(stop: String) -> void:
	if stop == "":
		return
	var what: Dictionary = SeaLand.PLAYS[land.model][stop]
	land.path.clear()
	land.gather(3.6)
	var here := _on_ground(land.at)
	var near: Vector3 = what.get("near", here + Vector3(0, 3, 0))
	_play = {"kind": what.kind, "stop": stop, "time": 0.0, "near": near, "top": what.get("top", here), "long": SeaLand.LONG[what.kind], "jump": what.has("top"), "from": here,
		"side": what.kind in ["chime", "coconut", "fountain", "bell"] and what.has("near")}
	_beat = 0
	_shine(false)
	_dots.multimesh.visible_instance_count = 0
	for one in team:
		one.start = (one.who as Penguin).position
		(one.who as Penguin).waddle = 0.0
	if _play.side:
		var to := Vector2(near.x, near.z) - land.at
		land.yaw = atan2(to.x, to.y)
	_view = _free_view([PI - 0.35, PI + 0.35, PI, 2.1, -2.1] if what.kind == "fountain" else [2.1, -2.1, 2.6, -2.6, 1.6, -1.6, PI] if _play.side else [0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.3, -2.3, PI])


## From which side the camera sees everybody best: the first one with the least in the way.
func _free_view(turns: Array) -> float:
	var best := land.yaw + float(turns[0])
	var most := -1
	if not is_inside_tree():
		return best
	var space := get_world_3d().direct_space_state
	for turn: float in turns:
		var out := land.yaw + turn
		var way := Vector3(sin(out), 0, cos(out))
		var from := _on_ground(land.at, 2.0) + way * 6.0
		var clear := 0
		for wide: float in [0.0, 1.7, -1.7]:
			for up: float in [0.5, 1.5]:
				var to := _on_ground(land.at, up) + Vector3(way.z, 0, -way.x) * wide
				var ray := PhysicsRayQueryParameters3D.create(global_transform * to, global_transform * (from + (from - to).normalized()), WALL)
				ray.hit_back_faces = true
				clear += int(space.intersect_ray(ray).is_empty())
		if clear > most:
			most = clear
			best = out
	return best


## The beam of the lighthouse would shine right into the eyes of whoever stands on it.
func _shine(on: bool) -> void:
	if land.model == "harbor":
		for one in get_parent().find_children("Spin*", "Node3D", true, false):
			(one as Node3D).visible = on


func _leap(who: Node3D, from: Vector3, to: Vector3, t: float, high: float) -> void:
	who.position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * high


## True once every so many seconds.
func _tick(every: float) -> bool:
	if float(_play.time) >= _beat * every:
		_beat += 1
		return true
	return false


func _playing(delta: float) -> void:
	_play.time += delta
	var t: float = _play.time
	var long: float = _play.long
	var near: Vector3 = _play.near
	var captain: Penguin = team[0].who
	match _play.kind:
		"snack":
			if _tick(0.75) and t < long - 0.8:
				var who: Penguin = team[(_beat - 1) % team.size()].who
				var fish := MeshInstance3D.new()
				fish.mesh = SlideTheme.common()["Fish"]
				fish.scale = Vector3.ONE * 1.3
				add_child(fish)
				var from := captain.position + Vector3(sin(land.yaw), 0, cos(land.yaw)) * 2.2 + Vector3.UP * 1.0
				var fly := fish.create_tween()
				fly.tween_method(func(k: float) -> void:
					fish.position = from.lerp(who.position + Vector3.UP * 1.2, k) + Vector3.UP * sin(k * PI) * 1.6
					fish.rotation.x = k * 8.0, 0.0, 1.0, 0.5)
				fly.tween_callback(func() -> void:
					Sounds.play(self, "munch", -7.0, randf_range(0.95, 1.2))
					who.trick("hop")
					fish.queue_free())
				Sounds.play(self, "throw", -14.0)
		"dance":
			if _beat == 0:
				Sounds.play(self, "ukulele", -8.0)
			if _tick(1.6) and t < long - 1.0:
				for i in team.size():
					(team[i].who as Penguin).trick(["dance", "spin", "flap"][(_beat + i) % 3])
				Puff.burst(self, captain.position + Vector3.UP * 2.0, 10, 80.0, 3.0, [GOLD, Color("#ff7ab0"), Color("#5fd0ff")][_beat % 3], 0.06, 1.0)
		"bell":
			if _tick(1.0) and t < long - 0.8:
				Sounds.play(self, "dong", -5.0, 1.0 + 0.12 * (_beat % 2))
				Puff.burst(self, near, 14, 80.0, 4.0, GOLD, 0.08, 0.9)
				for one in team:
					(one.who as Penguin).trick("hop")
		"chime":
			if _tick(0.55) and _beat <= 8:
				var k := (_beat - 1) % TONES.size()
				Sounds.play(self, "crystal", -6.0, TONES[k])
				Puff.burst(self, near + Vector3(sin(_beat * 2.1), 0.4 * k, cos(_beat * 2.1)) * 1.3, 12, 80.0, 3.5, [Color("#7af0ff"), Color("#e08aff"), Color("#fff2b0")][_beat % 3], 0.07, 1.0)
				(team[(_beat - 1) % team.size()].who as Penguin).trick("wave" if _beat % 2 else "hop")
		"coconut":
			if _beat == 0:
				_beat = 1
				captain.trick("shake")
				Sounds.play(self, "bush_rustle", -5.0)
				Puff.burst(self, near, 14, 90.0, 3.0, Color("#69c04a"), 0.10, 1.2, Vector3.DOWN, -4.0)
				var nut := _ball(Color("#8a5a34"))
				nut.scale = Vector3.ONE * 0.3
				add_child(nut)
				nut.position = near
				var head := captain.position + Vector3.UP * 1.6
				var fall := nut.create_tween()
				fall.tween_interval(0.8)
				fall.tween_property(nut, "position", head, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				fall.tween_callback(func() -> void:
					Sounds.play(self, "hawaii_coconut", -4.0)
					Puff.burst(self, head, 16, 80.0, 4.0, Color("#fff6e0"), 0.07, 0.7)
					captain.trick("wobble"))
				var side := Vector3(cos(land.yaw), 0, -sin(land.yaw)) * 2.6
				fall.tween_method(func(k: float) -> void:
					nut.position = head.lerp(captain.position + side + Vector3.UP * 0.3, k) + Vector3.UP * sin(k * PI) * 1.4, 0.0, 1.0, 0.6)
				fall.tween_interval(1.2)
				fall.tween_property(nut, "scale", Vector3.ONE * 0.02, 0.2)
				fall.tween_callback(nut.queue_free)
			elif _beat == 1 and t > 1.9:
				_beat = 2
				for one in team:
					(one.who as Penguin).trick("hop")
		"fountain":
			if _beat == 0:
				_beat = 1
				Sounds.play(self, "rumble", -6.0)
				for one in team:
					(one.who as Penguin).trick("shake")
			elif t > 0.9 + 0.7 * (_beat - 1) and _beat < 5:
				_beat += 1
				Sounds.play(self, "geyser" if land.model != "volcano" else "volcano", -10.0, randf_range(0.95, 1.15))
				Puff.burst(self, near, 30, 25.0, 9.0, GOLD, 0.13, 1.6)
				_spray(near, 8, captain.position, 3.0, 2.0)
				for one in team:
					(one.who as Penguin).trick("hop")
		"skate":
			for i in team.size():
				var who: Penguin = team[i].who
				var turn := t * 2.7 - i * 0.75
				var part := smoothstep(0.0, 0.7, t) * (1.0 - smoothstep(long - 0.7, long, t))
				var middle := land.at
				var there := middle + Vector2.from_angle(turn) * 2.7
				who.stance = "belly" if t > 0.4 and t < long - 0.7 else "stand"
				who.position = (team[i].start as Vector3).lerp(_on_ground(there), part)
				who.rotation.y = lerp_angle(float(team[i].yaw), -turn, part)
				who.eyes = "happy"
			if _tick(1.2) and t < long - 1.0:
				Sounds.play(self, "skate", -8.0, randf_range(0.95, 1.1))
		"bounce":
			for i in team.size():
				var who: Penguin = team[i].who
				var k := t - i * 0.18
				if k <= 0.0 or t > long - 0.1:
					who.position = team[i].start
					continue
				var jump := int(k / 0.95)
				var high: float = [1.2, 2.2, 3.6, 5.0, 1.2][mini(jump, 4)]
				who.position = (team[i].start as Vector3) + Vector3.UP * sin(fmod(k, 0.95) / 0.95 * PI) * high
				who.rotation.y = float(team[i].yaw) + (TAU * smoothstep(0.0, 0.95, fmod(k, 0.95)) if jump >= 1 and jump < 4 else 0.0)
				who.eyes = "happy"
			if _tick(0.95) and t < long - 0.4:
				Sounds.play(self, "boing", -7.0, 1.0 + 0.1 * _beat)
				Puff.burst(self, captain.position, 12, 80.0, 3.0, Color("#e6b8ff"), 0.08, 0.7)
		"look":
			if _play.jump:
				var top: Vector3 = _play.top
				if t < 0.9:
					_leap(captain, team[0].start, top, smoothstep(0.0, 0.9, t), 5.0)
				elif t < long - 0.8:
					captain.position = top
				else:
					_leap(captain, top, team[0].start, clampf((t - long + 0.8) / 0.75, 0.0, 1.0), 4.0)
			if _beat == 0:
				_beat = 1
				Sounds.play(self, "jump" if _play.jump else "rise", -8.0)
				for i in range(1, team.size()):
					(team[i].who as Penguin).trick("wave")
			elif _beat == 1 and t > 1.2:
				_beat = 2
				captain.trick("admire")
				Sounds.play(self, "sea_gull", -10.0)
			var round_ := _turn + smoothstep(0.9, long - 0.9, t) * TAU
			captain.rotation.y = round_
		"bath":
			for i in team.size():
				var who: Penguin = team[i].who
				var seat := near + Vector3(sin(i * TAU / 3.0 + 0.6), 0, cos(i * TAU / 3.0 + 0.6)) * 1.7 + Vector3.DOWN * 0.30
				var k := clampf((t - i * 0.22) / 0.7, 0.0, 1.0)
				var out := clampf((t - long + 0.9 - i * 0.05) / 0.7, 0.0, 1.0)
				if out > 0.0:
					who.stance = "stand"
					_leap(who, seat, team[i].start, out, 1.8)
				elif k < 1.0:
					_leap(who, team[i].start, seat, k, 2.0)
				else:
					who.stance = "float"
					who.position = seat + Vector3.UP * 0.06 * sin(age * 2.0 + i)
					who.rotation.y = i * TAU / 3.0 + 0.6 + 0.2 * sin(age * 0.7 + i)
					who.eyes = "happy"
					if not team[i].get("wet", false):
						team[i].wet = true
						Sounds.play(self, "splash", -8.0, 1.0 + 0.1 * i)
						Puff.burst(self, seat + Vector3.UP * 0.5, 26, 40.0, 5.0, Color("#dffcff"), 0.09, 0.8)
			if _tick(0.6):
				Puff.burst(self, near + Vector3(randf_range(-2, 2), 0.3, randf_range(-2, 2)), 5, 20.0, 1.4, Color("#ffffff"), 0.10, 1.6, Vector3.UP, 0.4)
				if _beat % 4 == 2:
					Sounds.play(self, "bubbles", -12.0)
	if t >= long:
		_end_play()


func _end_play() -> void:
	var stop: String = _play.stop
	_play = {}
	_shine(true)
	for one in team:
		var who: Penguin = one.who
		who.stance = "stand"
		who.eyes = "open"
		one.wet = false
	_place_team(0.0, false)
	_dot_time = 0.0
	if not land.stops[stop].done:
		land.stops[stop].done = true
		Sounds.play(self, "success", -8.0)
		earned.emit(SeaLand.PLAY_COINS, global_transform * ((team[0].who as Penguin).position + Vector3.UP * 1.6))
		starred.emit(SeaLand.PLAY)


# --- the computer plays (tests) ---

func _robot() -> Vector2:
	if not _play.is_empty() or _busy > 0.0:
		return Vector2.ZERO
	var here := land.near()
	if here == "shovel":
		press("shovel")
		return Vector2.ZERO
	if here == "star" and not land.stops[land.stop_here()].done:
		press("star")
		return Vector2.ZERO
	if land.path.is_empty():
		var goal := land.goal()
		if not goal.is_empty():
			land.go_to(goal.at)
		else:
			for stop: String in land.stops:
				if not land.stops[stop].done and land.stops[stop].kind != "ships":
					land.go_to(land.stops[stop].at)
					return Vector2.ZERO
			press("ship")
	return Vector2.ZERO
