class_name SeaShipActor
extends Node3D
## The picture of one ship: the model on the waves, its sails, the snow on it, white water behind it and everybody on board.

const TALL := 1.5
const TRAIL := 26
const TRAIL_STEP := 1.5

var ship: SeaShip
var world: SeaWorld
var model: Node3D
var deck: SeaDeck
var written: Dictionary = {}
## The player's crew: the captain first. Each: {who: Penguin, at: Vector2, way: path, spot, yaw, busy}
var crew: Array[Dictionary] = []
var mates: Array[SeaMate] = []
var fighting := false
var _sails: Array[Node3D] = []
var _sail_rest: Array[Vector3] = []
var _snow: Array[Node3D] = []
var _guns: Dictionary[String, Node3D] = {}
var _wheel: Node3D
var _wheel_rest: Basis
var _rudder: Node3D
var _others: Dictionary[Node3D, Transform3D] = {}
var _tilt := Vector3.ZERO
var _turn := 0.0
var _bump := 0.0
var _trail: Array[Vector3] = []
var _ribbon: MeshInstance3D
var _mesh: ArrayMesh
var _time := randf() * 20.0
## Arms up in a storm: 0..1
var _hands := 0.0
var _snows := -1
## The ship rocks after a hit or its own guns; a hop over fireworks; up in a bubble; sails rolled up; a hill of snow on a beaten one.
var _rock := 0.0
var _rocks := 0.0
var _hop := 9.0
var _lift := 0.0
var _ball: MeshInstance3D
var furled := false
## The great octopus hops off its ship to one side (1 = left) and looks on from the water.
var aside := 0.0
var _aside := 0.0
var _furl := 0.0
var _heap: Node3D
var _under := 0.0
var _pops: Dictionary[Node3D, float] = {}
## Paddle wheels, propellers: node -> axis; smoke from a funnel; gone for a moment (a ghost, a submarine).
var _spins: Dictionary[Node3D, Vector3] = {}
var _smoke: CPUParticles3D
var _gone := 0.0


## look: what it wears (sea_look.gd), only for the player's.
func set_up(one: SeaShip, sea: SeaWorld, look := {}) -> void:
	ship = one
	world = sea
	var own := one.human
	model = SeaKit.model(("ship_" + one.kind) if own else one.kind if one.small() else "rival_" + one.kind)
	add_child(model)
	written = SeaKit.written("ships", one.kind) if own else SeaKit.written("creatures", one.kind) if one.small() else SeaKit.written("rivals", "rival_" + one.kind)
	if own:
		deck = SeaDeck.new(written.get("walk", {}))
	for node: Node3D in model.find_children("*", "Node3D", true, false):
		var what := str(node.name)
		if what.begins_with("Spin"):
			_spins[node] = Vector3.RIGHT if what.begins_with("SpinX") else Vector3.BACK if what.begins_with("SpinZ") else Vector3.UP
		elif what.begins_with("Sail"):
			_sails.append(node)
			_sail_rest.append(node.scale)
			(node as GeometryInstance3D).material_override = world.cloth
			(node as GeometryInstance3D).extra_cull_margin = 1.0
		elif what.begins_with("Flag"):
			(node as GeometryInstance3D).material_override = world.flag_look()
			(node as GeometryInstance3D).extra_cull_margin = 0.5
		elif what.begins_with("Snow"):
			_snow.append(node)
			node.hide()
		elif what.begins_with("Gun"):
			_guns[what] = node
		elif what == "Wheel":
			_wheel = node
			_wheel_rest = node.basis
		elif what == "Rudder":
			_rudder = node
		elif what.begins_with("Claw") or what.begins_with("Leg") or what.begins_with("Arm") or what.begins_with("Oar") or what.begins_with("Flipper") or what.begins_with("Wing") or what.begins_with("Ghost") or what.begins_with("Flame") or what == "Duck" or what == "Head" or what == "Captain" or what == "Crab" or what == "Crew":
			_others[node] = node.transform
		if node is GeometryInstance3D and (what.begins_with("Snow") or what.begins_with("Sail") or what.begins_with("Flag") or what.begins_with("Glow") or not own and what != "Hull"):
			(node as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not look.is_empty():
		var made := SeaLook.dress(model, written, look)
		world.cloths.assign(made.cloth)
		for flag: ShaderMaterial in made.flag:
			world._flags.append(flag)
	if not spots("smoke").is_empty():
		_smoke = _funnel(spots("smoke")[0])
		model.add_child(_smoke)
	_ribbon = MeshInstance3D.new()
	_mesh = ArrayMesh.new()
	_ribbon.mesh = _mesh
	_ribbon.material_override = world.wake
	_ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ribbon.top_level = true
	_ribbon.custom_aabb = AABB(Vector3(-900, -9, -900), Vector3(1800, 18, 1800))
	add_child(_ribbon)


## Little white clouds from the funnel.
static func _funnel(at: Array) -> CPUParticles3D:
	var smoke := CPUParticles3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	ball.radial_segments = 14
	ball.rings = 7
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_color = Color("#f4f8ff")
	ball.material = look
	smoke.mesh = ball
	smoke.amount = 20
	smoke.lifetime = 2.2
	smoke.local_coords = false
	smoke.direction = Vector3.UP
	smoke.spread = 9.0
	smoke.initial_velocity_min = 2.2
	smoke.initial_velocity_max = 3.0
	smoke.gravity = Vector3(0, 0.3, 0)
	smoke.scale_amount_min = 0.5
	smoke.scale_amount_max = 0.85
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(0.45, 1.0))
	grow.add_point(Vector2(1, 0.0))
	smoke.scale_amount_curve = grow
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	smoke.position = Vector3(at[0], at[1], at[2])
	return smoke


## Sailors of a rival at their places.
func man(kind: String) -> void:
	for spot: Array in spots("crew"):
		var one := SeaMate.make(kind)
		one.set_meta("floor", float(spot[1]))
		one.position = Vector3(spot[0], spot[1], spot[2])
		one.rotation.y = float(spot[3]) if spot.size() > 3 else 0.0
		model.add_child(one)
		mates.append(one)


func spots(what: String) -> Array:
	var all: Array = written.get("spots", {}).get(what, [])
	return [all] if not all.is_empty() and not all[0] is Array else all


# --- the player's penguins ---

func board(species: Array[String]) -> void:
	for one in crew:
		(one.who as Node).queue_free()
	crew.clear()
	var stand := spots("stand")
	var helm: Array = spots("helm")[0] if not spots("helm").is_empty() else [0.0, 1.0, -2.0, 0.0]
	for i in species.size():
		var who := Slide._penguin(species[i])
		who.adaptive = true
		var shape: Dictionary = Penguin.SHAPES[species[i]]
		who.scale = Vector3.ONE * clampf(TALL / (float(shape.head_z) + float(shape.head)), 0.72, 1.45)
		model.add_child(who)
		var spot: Array = helm if i == 0 else stand[(i - 1) % stand.size()] if not stand.is_empty() else [0.0, 0.8, float(i), 0.0]
		var one := {"who": who, "at": Vector2(spot[0], spot[2]), "way": PackedVector2Array(), "yaw": float(spot[3]), "turn": float(spot[3]), "up": NAN, "waits": randf_range(2.0, 9.0), "job": SeaCrew.job(species[i]),
			"free": i > 0, "walks": 0.0, "spot": spot, "index": i}
		crew.append(one)
		_stand(one, 0.0)
	# those who love it sit in the crow's nest and at the fishing rod
	var nest := spots("nest")
	for one in crew:
		if one.free and one.job == "look" and not nest.is_empty():
			var there: Array = nest[0]
			one.at = Vector2(there[0], there[2])
			one.up = float(there[1])
			one.free = false
			one.nest = true
			break


func captain() -> Dictionary:
	return crew[0]


func _stand(one: Dictionary, delta: float) -> void:
	var who: Penguin = one.who
	var high: float = one.up if not is_nan(one.up) else deck.height(one.at)
	if high < SeaDeck.NO:
		high = who.position.y
	var there := Vector3(one.at.x, high, one.at.y)
	who.position = there if delta == 0.0 else Vector3(there.x, lerpf(who.position.y, there.y, 1.0 - exp(-12.0 * delta)), there.z)
	one.turn = lerp_angle(one.turn, one.yaw, 1.0 - exp(-8.0 * delta)) if delta > 0.0 else one.yaw
	who.rotation.y = one.turn


func send(one: Dictionary, spot: Array) -> void:
	one.way = deck.way(one.at, Vector2(spot[0], spot[2]))
	one.spot = spot
	one.waits = randf_range(7.0, 20.0)


func _crew_lives(delta: float) -> void:
	var stand := spots("stand")
	var holds := ship.rough > 0.3
	_hands = move_toward(_hands, 1.0 if holds and (ship.air > 0.06 or ship.surf > 4.0) else 0.0, delta * 3.5)
	for one in crew:
		var who: Penguin = one.who
		if holds:  # nobody walks about now: a ride with arms in the air
			who.waddle = lerpf(who.waddle, 0.0, 1.0 - exp(-8.0 * delta))
			who.wings = _hands * (0.85 + 0.15 * sin(_time * 14.0 + one.index * 2.0))
			who.eyes = "happy" if _hands > 0.3 else "open"
			one.thrilled = true
		elif one.has("thrilled"):
			one.erase("thrilled")
			who.wings = 0.0
			who.eyes = "open"
		if holds and one.free and not fighting:
			pass
		elif one.free:
			var path: PackedVector2Array = one.way
			if not path.is_empty():
				var to := path[0] - (one.at as Vector2)
				var step := (3.4 if fighting else 1.7) * delta
				if to.length() <= step:
					one.at = path[0]
					path.remove_at(0)
					one.way = path
				else:
					one.at += to.normalized() * step
					one.yaw = atan2(to.x, to.y)
				one.walks += step
				if path.is_empty():
					one.yaw = float(one.spot[3])
			else:
				one.waits -= delta
				if one.waits <= 0.0 and not stand.is_empty():
					if randf() < 0.5:
						who.trick(["wave", "hop", "dance", "stretch", "flap", "signature"][randi() % 6])
						one.waits = randf_range(5.0, 12.0)
					else:
						var free_ := stand.filter(_nobody_at.bind(one))
						if not free_.is_empty():
							send(one, free_[randi() % free_.size()])
						one.waits = randf_range(6.0, 14.0)
			who.waddle = lerpf(who.waddle, 0.0 if path.is_empty() else 1.0, 1.0 - exp(-8.0 * delta))
			who.walked = one.walks
		_stand(one, delta)


func _nobody_at(spot: Array, me: Dictionary) -> bool:
	var place := Vector2(spot[0], spot[2])
	for other in crew:
		if other != me and (place.distance_to(other.at) < 1.2 or place.distance_to(Vector2(other.spot[0], other.spot[2])) < 1.2):
			return false
	return true


## Everybody to the guns on this side.
func to_guns(left: bool) -> void:
	var places := spots("guns_l" if left else "guns_r")
	var k := 0
	for one in crew:
		if one.free and k < places.size():
			var spot: Array = places[k]
			if (one.at as Vector2).distance_to(Vector2(spot[0], spot[2])) > 0.6 and Vector2(one.spot[0], one.spot[2]).distance_to(Vector2(spot[0], spot[2])) > 0.3:
				send(one, spot)
			k += 1


# --- shooting ---

func muzzle(gun: int, left: bool) -> Vector3:
	var all: Array = written.get("ports_l" if left else "ports_r", [])
	if all.is_empty():
		var one := Vector3(float(ship.numbers.wide) * (0.5 if left else -0.5), 1.4, 0)
		if not mates.is_empty():
			one.y = mates[gun % mates.size()].position.y + 1.0
		return model.global_transform * one
	var one: Array = all[gun % all.size()]
	return model.global_transform * Vector3(one[0], one[1], one[2])


func shoot(gun: int, left: bool) -> void:
	var names := _guns.keys().filter(func(one: String) -> bool: return one.begins_with("GunL" if left else "GunR"))
	if not names.is_empty():
		_pops[_guns[names[gun % names.size()]]] = 1.0
	if not mates.is_empty():
		mates[gun % mates.size()].act("throw")
	_bump = maxf(_bump, 0.5)


## side: where the push comes from, 1 = left.
func rock(side: float, strong: float) -> void:
	_rocks += side * strong


func hop() -> void:
	_hop = 0.0


## Under a hill of snow, with a white flag.
func bury() -> void:
	if _heap:
		return
	_heap = SeaKit.light("heap")
	model.add_child(_heap)
	var flag := SeaKit.light("white")
	flag.name = "White"
	model.add_child(flag)
	_under = 0.0
	for one in mates:
		one.act("joy")


func _snow_hill(delta: float) -> void:
	if _heap == null:
		return
	_under = move_toward(_under, 1.0 if ship.state == "beaten" else 0.0, delta * (1.5 if ship.state == "beaten" else 0.7))
	var grown := 1.0 - pow(1.0 - _under, 3.0)
	var eye := float(written.get("eye", 2.0))
	_heap.position.y = eye * 0.62
	_heap.scale = Vector3(float(ship.numbers.wide) * (0.7 + 0.35 * grown), maxf(0.05, (eye * 0.38 + 2.9) * grown), float(ship.numbers.long) * (0.6 + 0.24 * grown))
	var flag := model.get_node_or_null("White") as Node3D
	if flag:
		flag.position = Vector3(0.0, (eye + 1.9) * grown, float(ship.numbers.long) * 0.12)
		flag.scale = Vector3.ONE * maxf(0.05, 2.0 * grown)
		flag.rotation = Vector3(0, 0.5 * sin(_time * 1.3) + 1.2, 0.12 * sin(_time * 4.0))
	for i in mates.size():  # they look out of it
		var spot: Array = spots("crew")[i]
		mates[i].set_meta("floor", float(spot[1]) + grown * (0.9 if absf(float(spot[2])) < float(ship.numbers.long) * 0.3 else 0.3))
	if _under <= 0.0 and ship.state != "beaten":
		_heap.queue_free()
		_heap = null
		if flag:
			flag.queue_free()


func _float(delta: float) -> void:
	var high := 6.0 + 0.35 * sin(_time * 1.6) if ship.bubble > 0.0 else 0.0
	_lift = lerpf(_lift, high, 1.0 - exp(-(2.2 if high > _lift else 7.0) * delta))
	if _ball == null and ship.bubble > 0.0:
		_ball = MeshInstance3D.new()
		_ball.mesh = SeaBlasts.bubble()
		_ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		model.add_child(_ball)
	if _ball:
		_ball.visible = ship.bubble > 0.0
		var wide := float(ship.numbers.long) * 0.66 * (1.0 + 0.02 * sin(_time * 5.0))
		_ball.scale = Vector3(wide * 0.9, wide * 0.95, wide)
		_ball.position.y = float(written.get("height", 12.0)) * 0.34


## Flags of ships that were boarded, on both sides of the stern.
func show_trophies(flags: Array) -> void:
	for old in model.find_children("Trophy_*", "Node3D", false, false):
		old.queue_free()
	if deck == null:
		return
	var rows: Array[Vector3] = []  # how far one can walk to the side, from the stern on
	for y in deck.size.y:
		var z := deck.from.y + y * deck.step
		var wide := -1.0
		var high := 0.0
		for x in deck.size.x:
			var h := deck.height_of(Vector2i(x, y))
			if h > SeaDeck.NO:
				wide = maxf(wide, deck.from.x + x * deck.step)
				high = h
		if wide > 0.4:
			rows.append(Vector3(wide, high, z))
	if rows.is_empty():
		return
	for i in flags.size():
		var row := rows[mini(1 + (i >> 1) * 5, rows.size() - 1)]
		var side := 1.0 if i % 2 == 0 else -1.0
		var flag := SeaKit.light("trophy_" + str(flags[i]))
		flag.name = "Trophy_" + str(flags[i])
		model.add_child(flag)
		flag.position = Vector3(side * (row.x + 0.42), row.y + 0.5, row.z)
		flag.rotation = Vector3(0, PI + side * 0.35, -side * 0.18)


func hit(strong := 1.0) -> void:
	_bump = maxf(_bump, minf(1.6, strong))
	for one in mates:
		if one.mood == "idle":
			one.act("idle")


func cheer(what := "hop") -> void:
	for one in crew:
		if one.free or one.index == 0:
			(one.who as Penguin).trick(what)
	for one in mates:
		one.act("joy")


# --- every frame ---

func pose(delta: float, near: bool) -> void:
	_time += delta
	_gone = move_toward(_gone, 1.0 if ship.hidden > 0.0 else 0.0, delta * 2.6)
	near = near and (_gone < 0.99 or ship.kind == "shark")
	visible = near
	if not near:
		_trail.clear()
		_ribbon.hide()
		return
	var long: float = ship.numbers.long
	var lie := SeaWaves.lie(ship.at, ship.yaw, long, ship.numbers.wide, world.clock)
	_bump = maxf(0.0, _bump - delta * 2.0)
	var rough := SeaWaves.rough(ship.at)
	var flies := ship.air > 0.08
	if flies:
		lie.y = _tilt.y + delta * 0.9  # the bow sinks in the air
		lie.z = _tilt.z * 0.96
	lie.z = clampf(lie.z, -0.26, 0.26)
	var quick := 1.0 - exp(-(5.0 + 9.0 * rough) * delta) if delta > 0.0 else 1.0
	if not is_nan(ship.steep):  # carried over a rainbow or through the air
		lie.y = ship.steep
		lie.z = 0.0
		quick = 1.0 - exp(-12.0 * delta)
	_turn = lerpf(_turn, ship.steer, 1.0 - exp(-3.0 * delta))
	_tilt = _tilt.lerp(lie, quick)
	_rocks += (-_rock * 30.0 - _rocks * 3.2) * delta
	_rock = clampf(_rock + _rocks * delta, -0.34, 0.34)
	_hop += delta
	_float(delta)
	_snow_hill(delta)
	_furl = move_toward(_furl, 1.0 if furled or ship.state == "beaten" else 0.0, delta * 1.8)
	position = Vector3(ship.at.x, _tilt.x if is_nan(ship.high) else ship.high, ship.at.y)
	if ship.lift > 0.0:  # in the air: no waves
		var high := smoothstep(0.0, 4.0, ship.lift)
		position.y = lerpf(position.y, 0.0, high) + ship.lift + 0.35 * sin(_time * 0.9) * high
		_tilt.y *= 1.0 - high * 0.9
		_tilt.z *= 1.0 - high * 0.9
	if ship.kind == "shark":
		position.y -= 11.0 * smoothstep(0.0, 1.0, _gone)
	position.y += _lift + (3.4 * sin(_hop / 1.25 * PI) if _hop < 1.25 else 0.0)
	var pitch := _tilt.y * (0.8 + 0.25 * rough) - 0.012 * ship.speed / ship.top
	var roll := _tilt.z * 0.8 + _turn * 0.05 * ship.speed / ship.top + _bump * 0.07 * sin(_time * 17.0) + _rock
	basis = Basis(Vector3.UP, ship.yaw) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)
	if _gone > 0.0 and ship.kind != "shark":
		basis = basis.scaled_local(Vector3.ONE * maxf(0.02, 1.0 - smoothstep(0.0, 1.0, _gone)))
	for node: Node3D in _spins:
		node.rotate_object_local(_spins[node], delta * (0.8 + 7.0 * ship.speed / ship.top if _spins[node] != Vector3.UP else 1.4))
	if _smoke:
		_smoke.emitting = ship.sail > 0.1
	var wind := clampf(0.22 + 0.78 * ship.speed / ship.top, 0.2, 1.05) + 0.18 * rough
	for i in _sails.size():
		var rest := _sail_rest[i]
		_sails[i].visible = _furl < 0.98
		_sails[i].scale = Vector3(rest.x, rest.y * (1.0 - 0.93 * smoothstep(0.0, 1.0, _furl)), rest.z * (wind + 0.05 * sin(_time * 2.3 + i) + 0.35 * _bump * sin(_time * 21.0 + i)))
	if _wheel:
		_wheel.basis = _wheel_rest * Basis(Vector3.BACK, _turn * 2.4)
	if _rudder:
		_rudder.rotation.y = _turn * 0.5
	for gun: Node3D in _pops.keys():
		var left := maxf(0.0, _pops[gun] - delta * 2.5)
		if not gun.has_meta("rest"):
			gun.set_meta("rest", gun.position)
		var rest: Vector3 = gun.get_meta("rest")
		gun.position = rest - Vector3(signf(rest.x) * 0.45 * left, 0, 0)
		_pops[gun] = left
		if left <= 0.0:
			_pops.erase(gun)
	_aside = move_toward(_aside, aside, delta * 0.9)
	for node: Node3D in _others:
		_move_part(node, _others[node])
		if _aside != 0.0 and ship.kind == "octopus" and (str(node.name).begins_with("Arm") or str(node.name) == "Head"):
			var t := absf(_aside)
			node.position += Vector3(_aside * (float(ship.numbers.wide) * 0.5 + 8.0), -2.7 * t + 5.0 * sin(t * PI), 0.0)
	_show_snow()
	if ship.human and not crew.is_empty():
		_crew_lives(delta)
	_draw_trail()


func _move_part(node: Node3D, rest: Transform3D) -> void:
	var what := str(node.name)
	var k := node.get_index() * 1.7
	if what.begins_with("Oar"):
		node.transform = rest.rotated_local(Vector3.UP, 0.4 * sin(_time * 2.4)).rotated_local(Vector3.BACK, 0.2 * cos(_time * 2.4))
	elif what.begins_with("Flipper"):  # the turtle swims
		var left := 1.0 if rest.origin.x > 0.0 else -1.0
		node.transform = rest.rotated_local(Vector3.BACK, left * 0.38 * sin(_time * 2.0 + (1.2 if what.begins_with("FlipperB") else 0.0))).rotated_local(Vector3.UP, left * 0.22 * cos(_time * 2.0))
	elif what.begins_with("Wing"):
		node.transform = rest.rotated_local(Vector3.BACK, (1.0 if rest.origin.x > 0.0 else -1.0) * (0.10 + 0.24 * sin(_time * (1.2 + 1.8 * ship.speed / ship.top))))
	elif what.begins_with("Ghost"):
		node.transform = rest.translated_local(Vector3(0.6 * sin(_time * 0.8 + k), 0.7 * sin(_time * 1.3 + k * 2.0), 0.0)).rotated_local(Vector3.UP, 0.4 * sin(_time * 0.7 + k))
	elif what.begins_with("Flame"):
		node.scale = rest.basis.get_scale() * Vector3(1.0 + 0.12 * sin(_time * 11.0 + k), 1.0 + 0.2 * sin(_time * 9.0 + k * 1.7), 1.0 + 0.12 * cos(_time * 12.0 + k))
	elif what == "Duck":
		node.transform = rest.translated_local(Vector3.UP * 0.10 * sin(_time * 2.2)).rotated_local(Vector3.BACK, 0.12 * sin(_time * 1.9) + 0.3 * _bump * sin(_time * 15.0)).rotated_local(Vector3.UP, 0.25 * sin(_time * 0.6))
	elif what.begins_with("Leg"):
		node.transform = rest.rotated_local(Vector3.BACK, 0.22 * sin(_time * 3.2 + k)).rotated_local(Vector3.UP, 0.2 * cos(_time * 3.2 + k))
	elif what.begins_with("Claw"):
		node.transform = rest.rotated_local(Vector3.UP, 0.16 * sin(_time * 1.4 + k)).rotated_local(Vector3.RIGHT, 0.10 * sin(_time * 1.9 + k) - 0.5 * _bump)
	elif what.begins_with("Arm"):
		node.transform = rest.rotated_local(Vector3.BACK, 0.14 * sin(_time * 1.6 + k)).rotated_local(Vector3.RIGHT, 0.14 * sin(_time * 1.2 + k * 2.0))
	else:
		node.transform = rest.translated_local(Vector3.UP * 0.05 * sin(_time * 2.6 + k)).rotated_local(Vector3.BACK, 0.05 * sin(_time * 1.7 + k))


func _show_snow() -> void:
	var many := ceili(ship.covered() * _snow.size() - 0.05)
	if many == _snows:
		return
	for i in _snow.size():
		var on := i < many
		if on and not _snow[i].visible and _snows >= 0:
			_snow[i].scale = Vector3.ONE * 0.92
			_snow[i].create_tween().tween_property(_snow[i], "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_snow[i].visible = on
	_snows = many


## A ribbon through the last places of the stern.
func _draw_trail() -> void:
	var stern := ship.at - ship.ahead() * float(ship.numbers.long) * 0.42
	var bow := ship.at + ship.ahead() * float(ship.numbers.long) * 0.46
	var here := Vector3(stern.x, stern.y, ship.yaw)
	if _trail.is_empty() or Vector2(_trail[0].x, _trail[0].y).distance_to(stern) > TRAIL_STEP:
		_trail.push_front(here)
		if _trail.size() > TRAIL:
			_trail.pop_back()
	var strength := clampf(1.0 - ship.lift / 2.0, 0.0, 1.0) * (1.0 - _gone) * clampf(ship.rush() / 7.0, 0.0, 1.0) * (0.35 if ship.air > 0.08 else 1.0)
	_ribbon.visible = strength > 0.05 and _trail.size() > 2
	if not _ribbon.visible:
		return
	_ribbon.global_transform = Transform3D.IDENTITY
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	var half := float(ship.numbers.wide) * 0.5
	var rows: Array[Vector4] = [Vector4(bow.x, bow.y, ship.yaw, 0.5), Vector4(ship.at.x + ship.ahead().x * float(ship.numbers.long) * 0.2, ship.at.y + ship.ahead().y * float(ship.numbers.long) * 0.2, ship.yaw, half + 0.7), Vector4(here.x, here.y, here.z, half + 1.0)]
	for i in _trail.size():
		rows.append(Vector4(_trail[i].x, _trail[i].y, _trail[i].z, half + 1.2 + i * 0.22))
	for i in rows.size():
		var row := rows[i]
		var side := Vector2(cos(row.z), -sin(row.z))
		var age := float(i) / (TRAIL + 2)
		for k in 5:
			var across := k * 0.5 - 1.0
			points.append(Vector3(row.x + side.x * across * row.w, 0, row.y + side.y * across * row.w))
			uvs.append(Vector2(across, age))
			colors.append(Color(1, 1, 1, strength))
		if i > 0:
			for k in 4:
				var a := (i - 1) * 5 + k
				order.append_array([a, a + 1, a + 5, a + 1, a + 6, a + 5])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = order
	_mesh.clear_surfaces()
	_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
