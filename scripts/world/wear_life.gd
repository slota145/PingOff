class_name WearLife
extends Node3D
## Lives in a thing on the neck, the back or the belly (wear_body.gd): fairy wings flutter, a ladybug opens its hard wings, a jetpack puffs,
## a fish wags its tail, a bell rings, a swimming ring lifts the penguin off the ice. The penguin gets its own scarf or cape back when the thing goes away.

var who: Penguin
var id := ""

var _wings: Array[Node3D] = []
## How the wings or the burner sit without moving.
var _rest: Basis
var _time := randf() * TAU
var _speed := 0.0
var _burner: Node3D
var _smoke: CPUParticles3D
var _boost := 0.0
var _push := 0.0
var _tricks := 0
var _height := INF
## The hard wings of a ladybug, the tail of a fish.
var _cases: Array[Node3D] = []
var _tail: Node3D
## The swimming ring, in metres.
var _thick := 0.0
## Seconds until the bell may ring again.
var _hush := 1.0


func _ready() -> void:
	set_process(id in ["wings", "jetpack", "ladybug", "basket", "bell", "donut"])
	_tricks = who.tricks
	if id == "ladybug":
		for side: String in ["CaseL", "CaseR"]:
			_cases.append(get_parent().find_child(side, true, false))
	elif id == "basket":
		_tail = get_parent().find_child("Wag", true, false)
		_rest = _tail.basis
	elif id == "donut":
		_thick = WearBody._body(who.species, "belly").round * WearBody.TUBE.x
	if id in ["wings", "ladybug"]:
		for side: String in ["FlutterL", "FlutterR"]:
			_wings.append(get_parent().find_child(side, true, false))
		_rest = _wings[0].basis
	elif id == "jetpack":
		_burner = get_parent().find_child("Burner", true, false)
		_rest = _burner.basis
		_smoke = _jet()
		add_child(_smoke)
		_smoke.transform = _burner.transform


func _exit_tree() -> void:
	if is_instance_valid(who) and not who.is_queued_for_deletion() and who.is_inside_tree():
		WearBody.undress(who, who.clothes.keys())
		if id == "donut" and is_instance_valid(who._stage):
			who._stage.position.y = 0.0


func _process(delta: float) -> void:
	if who.unseen or delta <= 0.0:
		_height = INF
		if _smoke:
			_smoke.emitting = false
		return
	var y := who.global_position.y + who._pose.position.y * who.scale.y
	var rising := (y - _height) / delta if _height != INF else 0.0
	_height = y
	match id:
		"jetpack":
			_burn(delta, rising)
		"wings", "ladybug":
			_flutter(delta, absf(rising) > 0.6)
		"basket":
			_wag(delta, absf(rising) > 0.6)
		"bell":
			_ring(delta, rising)
		"donut":  # it lies on the ring, not in the ground
			who._stage.position.y = _thick * (1.5 * who._belly + 0.8 * who._swim + 0.8 * who._float)


func _flutter(delta: float, flying: bool) -> void:
	var goal := 1.0 if flying or who.busy or who.stance != "stand" and who.stance != "nap" else clampf(who.waddle, 0.0, 1.0) * 0.55
	_speed = lerpf(_speed, goal, 1.0 - exp(-5.0 * delta))
	_time += delta * lerpf(2.2, 24.0, _speed)
	if id == "ladybug":  # the hard wings open first, the thin ones beat under them
		for i in 2:
			var side := -1.0 if i == 0 else 1.0
			_cases[i].basis = _rest * Basis(Vector3.BACK, side * (0.70 * _speed + 0.03 * sin(_time * 0.6) * (1.0 - _speed))) * Basis(Vector3.UP, -side * 0.30 * _speed)
			_wings[i].basis = _rest * Basis(Vector3.BACK, side * (0.45 + 0.38 * sin(_time)) * _speed) * Basis(Vector3.UP, side * 0.25 * _speed)
		return
	var back := 0.20 + sin(_time) * lerpf(0.13, 0.34, _speed)
	_wings[0].basis = _rest * Basis(Vector3.UP, -back)
	_wings[1].basis = _rest * Basis(Vector3.UP, back)


func _wag(delta: float, flying: bool) -> void:
	var goal := 1.0 if flying or who.busy or who.stance in ["belly", "swim"] else 0.25 + 0.75 * maxf(0.0, sin(_time * 0.21)) ** 8
	_speed = lerpf(_speed, goal, 1.0 - exp(-6.0 * delta))
	_time += delta * lerpf(4.0, 17.0, _speed)
	_tail.basis = _rest * Basis(Vector3.BACK, 0.22 * sin(_time) * _speed) * Basis(Vector3.UP, 0.35 * sin(_time - 0.7) * _speed)


func _ring(delta: float, rising: float) -> void:
	_hush -= delta
	var rung := who.tricks != _tricks or rising > 1.0 and rising < 30.0
	_tricks = who.tricks
	if rung and _hush <= 0.0:
		_hush = 4.0
		Sounds.play(who, "coin", -20.0, randf_range(1.75, 1.9))


func _burn(delta: float, rising: float) -> void:
	if who.tricks != _tricks:
		_tricks = who.tricks
		_push = 0.45
	elif rising > 1.0 and rising < 30.0:
		_push = maxf(_push, 0.12)
	_push -= delta
	_smoke.emitting = _push > 0.0
	_boost = lerpf(_boost, 1.0 if _push > 0.0 else 0.5 if who.stance == "belly" else 0.0, 1.0 - exp(-9.0 * delta))
	_burner.basis = _rest * Basis.from_scale(Vector3(1.0 + 0.15 * _boost, 1.0 + 0.9 * _boost, 1.0 + 0.15 * _boost))


func _jet() -> CPUParticles3D:
	var jet := CPUParticles3D.new()
	jet.emitting = false
	jet.mesh = Puff.ball(Color.WHITE, 0.032)
	(jet.mesh.material as StandardMaterial3D).vertex_color_use_as_albedo = true
	jet.amount = 18
	jet.lifetime = 0.55
	jet.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	jet.emission_points = PackedVector3Array([Vector3(-0.128, -0.08, 0), Vector3(0.128, -0.08, 0)])
	jet.direction = Vector3.DOWN
	jet.spread = 16.0
	jet.initial_velocity_min = 0.7
	jet.initial_velocity_max = 1.5
	jet.gravity = Vector3(0, 0.6, 0)
	jet.scale_amount_min = 0.6
	jet.scale_amount_max = 1.2
	var grow := Curve.new()
	grow.max_value = 2.0
	grow.add_point(Vector2(0, 0.6))
	grow.add_point(Vector2(0.6, 1.8))
	grow.add_point(Vector2(1, 0.0))
	jet.scale_amount_curve = grow
	var colors := Gradient.new()
	colors.offsets = PackedFloat32Array([0.0, 0.25, 0.5, 1.0])
	colors.colors = PackedColorArray([Color("#ffe36b"), Color("#ff9a3a"), Color("#d9dce2"), Color("#f2f4f8")])
	jet.color_ramp = colors
	jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return jet
