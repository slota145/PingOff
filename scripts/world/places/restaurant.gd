extends Place
## The fish restaurant: a peck at the bell, a plate pops up, the penguin carries it on its head to a stool and eats. The big fish on the
## roof wags its tail and spits water when tapped.

## The counter looks this way (TURN in tools/blender/lands/restaurant.py).
const COUNTER := 0.5
const BITES := 4

var _wag := 0.0
var _next_wag := 5.0
var _ring := 0.0
var _orders: Array[Resident] = [null, null, null]
var _stools: Array[Resident] = [null, null, null, null]
## The plates in use: who, node, and up = carried on the head.
var _plates: Array[Dictionary] = []


func _build() -> void:
	seats = 4
	guests = 3
	rest = 12.0
	tall = 4.6
	node("Dish").hide()
	_make_smoke()


func _make_smoke() -> void:
	var smoke := CPUParticles3D.new()
	var ball := Puff.ball(Color(1, 1, 1, 0.30), 0.22)
	(ball.material as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smoke.mesh = ball
	smoke.amount = 9
	smoke.lifetime = 3.0
	smoke.preprocess = 3.0
	smoke.direction = Vector3(0.25, 1, 0)
	smoke.spread = 9.0
	smoke.gravity = Vector3.ZERO
	smoke.initial_velocity_min = 0.45
	smoke.initial_velocity_max = 0.65
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(0.6, 1.0))
	grow.add_point(Vector2(1, 0.0))
	smoke.scale_amount_curve = grow
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	smoke.position = point("smoke") - position
	_model.add_child(smoke)


func _process(delta: float) -> void:
	super(delta)
	for plate: Dictionary in _plates.duplicate():
		var who: Variant = plate.who
		if not is_instance_valid(who) or (who as Resident).toy != id:  # called away: the plate is gone
			puff((plate.node as Node3D).global_position, 10, 70.0, 2.0, Color.WHITE, 0.05, 0.5)
			_remove(plate)
		elif plate.up:
			_on_head(plate)


func _live(delta: float) -> void:
	_next_wag -= delta
	if _next_wag <= 0.0:
		_next_wag = randf_range(6.0, 13.0)
		_wag = maxf(_wag, 0.4)
	_wag = move_toward(_wag, 0.0, delta * 0.5)
	_ring = move_toward(_ring, 0.0, delta * 1.6)
	var fish := node("Fish")
	fish.rotation = Vector3(0.10 * _wag * sin(_time * 13.0), 0.16 * _wag * sin(_time * 17.0), 0.12 * _wag * sin(_time * 9.0))
	node("Tail").rotation.y = 0.75 * _wag * sin(_time * 17.0 - 0.8)
	node("Bell").rotation = Vector3(0.35 * _ring * sin(_time * 40.0), 0, 0.35 * _ring * cos(_time * 34.0))


func _tapped() -> void:
	_wag = 1.0
	sound("boing", -8.0, 0.75)
	sound("splash", -12.0, 1.5)
	var away := Vector3(-0.75, 0.55, 0.42)
	for i in 2:
		puff(point("mouth"), 26, 9.0, 5.0 + 1.5 * i, [Color("#dff8ff"), Color("#8fdcff")][i], 0.06, 1.1, away)


# --- plates ---

func _serve(who: Resident, at: Vector3) -> void:
	var dish := node("Dish").duplicate() as Node3D
	add_child(dish)
	dish.global_position = at
	dish.show()
	dish.scale = Vector3.ONE * 0.05
	dish.rotation.y = randf_range(-0.5, 0.5)
	var pop := dish.create_tween()
	pop.tween_property(dish, "scale", Vector3.ONE * 1.25, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_plates.append({"who": who, "node": dish, "up": false})
	puff(at + Vector3(0, 0.1, 0), 14, 80.0, 2.2, Color.WHITE, 0.07, 0.6)
	sound("jump", -12.0, 1.4)


func _plate(who: Resident) -> Dictionary:
	for plate in _plates:
		if plate.who == who:
			return plate
	return {}


func _remove(plate: Dictionary) -> void:
	_plates.erase(plate)
	(plate.node as Node3D).queue_free()


func _head(who: Resident) -> Vector3:
	return who.position + Vector3(0, who.tall() * 0.97, 0)


func _on_head(plate: Dictionary) -> void:
	var dish := plate.node as Node3D
	var who := plate.who as Resident
	dish.global_position = _head(who) + Vector3(sin(_time * 7.0) * 0.05, 0.02, 0)
	dish.rotation = Vector3(0.12 * sin(_time * 8.0), dish.rotation.y, 0.16 * sin(_time * 7.0))


## A step: the plate flies in an arc; from and to are asked at that moment.
func _throw(who: Resident, to: Callable, time_: float, up_after: bool) -> void:
	var from := {"at": Vector3.ZERO}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var plate := _plate(who)
		if plate.is_empty():
			return true
		var dish := plate.node as Node3D
		if time <= delta * 1.5:
			plate.up = false
			from.at = dish.global_position
		var t := clampf(time / time_, 0.0, 1.0)
		dish.global_position = (from.at as Vector3).lerp(to.call(), t) + Vector3.UP * sin(t * PI) * 0.55
		dish.rotation = Vector3(0, dish.rotation.y + delta * 9.0 * (1.0 - t), 0)
		who.watch = Vector2(0, 0.25 * sin(t * PI))
		who.wings = 0.4 * sin(t * PI)
		who.eyes = "happy"
		if t >= 1.0:
			plate.up = up_after
			who.watch = Vector2.INF
			who.wings = 0.0
		return t >= 1.0})


# --- a meal ---

func _free(list: Array[Resident], who: Resident) -> int:
	for i in list.size():
		if not is_instance_valid(list[i]) or list[i].toy != id or list[i] == who:
			return i
	return -1


func _play(who: Resident, hurry: bool) -> void:
	var speed := 1.9 if hurry else 1.25
	var stool := _free(_stools, who)
	var place := _free(_orders, who)
	if stool < 0:
		stool = 0
	_stools[stool] = who
	if place >= 0:
		_orders[place] = who
	else:
		place = randi() % 3  # everybody orders here: beside somebody who is about to go
	var order := point("order%d" % (place + 1))
	walk(who, order.x - position.x, order.z - position.z, speed)
	enter(who)
	who.steps.append({"face": COUNTER + PI})
	# ding!
	var rung := {"yes": false}
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.lean = Vector2(0.38 * sin(clampf(time / 0.45, 0.0, 1.0) * PI), 0)
		if time > 0.2 and not rung.yes:
			rung.yes = true
			_ring = 1.0
			sound("bell", -7.0, randf_range(0.95, 1.12))
		return time > 0.55})
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		_serve(who, point("serve%d" % (place + 1)))})
	who.steps.append({"trick": "hop"})
	_throw(who, _head.bind(who), 0.5, true)
	# with the plate on the head to the stool
	var seat := point("seat%d" % (stool + 1))
	var side := -1.0 if stool % 2 == 0 else 1.0
	who.steps.append({"call": func() -> void:
		var at := _free_order(who)
		if at >= 0:
			_orders[at] = null})
	walk(who, seat.x - position.x + side * 0.3, seat.z - position.z - 0.5, speed)
	leap(who, seat, 0.55, 0.5)
	who.steps.append({"call": sound.bind("creak", -16.0, 1.5)})
	who.steps.append({"face": -side * 0.72})
	var table := point("dish%d" % (stool + 1))
	_throw(who, func() -> Vector3: return table, 0.45, false)
	var meal := {"bites": 0}
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		var t := time / 0.85
		var bite := fposmod(t, 1.0)
		who.eyes = "happy"
		who.lean = Vector2(0.42 * pow(sin(minf(bite / 0.62, 1.0) * PI), 1.5), 0.05 * sin(time * 9.0))
		who.beak = 1.0 if bite > 0.12 and bite < 0.30 else maxf(0.0, 0.45 * sin(time * 24.0)) if bite > 0.45 else 0.0
		who.wings = 0.10 + 0.12 * absf(sin(time * 7.0))
		if bite > 0.30 and meal.bites <= int(t) and meal.bites < BITES:
			meal.bites += 1
			_bite(who, table, float(meal.bites) / BITES)
		return t >= BITES})
	who.steps.append({"call": func() -> void:
		who.lean = Vector2.ZERO
		who.beak = 0.0
		who.wings = 0.0
		_clear(who)
		sound("coo", -7.0, who.pitch)
		puff(_head(who) + Vector3(0, 0.1, 0), 9, 55.0, 2.2, Color("#ff7f9e"), 0.07, 1.0, Vector3.UP, -1.5)})
	who.steps.append({"trick": ["wobble", "stretch", "flap"].pick_random()})
	leave(who, seat.x - position.x + side * 0.4, seat.z - position.z - 0.7, ["dance", "hop", "wave"].pick_random())


func _free_order(who: Resident) -> int:
	for i in _orders.size():
		if is_instance_valid(_orders[i]) and _orders[i] == who:
			return i
	return -1


func _bite(who: Resident, at: Vector3, eaten: float) -> void:
	var plate := _plate(who)
	if not plate.is_empty():
		var meal := (plate.node as Node3D).find_child("Meal", true, false) as Node3D
		if meal:
			meal.scale = Vector3.ONE * maxf(0.02, 1.0 - eaten)
	sound("munch", -9.0, randf_range(0.9, 1.15) * who.pitch)
	for color: Color in [Color("#8ec5ee"), Color("#ffe08a"), Color("#fff6ea")]:
		puff(at + Vector3(0, 0.15, 0), 7, 62.0, 3.0, color, 0.045, 0.8)


## The empty plate spins into the air and is gone.
func _clear(who: Resident) -> void:
	var plate := _plate(who)
	if plate.is_empty():
		return
	_plates.erase(plate)
	var dish := plate.node as Node3D
	var up := dish.create_tween().set_parallel()
	up.tween_property(dish, "position:y", dish.position.y + 1.5, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	up.tween_property(dish, "rotation:y", dish.rotation.y + 14.0, 0.6)
	up.tween_property(dish, "scale", Vector3.ONE * 0.02, 0.25).set_delay(0.35)
	up.chain().tween_callback(func() -> void:
		puff(dish.global_position, 12, 180.0, 1.8, Color("#ffe680"), 0.05, 0.6, Vector3.UP, -2.0)
		dish.queue_free())
