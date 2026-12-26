extends DecorPiece
## A giant snowflake: turns a little in the light; after a tap it whirls and lets snow fall.

const POINTS: Array[Vector3] = [Vector3(0, 1.6, 0.08), Vector3(0.56, 1.28, 0.08), Vector3(-0.56, 1.28, 0.08), Vector3(0.56, 0.64, 0.08), Vector3(-0.56, 0.64, 0.08), Vector3(0.05, 1.0, 0.1)]

var _flake: Node3D
var _turn := 0.0
var _whirl: Tween
var _snow: CPUParticles3D
var _next := 1.0


func setup() -> void:
	wide = 0.75
	tall = 1.65
	feet = [Vector3(0, 0, 0.4)]
	_flake = node("Flake")
	_snow = CPUParticles3D.new()
	_snow.mesh = Puff.ball(Color.WHITE, 0.045)
	_snow.amount = 60
	_snow.lifetime = 2.4
	_snow.emitting = false
	_snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_snow.emission_box_extents = Vector3(1.7, 0.1, 1.0)
	_snow.direction = Vector3.DOWN
	_snow.spread = 25.0
	_snow.gravity = Vector3(0, -0.25, 0)
	_snow.initial_velocity_min = 0.8
	_snow.initial_velocity_max = 1.3
	_snow.scale_amount_min = 0.5
	_snow.scale_amount_max = 1.2
	_snow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_snow.position = Vector3(0, 2.7, 0)
	add_child(_snow)


func live(delta: float) -> void:
	_flake.rotation.y = _turn + sin(time * 0.55) * 0.35
	_next -= delta
	if _next <= 0.0:
		_next = 0.2 if _snow.emitting else randf_range(1.0, 2.2)
		twinkle(POINTS.pick_random() if not _snow.emitting else Vector3(randf_range(-0.5, 0.5), randf_range(0.5, 1.6), 0.4), 0.18)


func play() -> void:
	Sounds.play(self, "crystal", -8.0, 0.8)
	Sounds.play(self, "glide", -14.0, 1.5)
	if _whirl:
		_whirl.kill()
	_snow.emitting = true
	_whirl = _flake.create_tween()
	var goal := (floorf(_turn / TAU) + 5.0) * TAU  # ends looking at the player again
	_whirl.tween_property(self, "_turn", goal, 3.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_whirl.tween_callback(func() -> void:
		_turn = 0.0
		_snow.emitting = false)
	cheer(3, ["spin", "hop"], 8.0)


func visit() -> void:
	if _whirl == null or not _whirl.is_running():
		_whirl = _flake.create_tween()
		_whirl.tween_property(self, "_turn", TAU, 3.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		_whirl.tween_callback(func() -> void: _turn = 0.0)
