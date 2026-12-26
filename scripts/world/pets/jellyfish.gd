extends SeaPet
## The jellyfish: pulses slowly at the surface, now and then glows from inside.
## Tapped: glows in all the colours and rises over the water like a balloon.

const NEED := 0.42
const HOME := Rect2(1.4, 0.8, 4.4, 2.6)
const ALL := Rect2(0.2, -0.2, 7.4, 4.2)
const BALLOON := 6.5
const HIGH := 1.55

var _left := 3.0
var _swimming := false
var _face := 0.0
var _balloon := 0.0
var _glow := 0.0
var _glow_left := 0.0
var _shown := Vector2(-1, -1)
var _beat := randf() * TAU
var _drift := 0.0
var _looks: Array[ShaderMaterial] = []


func setup() -> void:
	super()
	swimmer = true
	radius = 0.32
	tall = 0.5
	shy = 0.08
	hub = Vector3(0, 0.35, 0)
	for part: String in ["Bell", "Frill", "Arms"]:
		var mesh := _parts[part] as MeshInstance3D
		for i in mesh.mesh.get_surface_count():
			var was := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			var look := ShaderMaterial.new()
			look.shader = preload("res://assets/shaders/jelly.gdshader")
			if was.albedo_texture:
				look.set_shader_parameter("skin", was.albedo_texture)
			look.set_shader_parameter("tint", was.albedo_color)
			look.set_shader_parameter("sway", 1.0 if part == "Arms" else 0.0)
			mesh.set_surface_override_material(i, look)
			_looks.append(look)
	position = free_water(HOME, NEED + 0.05)
	_face = randf_range(-0.4, 0.4)
	rotation.y = _face
	_pose(0.0)


func arrive(from: Vector3) -> void:
	super(from)
	_leap.tween_callback(func() -> void: wet(position, 30, 4.0, -9.0))


func _process(delta: float) -> void:
	super(delta)
	if leaping():
		_pose(delta)


func live(delta: float) -> void:
	if moved_out(NEED):
		_balloon = 0.0
		return
	var push := maxf(0.0, sin(_beat))
	if _balloon > 0.0:
		var before := _balloon
		_balloon -= delta
		turn_to(to_player() + sin(time * 0.9) * 0.4, delta, 1.5)
		under = 0.0
		position.y = sea.water + _height()
		if before > 0.12 and _balloon <= 0.12:
			wet(position, 24, 3.2, -12.0)
	else:
		_left -= delta
		if _swimming:
			if swim(delta, 0.12 + 0.55 * push + 0.6 * under, 1.4 + under) or _left < 0.0:
				_swimming = false
				_left = randf_range(4.0, 9.0)
				_face = randf_range(-0.5, 0.5)
		else:
			turn_to(to_player() + _face, delta, 1.2)
			if _left < 0.0 or _gap < 0.4:  # somebody comes near: moves over in time
				_swimming = true
				_left = 12.0
				swim_to(_open_water(), NEED)
		keep_clear(delta, NEED)
		if _glow_left <= 0.0 and randf() < delta * 0.09 and not quiet():
			_glow_left = 4.0
	if not unseen:
		_pose(delta)


## A free place with nobody on the way to it.
func _open_water() -> Vector3:
	var best := position
	var most := -INF
	for i in 5:
		var there := free_water(HOME if randf() < 0.6 else ALL, NEED + 0.05)
		var gap := 1.5
		for pet in enclosure.pets:
			if pet != self and pet.swimmer:
				var near := Geometry3D.get_closest_point_to_segment(pet.position, position, there)
				# who is beside it already does not count, unless the way goes through him
				gap = minf(gap, near.distance_to(pet.position) - pet.radius - (0.0 if near.distance_to(position) > 0.05 else -0.5))
		if gap > most:
			most = gap
			best = there
	return best


## Over the water: up like a balloon, floating, and slowly down again.
func _height() -> float:
	var gone := BALLOON - _balloon
	return HIGH * smoothstep(0.0, 2.0, gone) * smoothstep(0.0, 2.0, _balloon) + sin(time * 1.8) * 0.08 * smoothstep(0.5, 2.0, gone) * smoothstep(0.0, 1.0, _balloon)


func play() -> void:
	joy = 4.0
	sound("bubbles", -10.0, 1.3)
	sound("crystal", -15.0, 0.8)
	if leaping():
		return
	if not unseen:
		for color: Color in [Color("#ffd0e4"), Color("#bff0ff"), Color("#fff2a8")]:
			Puff.burst(enclosure, position + Vector3(0, 0.25, 0), 8, 80.0, 1.8, color, 0.05, 1.3, Vector3.UP, 0.4)
	if _balloon > 0.0:  # up again from where it is
		_balloon = maxf(_balloon, BALLOON - 2.0) if _balloon < BALLOON - 2.0 and _balloon > 2.0 else _balloon
		return
	_balloon = BALLOON
	_swimming = false
	_left = 3.0
	admire(4.0)


func _pose(delta: float) -> void:
	blink(delta)
	var soft := 1.0 - exp(-5.0 * delta) if delta > 0.0 else 1.0
	_beat += delta * (3.4 if _balloon > 0.0 or _swimming else 2.1)
	var out := smoothstep(0.1, 0.6, position.y - sea.water)
	# opens slowly, closes quickly
	var pulse := sin(_beat + 0.55 * sin(_beat))
	var wide := 1.0 + pulse * 0.075
	_drift = lerpf(_drift, 0.32 if _swimming else -0.42 * (1.0 - out), soft * 0.4)  # at rest it looks up to the player
	hold(Basis(Vector3.RIGHT, _drift) * Basis(Vector3.BACK, sin(time * 1.3) * (0.06 + 0.06 * out)),
		Vector3(0, 0.11 - 0.05 * out + (1.0 - out) * (sin(time * 1.5) * 0.03 - pulse * 0.03) + 0.30 * out - under * 0.95, 0))
	bend("Bell", Vector3.ZERO, Vector3.ZERO, Vector3(wide, 2.0 - wide * 1.0, wide))
	bend("Frill", Vector3(0, sin(time * 0.8) * 0.06, 0), Vector3.ZERO, Vector3(1.0 + pulse * 0.05, 1.0 - pulse * 0.25, 1.0 + pulse * 0.05))
	bend("Arms", Vector3.ZERO, Vector3.ZERO, Vector3(1.0 + pulse * 0.10, 1.0 - pulse * 0.10 + 0.25 * out, 1.0 + pulse * 0.10))
	_glow_left -= delta
	var goal := 1.0 if _balloon > 0.6 else 0.75 if _glow_left > 0.0 else 0.0
	_glow = move_toward(_glow, goal, delta * 1.2)
	var now := Vector2(_glow * (0.85 + 0.15 * sin(time * 4.0)), clampf(minf(_balloon, BALLOON - _balloon) * 1.5, 0.0, 1.0) if _balloon > 0.0 else 0.0)
	if now != _shown:
		_shown = now
		for look in _looks:
			look.set_shader_parameter("glow", now.x)
			look.set_shader_parameter("rainbow", now.y)
