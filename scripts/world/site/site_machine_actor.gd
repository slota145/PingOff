class_name SiteMachineActor
extends Node3D
## Shows a SiteMachine: moves the arms, wheels, tracks, the wrecking ball and its chain, and holds the driver.

## The robot puts a foot down.
signal stepped

const LINK := 0.29
const CHAIN := 0.34

var rules: SiteMachine
var kind := ""
var driver: Penguin
var _model: Node3D
var _parts: Dictionary[String, Node3D] = {}
var _rests: Dictionary[String, Transform3D] = {}
var _numbers: Dictionary = {}
var _links: MultiMeshInstance3D
var _chain: MultiMeshInstance3D
var _ball: Node3D
var _shells: Array[Node3D] = []
var _tilt := Vector2.ZERO
var _kick := 0.0
## It has weight: nods when it starts and stops, leans in curves (angle, and how fast it changes).
var _lean := Vector2.ZERO
var _sway := Vector2.ZERO
var _was := 0.0
var _time := 0.0
var _spin := 0.0
var _smoke: CPUParticles3D
var _pose := Vector3.INF
var _gun := 0.0
## The robot walks (half a turn = one step), its arms (angle of the shoulder and the elbow, left and right).
var _stride := 0.0
var _arms := [Vector2(0.1, -0.35), Vector2(0.1, -0.35)]
## The monster truck's body on its springs.
var _spring := 0.0
var _spring_move := 0.0
## Snowballs: the one before the machine, and those on their way.
var _snow: Node3D
var _snows: Array[Node3D] = []


func build(rules_: SiteMachine) -> void:
	rules = rules_
	_smoke = CPUParticles3D.new()
	_smoke.mesh = Puff.ball(Color("#e9edf2"), 0.13)
	_smoke.amount = 10
	_smoke.lifetime = 0.9
	_smoke.direction = Vector3.UP
	_smoke.spread = 12.0
	_smoke.initial_velocity_min = 1.0
	_smoke.initial_velocity_max = 1.8
	_smoke.gravity = Vector3(0, 0.5, 0)
	_smoke.scale_amount_min = 0.5
	_smoke.scale_amount_max = 1.2
	var out := Curve.new()
	out.add_point(Vector2(0, 0.4))
	out.add_point(Vector2(0.4, 1.0))
	out.add_point(Vector2(1, 0.0))
	_smoke.scale_amount_curve = out
	_smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_smoke)
	change()


## Another machine in the same place; the driver stays.
func change() -> void:
	if driver and driver.get_parent():
		driver.get_parent().remove_child(driver)
	for old: Node in [_model, _links, _chain, _ball, _snow]:
		if is_instance_valid(old):
			old.queue_free()
	_links = null
	_chain = null
	_ball = null
	_snow = null
	_parts.clear()
	_rests.clear()
	kind = rules.kind
	_numbers = SiteModel.numbers("machines", kind)
	_model = SiteModel.make(kind)
	add_child(_model)
	for part: Node3D in _model.find_children("*", "Node3D"):
		_parts[str(part.name)] = part
		_rests[str(part.name)] = part.transform
	if _numbers.has("tracks"):
		var road: Dictionary = _numbers.tracks
		var one := int(around(road) / LINK)
		_links = SiteModel.many(SiteModel.mesh("link"), one * 2)
		_links.multimesh.visible_instance_count = one * 2
		_model.add_child(_links)
	if kind == "snowball":
		_snow = SiteModel.make("snowball_ball")
		_snow.top_level = true
		add_child(_snow)
	if kind in ["crane", "magnet"]:
		_ball = SiteModel.make("wreckball" if kind == "crane" else "magnet_shoe")
		_ball.top_level = true
		add_child(_ball)
		_chain = SiteModel.many(SiteModel.mesh("chain"), 30)
		_chain.top_level = true
		add_child(_chain)
	if driver:
		_seat()
	frame(0.0)


## The smoke does not shine at night.
func dim(dark: float) -> void:
	((_smoke.mesh as SphereMesh).material as StandardMaterial3D).albedo_color = Color("#e9edf2").lerp(Color("#7a86bd"), dark)


func seat(who: Penguin) -> void:
	if is_instance_valid(driver):
		driver.queue_free()
	driver = who
	_seat()


func _seat() -> void:
	var at: Node3D = _parts.get("Seat", _model)
	at.add_child(driver)
	driver.transform = Transform3D.IDENTITY
	driver.scale = Vector3.ONE * SiteView.size_of(driver.species)


func kick(how: float) -> void:
	_kick = maxf(_kick, how)
	_spring_move -= 4.5 * how


func frame(delta: float) -> void:
	_time += delta
	_kick = maxf(0.0, _kick - delta * 4.0)
	var ground := rules.ground
	var side := SiteMachine.way(rules.yaw).orthogonal()
	var goal := Vector2((ground.height(rules.front(1.5)) - ground.height(rules.front(-1.5))) / 3.0, (ground.height(rules.at - side * 1.2) - ground.height(rules.at + side * 1.2)) / 2.4)
	if rules.air:  # the nose follows the way it flies
		goal = Vector2(clampf(rules.up / maxf(rules.speed, 5.0), -0.55, 0.7), 0.0)
	elif rules.steep != 0.0:
		goal = Vector2(rules.steep, 0.0)
	_tilt = _tilt.lerp(goal, 1.0 - exp(-(9.0 if not rules.air else 4.0) * delta))
	if delta > 0.0:
		var push := Vector2(clampf((rules.speed - _was) / delta, -16.0, 16.0) * 0.0075, clampf(rules.veer * rules.speed, -20.0, 20.0) * 0.0045)
		_was = rules.speed
		_sway += ((push - _lean) * 130.0 - _sway * 11.0) * minf(delta, 0.034)
		_lean = (_lean + _sway * minf(delta, 0.034)).clampf(-0.14, 0.14)
	var hum := sin(_time * 47.0) * 0.006 * (1.5 if rules.working else 1.0) + sin(_time * 40.0) * 0.05 * _kick
	position = Vector3(rules.at.x, rules.high + hum, rules.at.y)
	basis = Basis(Vector3.UP, rules.yaw) * Basis(Vector3.RIGHT, -atan(_tilt.x) - 0.05 * _kick - _lean.x) * Basis(Vector3.BACK, -atan(_tilt.y) + _lean.y)
	if rules.flip > 0.0:  # a somersault round its own middle
		var before := basis
		basis = before * Basis(Vector3.RIGHT, -TAU * smoothstep(0.0, 1.0, rules.flip))
		position += (before.y - basis.y) * 2.0
	_roll()
	var cab: Node3D = _parts.get("Turret", _parts.get("Cab"))
	if cab and kind in ["excavator", "jaws", "drill", "crane", "tank", "magnet", "firetruck"]:
		cab.rotation.y = rules.cab
	match kind:
		"excavator":
			_arm("Bucket", lerpf(-0.9, -2.75, rules.curl), delta)
			_show("Load", clampf(rules.load / 1.6, 0.0, 1.15))
		"jaws":
			var off := atan2(rules.lift - 2.0, 3.4)
			_arm("Jaw", clampf(off, -1.1, 0.7), delta)
			_turn("JawLow", Vector3.RIGHT, 0.85 * (1.0 - rules.curl) - 0.06)
		"drill":
			_arm("Drill", -PI / 2.0 if rules._target == null or rules.act == "" else 0.0, delta)
			_spin += delta * (13.0 if rules.act != "" else 0.6)
			_turn("SpinDrill", _axis("SpinDrill"), _spin)
		"dozer":
			_shift("Blade", Vector3(0, 0.55 * (1.0 - rules.curl), 0))
			_show("Load", clampf(rules.load / 7.0, 0.0, 1.2))
		"truck":
			_turn("Bed", Vector3.RIGHT, -0.95 * smoothstep(0.0, 1.0, rules.curl))
			_show("Load", clampf(rules.load / SiteMachine.SAND, 0.0, 1.0))
		"mixer":
			_spin += delta * (5.0 if rules.working else 1.6)
			_turn("SpinDrum", _axis("SpinDrum"), _spin)
		"tank":
			var back := -0.45 * rules.curl if rules.act == "load" else 0.0
			_shift("Barrel", Vector3(0, 0, back))
			_turn("SwayFlag", Vector3.UP, 0.25 * sin(_time * 5.0))
		"crane":
			_hoist()
		"robot":
			_walk(delta)
		"vacuum":
			var blows := 0.0 if not rules.working else 0.05
			_turn("Hose", Vector3.UP, rules.cab)
			if _parts.has("Hose"):  # it swallows: the hose swells
				_parts["Hose"].scale = Vector3.ONE * (1.0 + blows * sin(_time * 30.0) + 0.25 * _kick)
			_show("Load", rules.load)
		"snowball":
			_turn("Arms", Vector3.RIGHT, -0.5 * sin(clampf(rules.time / 0.45, 0.0, 1.0) * PI) if rules.act == "kick" else -0.12 * (rules.snow - 1.0))
			var here := SiteCrazy.before(rules)
			_snow.global_transform = Transform3D(rules.roll * Basis.from_scale(Vector3.ONE * rules.snow / 0.965), Vector3(here.x, rules.ground.height(here) + rules.snow * 0.96, here.y))
			_snow.visible = rules.act != "kick"
		"monster":
			var step := minf(delta, 0.034)
			_spring_move += (((0.22 if rules.air else 0.0) - _spring) * 170.0 - _spring_move * 8.0) * step
			_spring = clampf(_spring + _spring_move * step, -0.42, 0.4)
			_shift("Body", Vector3(0, _spring + 0.02 * sin(_time * 23.0) * clampf(absf(rules.speed) / 8.0, 0.0, 1.0), 0))
			if _parts.has("Body"):
				_parts["Body"].basis = _rests["Body"].basis * Basis(Vector3.RIGHT, -_lean.x * 1.6) * Basis(Vector3.BACK, _lean.y * 1.6)
		"magnet":
			_hoist_magnet()
		"firetruck":
			var ahead := rules.jet_way(0.04) - rules.jet_way(0.0)
			var goal_ := atan2(ahead.y, Vector2(ahead.x, ahead.z).length()) if rules.jet > 0.0 or rules.looks() else 0.12
			_gun = lerpf(_gun, clampf(goal_, -0.18, 1.0), 1.0 - exp(-10.0 * delta))
			_turn("Gun", Vector3.RIGHT, -_gun)
			_shift("Gun", Vector3(0, 0, -0.03 + 0.02 * sin(_time * 60.0)) if rules.jet > 0.0 else Vector3.ZERO)
	_rams()
	if _parts.has("Exhaust"):
		_smoke.global_position = _parts["Exhaust"].global_position
	_smoke.speed_scale = 1.7 if rules.working or rules.speed > 2.0 else 0.8
	_balls()
	_snowballs()


## The robot: legs swing, arms swing against them or strike.
func _walk(delta: float) -> void:
	var fast := clampf((absf(rules.speed) + absf(rules.veer) * 1.3) / 7.0, 0.0, 1.0) if not rules.air else 0.0
	var before := int(_stride / PI)
	_stride += delta * lerpf(5.0, 9.5, fast) * float(fast > 0.06)
	if int(_stride / PI) != before:
		stepped.emit()
	var swing := sin(_stride) * 0.75 * fast
	var down := 0.16 * absf(sin(_stride)) * fast
	for side in 2:
		var one := swing * (1.0 if side == 0 else -1.0)
		var lifted := maxf(0.0, cos(_stride) * (1.0 if side == 0 else -1.0)) * fast
		if rules.air:
			one = -0.5 if side == 0 else 0.4
			lifted = 0.6
		_turn("Leg" + "LR"[side], Vector3.RIGHT, -one - lifted * 0.35)
		_turn("Shin" + "LR"[side], Vector3.RIGHT, lifted * 0.9)
	var lean := 0.10 * fast
	var goals := [Vector2(0.12 - swing * 0.7, -0.35 - 0.3 * fast), Vector2(0.12 + swing * 0.7, -0.35 - 0.3 * fast)]
	var quick := 12.0
	var t := rules.time
	if rules.act == "punch":
		var side := rules.blows % 2
		quick = 34.0
		if t < 0.11:
			goals[side] = Vector2(0.95, -2.0)
		elif t < 0.30:
			var far := Vector2(rules._goal.x, rules._goal.z).distance_to(rules.at)
			goals[side] = Vector2(-PI / 2.0 - atan2(rules._goal.y - rules.high - 3.36, maxf(far - 0.4, 1.6)), 0.0)
			lean = 0.22
		else:
			quick = 14.0
	elif rules.act == "slam":
		quick = 16.0
		if t < 0.44:
			goals = [Vector2(-2.9, -0.35), Vector2(-2.9, -0.35)]
			lean = -0.22 * smoothstep(0.0, 0.4, t)
		elif t < 0.8:
			quick = 34.0
			goals = [Vector2(-0.85, 0.0), Vector2(-0.85, 0.0)]
			lean = 0.5
			down -= 0.35
	for side in 2:
		_arms[side] = (_arms[side] as Vector2).lerp(goals[side], 1.0 - exp(-quick * delta))
		_turn("Arm" + "LR"[side], Vector3.RIGHT, _arms[side].x)
		_turn("Fist" + "LR"[side], Vector3.RIGHT, _arms[side].y)
	if _parts.has("Body"):
		_spring = lerpf(_spring, lean, 1.0 - exp(-18.0 * delta))
		_shift("Body", Vector3(0, down, 0))
		_parts["Body"].basis = _rests["Body"].basis * Basis(Vector3.UP, rules.cab) * Basis(Vector3.RIGHT, _spring) * Basis(Vector3.BACK, 0.05 * sin(_stride) * fast)


func _snowballs() -> void:
	while _snows.size() < rules.balls.size():
		var one := SiteModel.make("snowball_ball")
		one.top_level = true
		add_child(one)
		_snows.append(one)
	for i in _snows.size():
		_snows[i].visible = i < rules.balls.size()
		if i < rules.balls.size():
			var ball := rules.balls[i]
			_snows[i].global_transform = Transform3D(ball.spin * Basis.from_scale(Vector3.ONE * ball.r / 0.965), ball.place())


func _turn(what: String, axis: Vector3, angle: float) -> void:
	if _parts.has(what):
		_parts[what].basis = _rests[what].basis * Basis(axis, angle)


func _shift(what: String, by: Vector3) -> void:
	if _parts.has(what):
		_parts[what].position = _rests[what].origin + by


## Loads grow from the bottom of what holds them.
func _show(what: String, much: float) -> void:
	if _parts.has(what):
		_parts[what].visible = much > 0.02
		_parts[what].scale = Vector3(lerpf(0.7, 1.0, minf(much, 1.0)), maxf(much, 0.05), lerpf(0.7, 1.0, minf(much, 1.0)))


## Which way the thing turns: machines.json says it when it is not its own y.
func _axis(what: String) -> Vector3:
	var some: Variant = _numbers.get("axis_" + what)
	return Vector3(some[0], some[1], some[2]).normalized() if some is Array else Vector3.UP


## Two long parts and a tool: the tip of the tool goes where the rules say. toward = angle of the tool in the plane of the arm (0 ahead, -PI/2 down).
func _arm(tool: String, toward: float, delta: float) -> void:
	if not _parts.has("Arm") or not _parts.has(tool):
		return
	var a := float(_numbers.boom)
	var b := float(_numbers.arm)
	var c := float(_numbers.tool)
	_pose.x = toward if _pose == Vector3.INF or delta == 0.0 else lerpf(_pose.x, toward, 1.0 - exp(-12.0 * delta))
	var foot := _rests["Cab"].origin + _rests["Boom"].origin
	var goal := Vector2(rules.reach - foot.z, rules.lift - foot.y) - Vector2.from_angle(_pose.x) * c
	var far := clampf(goal.length(), absf(a - b) + 0.05, a + b - 0.03)
	goal = goal.normalized() * far
	var first := goal.angle() + acos(clampf((a * a + far * far - b * b) / (2.0 * a * far), -1.0, 1.0))
	first = clampf(first, 0.12, 1.75)
	var elbow := Vector2.from_angle(first) * a
	var second := (goal - elbow).angle()
	var r1 := _rests["Arm"].origin
	var r2 := _rests[tool].origin
	var tip := _rests["Tip"].origin if _parts.has("Tip") else Vector3(0, -1, 0)
	var turn1 := first - atan2(r1.y, r1.z)
	var turn2 := second - atan2(r2.y, r2.z)
	var turn3 := _pose.x - atan2(tip.y, tip.z)
	_turn("Boom", Vector3.RIGHT, -turn1)
	_turn("Arm", Vector3.RIGHT, -(turn2 - turn1))
	_turn(tool, Vector3.RIGHT, -(turn3 - turn2))


## Pipes and rods look at each other.
func _rams() -> void:
	for what: String in _numbers.get("rams", []):
		var pipe: Node3D = _parts.get("Ram" + what)
		var rod: Node3D = _parts.get("Rod" + what)
		if pipe == null or rod == null:
			continue
		var from := pipe.global_position
		var to := rod.global_position
		var up := global_basis.x
		if from.distance_to(to) > 0.05:
			pipe.look_at_from_position(from, to, up, true)
			rod.look_at_from_position(to, from, up, true)


## How long a track is, and where a link sits after so many metres of it. machines.json: z = how high the middle of the track is, y = how far behind the
## middle of the machine, r = from there to the inner side of the links.
static func around(road: Dictionary) -> float:
	return 4.0 * float(road.half) + TAU * float(road.r)


static func link(road: Dictionary, side: int, s: float) -> Transform3D:
	var half := float(road.half)
	var r := float(road.r)
	var spot: Vector2  # z, y from the middle of the track
	var angle: float
	if s < 2.0 * half:  # below, backwards
		spot = Vector2(half - s, -r)
		angle = PI
	elif s < 2.0 * half + PI * r:
		angle = PI + (s - 2.0 * half) / r
		spot = Vector2(-half + sin(angle) * r, cos(angle) * r)
	elif s < 4.0 * half + PI * r:
		spot = Vector2(-half + (s - 2.0 * half - PI * r), r)
		angle = 0.0
	else:
		angle = (s - 4.0 * half - PI * r) / r
		spot = Vector2(half + sin(angle) * r, cos(angle) * r)
	return Transform3D(Basis(Vector3.RIGHT, angle) * Basis.from_scale(Vector3(float(road.wide), 1, 1)), Vector3(float(road.x) * (1 if side == 0 else -1), float(road.z) + spot.y, spot.x - float(road.y)))


func _roll() -> void:
	if _links:
		var road: Dictionary = _numbers.tracks
		var long := around(road)
		var one := _links.multimesh.instance_count / 2
		for side in 2:
			for i in one:
				_links.multimesh.set_instance_transform(side * one + i, link(road, side, fposmod(i * long / one + rules.rolled[side], long)))
	if _numbers.has("wheels"):
		var sizes: Dictionary = _numbers.wheels
		for what: String in ["WheelFL", "WheelFR", "WheelML", "WheelMR", "WheelBL", "WheelBR", "WheelDrum"]:
			if _parts.has(what):
				var r := float(sizes.get("Drum" if what == "WheelDrum" else what[5], 0.6))
				_turn(what, Vector3.RIGHT * signf(_rests[what].basis.x.x), (rules.rolled.x + rules.rolled.y) * 0.5 / r)  # the right ones are turned round


## The boom of the crane points at the place the chain hangs from; the chain goes down to the ball.
func _hoist() -> void:
	var top := rules.hang()
	if _parts.has("Boom"):
		var rest := _rests["Tip"].origin
		var foot := _rests["Cab"].origin + _rests["Boom"].origin
		var way := Vector2(rules.reach - foot.z, rules.boom_high() - foot.y)
		var turn := way.angle() - atan2(rest.y, rest.z)
		_turn("Boom", Vector3.RIGHT, -turn)
		_parts["Boom"].scale = Vector3.ONE * SiteMachine.BOOM / rest.length()
		top = _parts["Tip"].global_position if is_inside_tree() else top
	var ball := rules.ball
	_ball.global_position = ball
	var down := top - ball
	var up := down.normalized() if down.length() > 0.01 else Vector3.UP
	var aside := up.cross(Vector3.FORWARD).normalized()
	_ball.global_basis = Basis(aside, up, aside.cross(up)).orthonormalized()
	var from := ball + up * SiteMachine.BALL
	var long := from.distance_to(top)
	var many := clampi(int(long / CHAIN) + 1, 1, 30)
	_chain.global_transform = Transform3D.IDENTITY
	_chain.multimesh.visible_instance_count = many
	for i in many:
		var turned := _ball.global_basis * Basis(Vector3.UP, PI / 2.0 * (i % 2))
		_chain.multimesh.set_instance_transform(i, Transform3D(turned, from + up * (i + 0.5) * long / many))


## The magnet: its boom gets longer only along itself; the horseshoe turns with the cab.
func _hoist_magnet() -> void:
	var top := rules.hang()
	if _parts.has("Boom"):
		var rest := _rests["Tip"].origin
		var turn := Vector2(rules.reach - SiteMachine.FOOT.x, rules.boom_high() - SiteMachine.FOOT.y).angle() - atan2(rest.y, rest.z)
		var d := rest.normalized()
		var more := SiteMachine.LONG / rest.length() - 1.0
		var long := Basis(Vector3.RIGHT + d * d.x * more, Vector3.UP + d * d.y * more, Vector3.BACK + d * d.z * more)
		_parts["Boom"].basis = _rests["Boom"].basis * Basis(Vector3.RIGHT, -turn) * long
		top = _parts["Tip"].global_position if is_inside_tree() else top
	var down := top - rules.ball
	var up := down.normalized() if down.length() > 0.01 else Vector3.UP
	var aside := up.cross(Vector3(sin(rules.yaw + rules.cab), 0, cos(rules.yaw + rules.cab))).normalized()
	_ball.global_position = rules.ball
	_ball.global_basis = Basis(aside, up, aside.cross(up)).orthonormalized()
	var many := clampi(int(down.length() / CHAIN) + 1, 1, 30)
	_chain.global_transform = Transform3D.IDENTITY
	_chain.multimesh.visible_instance_count = many
	for i in many:
		_chain.multimesh.set_instance_transform(i, Transform3D(_ball.global_basis * Basis(Vector3.UP, PI / 2.0 * (i % 2)), rules.ball + up * (i + 0.5) * down.length() / many))


## Fireworks in flight.
func _balls() -> void:
	var flying := rules.shells()
	while _shells.size() < flying.size():
		var one: Node3D = SiteModel.make("firework") if SiteModel.has("firework") else Node3D.new()
		one.top_level = true
		add_child(one)
		_shells.append(one)
	for i in _shells.size():
		_shells[i].visible = i < flying.size()
		if i < flying.size():
			_shells[i].global_position = flying[i].at
			_shells[i].rotation = Vector3(_time * 9.0, _time * 6.0, 0)
