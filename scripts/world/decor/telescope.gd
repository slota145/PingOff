extends DecorPiece
## A penguin looks through it, and a shooting star flies over the sky.

var _tube: Node3D
var _rest := Vector3.ZERO
var _watcher: Resident
var _look := 0.0


func setup() -> void:
	wide = 0.85
	tall = 1.6
	feet = [Vector3(0, 0, 0.5)]
	_tube = node("Tube")
	_rest = _tube.rotation


func _used() -> bool:
	return is_instance_valid(_watcher) and has(_watcher)


func live(delta: float) -> void:
	_look = move_toward(_look, 1.0 if _used() and _watcher.position.distance_to(beside(Vector3(-1.0, 0, 0.15))) < 0.7 else 0.0, delta * 2.0)
	_tube.rotation = _rest + Vector3(0, sin(time * 0.3) * 0.10 * (1.0 - _look) + sin(time * 1.3) * 0.12 * _look, sin(time * 0.9) * 0.06 * _look)


func play() -> void:
	Sounds.play(self, "creak", -14.0, 1.8)
	if _used():
		_shoot()
	else:
		_watch(true)


func visit() -> void:
	if not _used():
		_watch(false)


func _watch(hurry: bool) -> void:
	var guests := decor.friends(home, 1, 9.0, land())
	if guests.is_empty():
		_shoot()
		return
	_watcher = guests[0]
	var who := _watcher
	take(who)
	come(who, Vector3(-1.0, 0, 0.15), hurry)
	who.steps.append({"face": spot.z + PI / 2.0 - 0.1})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		who.lean = Vector2(0.08 + 0.02 * sin(t * 3.0), 0)
		return t > 1.1})
	who.steps.append({"call": _shoot})
	who.steps.append({"act": func(t: float, _delta: float) -> bool:
		who.lean = Vector2(0.08, 0)
		who.wings = 0.6 * absf(sin(t * 8.0)) * float(t > 0.5)
		who.eyes = "happy"
		return t > 1.9})
	who.steps.append({"call": func() -> void:
		who.wings = 0.0
		who.lean = Vector2.ZERO
		MenuBay.hearts(enclosure, who, 2)})
	who.steps.append({"trick": "hop"})
	leave(who)


## Across the top of the picture, wherever the camera is.
func _shoot() -> void:
	var camera := enclosure.camera
	var size := get_viewport().get_visible_rect().size
	var left := randf() < 0.5
	var from := camera.project_position(Vector2(size.x * (0.12 if left else 0.88), size.y * 0.05), 15.0)
	var to := camera.project_position(Vector2(size.x * (0.80 if left else 0.20), size.y * 0.24), 15.0)
	Sounds.play(self, "crystal", -8.0, 1.2)
	var star := halo(Vector3.ZERO, 1.1, Color("#fff6c8"), decor)
	star.position = from
	var heart := MeshInstance3D.new()
	if _star == null:
		_star = _make_star()
	heart.mesh = _star
	heart.scale = Vector3.ONE * 0.42
	star.add_child(heart)
	var tail := shower(Puff.ball(Color("#ffe98a"), 0.07), 40, 0.8, Vector3.ZERO, Vector3.UP, 180.0, Vector2(0.1, 0.5), -0.6)
	tail.local_coords = false
	star.add_child(tail)
	tail.emitting = true
	var fly := star.create_tween()
	fly.tween_property(star, "position", to, 1.25)
	fly.parallel().tween_property(heart, "rotation:z", 6.0, 1.25)
	fly.tween_callback(func() -> void:
		tail.emitting = false
		heart.hide()
		star.transparency = 1.0)
	fly.tween_interval(0.9)
	fly.tween_callback(star.queue_free)
	cheer(2, ["hop", "wave"], 7.0)
