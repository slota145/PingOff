extends Place
## A fort for a snowball fight: penguins go in through the gate, pop up on the towers and throw. Those outside throw back.

const WINDUP := 0.55  # seconds from lifting the wing to the throw
const SIZE := 0.8  # of a penguin on a tower

var _towers: Array[int] = [0, 0, 0, 0]  # who stands on them
var _balls: Array[Dictionary] = []
var _ball: SphereMesh
var _open := 0.0  # seconds the gate stays open
var _wind := 0.0
var _greet := 0  # snowballs for the player after a tap
var _cloth: Array[ShaderMaterial] = []
var _door: Node3D


func _build() -> void:
	seats = 4
	guests = 3
	tall = 5.3
	_door = node("Door")
	_ball = Puff.ball(Color("#f6faff"), 0.17)
	(_ball.material as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	for what: String in ["FlagA", "FlagB"]:
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/shaders/flutter.gdshader")
		(node(what) as MeshInstance3D).set_surface_override_material(0, look)
		_cloth.append(look)


func _live(delta: float) -> void:
	_wind = move_toward(_wind, 0.0, delta * 0.3)
	for i in 2:
		_cloth[i].set_shader_parameter("time", _time * (1.0 if i == 0 else 1.12) + i)
		_cloth[i].set_shader_parameter("wind", _wind)
		node("FlagA" if i == 0 else "FlagB").rotation.y = 0.25 + 0.18 * sin(_time * 0.9 + i * 2.0)
	_open = maxf(0.0, _open - delta)
	_door.rotation.y = lerpf(_door.rotation.y, -1.9 if _open > 0.0 else 0.0, 1.0 - exp(-9.0 * delta))
	for ball in _balls.duplicate():
		_fly(ball, delta)


func _tapped() -> void:
	_wind = 1.6
	_greet = 2
	sound("horn", -6.0)
	for i in 4:  # snow falls off the towers
		puff(point("tower%d" % i) + Vector3(0, 0.6, 0.9), 10, 70.0, 2.0, Color("#f6faff"), 0.07)


# --- into the castle and up a tower ---

func _play(who: Resident, _hurry: bool) -> void:
	var me := who.get_instance_id()
	for i in 4:
		if _towers[i] == me:
			_towers[i] = 0
	var gate := point("gate")
	var here := {"tower": -1, "from": gate}
	walk(who, gate.x - position.x + randf_range(-0.9, 0.9), gate.z - position.z + randf_range(0.0, 0.5))
	who.steps.append({"act": func(_t: float, _delta: float) -> bool:  # one by one
		return users().filter(func(other: Resident) -> bool: return other.away and other.visible and other.scale.x > 0.99 and other != who).is_empty()})
	enter(who)
	who.steps.append({"call": func() -> void:
		_open = 1.6
		here.from = who.position
		sound("creak", -14.0, 1.3)})
	who.steps.append({"call": func() -> void:
		who.steps.insert(1, {"face": atan2(point("inside").x - who.position.x, point("inside").z - who.position.z)})})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		var t := clampf(time / 0.55, 0.0, 1.0)
		who.waddle = 1.0
		who.walked += delta * 1.6
		who.position = (here.from as Vector3).lerp(point("inside"), t)
		who.scale = Vector3.ONE * lerpf(1.0, 0.62, t)
		return t >= 1.0})
	who.steps.append({"act": func(time: float, delta: float) -> bool:  # up the stairs: digging and snow over the walls
		who.waddle = 0.0
		who.hide()
		if int(time * 2.5) != int((time - delta) * 2.5):
			sound("dig", -14.0, randf_range(1.0, 1.3))
			puff(spot(randf_range(-0.8, 0.8), -0.9, 1.0), 8, 40.0, 3.2, Color("#f6faff"), 0.08)
		return time > 0.85})
	who.steps.append({"call": func() -> void:
		here.tower = _free_tower(who)
		if here.tower >= 0:
			_towers[here.tower] = me
			who.position = point("tower%d" % here.tower)
			who.rotation.y = randf_range(-0.4, 0.4)})
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if here.tower < 0:
			return true
		if time <= delta * 1.5:
			who.show()
			who.quack()
			sound("egg_land", -9.0, 1.2)
			puff(point("tower%d" % here.tower) + Vector3(0, 0.3, 0), 22, 60.0, 3.2, Color("#f6faff"), 0.09)
		return _pop_up(who, here.tower, time)})
	who.steps.append({"trick": ["wave", "flap"].pick_random()})
	for i in randi_range(3, 5):
		_throw(who, func() -> bool: return here.tower >= 0)
		if randf() < 0.4:  # laughs
			who.steps.append({"call": func() -> void: who.quack()})
			who.steps.append({"trick": ["hop", "wobble", "flap"].pick_random()})
	# down in one brave jump
	who.steps.append({"act": func(time: float, _delta: float) -> bool:
		who.wings = 1.0
		who.scale = Vector3.ONE * lerpf(SIZE, 1.0, clampf(time * 3.0, 0.0, 1.0))
		return time > 0.35})
	var down := {"jump": Vector3.ZERO, "high": 1.2, "time": 0.95}
	who.steps.append({"call": func() -> void:
		who.show()
		who.scale = Vector3.ONE
		sound("jump", -10.0)
		var side := signf(who.position.x - position.x)
		down.jump = map.free_near(spot(side * randf_range(1.0, 2.6), randf_range(2.0, 2.9)))})
	who.steps.append(down)
	who.steps.append({"call": func() -> void:
		if here.tower >= 0:
			_towers[here.tower] = 0
		sound("snow_boom", -10.0)
		puff(who.position, 26, 80.0, 3.0, Color("#f4faff"), 0.09)
		leave(who, who.position.x - position.x, who.position.z - position.z, "flop")})


## Whether somebody else with this number (get_instance_id) plays here now; numbers, because a penguin may leave the bay for good.
func _busy(number: int, me: Resident) -> bool:
	return users().any(func(who: Resident) -> bool: return who != me and who.get_instance_id() == number)


## A tower nobody stands on.
func _free_tower(who: Resident) -> int:
	var free: Array[int] = []
	for i in 4:
		if not _busy(_towers[i], who):
			free.append(i)
	free.shuffle()
	return -1 if free.is_empty() else free[0]


func _pop_up(who: Resident, tower: int, time: float) -> bool:
	var t := clampf(time / 0.4, 0.0, 1.0)
	who.scale = Vector3.ONE * SIZE
	who.position = point("tower%d" % tower) + Vector3(0, lerpf(-0.6, 0.0, t) + sin(t * PI) * 0.7, 0)
	who.wings = sin(t * PI)
	return t >= 1.0


# --- snowballs ---

## Steps: turns to somebody, lifts a wing and throws. When it is called away, the steps are gone and so is the throw.
func _throw(who: Resident, ready: Callable) -> void:
	var aim := {"at": null, "player": false, "yaw": 0.0, "thrown": false}
	who.steps.append({"act": func(time: float, delta: float) -> bool:
		if not ready.call():
			return true
		if time <= delta * 1.5:
			aim.player = _greet > 0 and who.away
			if aim.player:
				_greet -= 1
				aim.yaw = 0.0
			else:
				aim.at = _victim(who)
				if aim.at == null:
					return true
				var to: Vector3 = (aim.at as Resident).position - who.position
				aim.yaw = atan2(to.x, to.z)
		who.rotation.y = lerp_angle(who.rotation.y, aim.yaw, 1.0 - exp(-12.0 * delta))
		who.eyes = "happy"
		who.wings = smoothstep(0.0, WINDUP * 0.8, time) if time < WINDUP else 1.0 - smoothstep(WINDUP, WINDUP + 0.12, time)
		who.lean.x = -0.22 * who.wings + (0.3 * exp(-(time - WINDUP) * 7.0) if time >= WINDUP else 0.0)
		if time >= WINDUP and not aim.thrown:
			aim.thrown = true
			if aim.player or is_instance_valid(aim.at):
				_launch(who, aim.at, aim.player)
		return time > WINDUP + 0.75})


## Somebody to throw at: from a tower those on the snow or on other towers, from the snow those on the towers.
func _victim(who: Resident) -> Resident:
	var below: Array[Resident] = []
	var above: Array[Resident] = []
	for other in enclosure.residents:
		if other == who or other.held or not other.visible or enclosure.island.at(other.position) != self:
			continue
		if other.toy == id and other.scale.x < 0.9 and other.position.y > 1.5:
			above.append(other)
		elif not other.away and other.toy == "":
			below.append(other)
	if who.away and not below.is_empty() and (above.is_empty() or randf() < 0.75):
		return below.pick_random()
	return above.pick_random() if not above.is_empty() else null


func _launch(who: Resident, victim: Resident, player: bool) -> void:
	var ball := MeshInstance3D.new()
	ball.mesh = _ball
	add_child(ball)
	var from := who.position + Vector3(0, who.tall() * who.scale.y * 0.85, 0) + who.basis.orthonormalized().z * 0.35
	var to := enclosure.camera.global_position - enclosure.camera.global_basis.z * 2.2 + enclosure.camera.global_basis.x * randf_range(-0.7, 0.7) \
		- enclosure.camera.global_basis.y * randf_range(-0.1, 0.5)
	if not player:
		to = victim.position + Vector3(0, victim.tall() * victim.scale.y * 0.6, 0)
	ball.global_position = from
	_balls.append({"node": ball, "from": from, "to": to, "who": victim, "by": who, "player": player, "t": 0.0, "long": clampf(from.distance_to(to) * 0.13, 0.45, 1.1)})
	sound("jump", -16.0, 1.6)


func _fly(ball: Dictionary, delta: float) -> void:
	ball.t = minf(1.0, float(ball.t) + delta / float(ball.long))
	var t: float = ball.t
	var shape: MeshInstance3D = ball.node
	shape.global_position = (ball.from as Vector3).lerp(ball.to, t) + Vector3.UP * sin(t * PI) * (0.7 if ball.player else 1.1)
	if t < 1.0:
		return
	var at := shape.global_position
	shape.queue_free()
	_balls.erase(ball)
	puff(at, 26 if ball.player else 18, 180.0, 1.6 if ball.player else 2.6, Color("#f8fbff"), 0.05 if ball.player else 0.08, 0.7)
	sound("snow_boom", -12.0, randf_range(1.2, 1.5))
	if ball.player or not is_instance_valid(ball.who):
		return
	var hit_one: Resident = ball.who
	if hit_one.position.distance_to(ball.to) > 1.8 or hit_one.held:
		return
	if hit_one.toy == id and hit_one.scale.x < 0.9:
		hit_one.lean.x = -0.4  # it only sways: its turn to throw comes
	elif hit_one.toy == "" and not hit_one.away and not is_instance_valid(hit_one.carried):
		# on the snow: shakes it off, laughs and throws back
		hit_one.stop()
		hit_one.steps.append({"trick": ["shake", "slip", "sneeze"].pick_random()})
		if ball.by != null and is_instance_valid(ball.by) and randf() < 0.7:
			_throw(hit_one, func() -> bool: return true)
			hit_one.steps.append({"trick": ["hop", "wobble"].pick_random()})
