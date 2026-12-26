class_name WearLife
extends Node3D
## Lives in a thing on the neck or the back (wear_body.gd): fairy wings flutter, a jetpack puffs, and the penguin gets its own scarf
## or cape back when the thing goes away.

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


func _ready() -> void:
	set_process(id in ["wings", "jetpack"])
	if id == "wings":
		for side: String in ["FlutterL", "FlutterR"]:
			_wings.append(get_parent().find_child(side, true, false))
		_rest = _wings[0].basis
	elif id == "jetpack":
		_burner = get_parent().find_child("Burner", true, false)
		_rest = _burner.basis
		_tricks = who.tricks
		_smoke = _jet()
		add_child(_smoke)
		_smoke.transform = _burner.transform


func _exit_tree() -> void:
	if is_instance_valid(who) and not who.is_queued_for_deletion() and who.is_inside_tree():
		WearBody.undress(who, who.clothes.keys())


func _process(delta: float) -> void:
	if who.unseen or delta <= 0.0:
		_height = INF
		if _smoke:
			_smoke.emitting = false
		return
	var y := who.global_position.y + who._pose.position.y * who.scale.y
	var rising := (y - _height) / delta if _height != INF else 0.0
	_height = y
	if _smoke:
		_burn(delta, rising)
	else:
		_flutter(delta, absf(rising) > 0.6)


func _flutter(delta: float, flying: bool) -> void:
	var goal := 1.0 if flying or who.busy or who.stance != "stand" and who.stance != "nap" else clampf(who.waddle, 0.0, 1.0) * 0.55
	_speed = lerpf(_speed, goal, 1.0 - exp(-5.0 * delta))
	_time += delta * lerpf(2.2, 24.0, _speed)
	var back := 0.20 + sin(_time) * lerpf(0.13, 0.34, _speed)
	_wings[0].basis = _rest * Basis(Vector3.UP, -back)
	_wings[1].basis = _rest * Basis(Vector3.UP, back)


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
